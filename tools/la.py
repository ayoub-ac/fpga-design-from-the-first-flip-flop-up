"""la.py - the PC side of the logic analyzer of Chapter 21.

    python la.py COM5 --trigger 0:fall --names cs,sck,mosi,miso --spi
"""
import argparse
import time


class Analyzer:
    # [commands
    def __init__(self, port):
        self.port = port                     # anything with read and write

    def command(self, text, *values):
        self.port.write(text.encode() + bytes(values))
        return self.port.read(1)             # b"D" done, b"B" busy

    def setup(self, divide=0, after=4096, mask=0, value=0, edges=0):
        self.command("D", divide >> 8, divide & 255)
        self.command("P", after >> 8, after & 255)
        self.command("T", mask, value, edges)

    def capture(self, depth=8192):
        self.command("A")
        while self.command("S") != b"D":
            time.sleep(0.01)
        self.port.write(b"R")
        return self.port.read(depth)
    # ]commands


def channel(samples, bit):
    return [s >> bit & 1 for s in samples]


# [spi
def decode_spi(samples, cs, sck, mosi, miso):
    """Mode 0: gives (index, byte from the master, byte from the chip)."""
    out, bits = [], []
    for i in range(1, len(samples)):
        old, new = samples[i - 1], samples[i]
        if new >> cs & 1:
            bits = []                        # not selected: start again
        elif not old >> sck & 1 and new >> sck & 1:
            bits.append((i, new >> mosi & 1))
        elif old >> sck & 1 and not new >> sck & 1 and bits:
            # MISO is read as late as possible: just before SCK falls
            bits[-1] += (old >> miso & 1,)
            if len(bits) == 8:
                a = sum(b[1] << (7 - k) for k, b in enumerate(bits))
                b = sum(b[2] << (7 - k) for k, b in enumerate(bits))
                out.append((bits[0][0], a, b))
                bits = []
    return out
# ]spi


def decode_uart(samples, bit, per_bit):
    out, line, i = [], channel(samples, bit), 1
    while i < len(line) - 10 * per_bit:
        if line[i - 1] and not line[i]:
            at = lambda k: line[int(i + (k + 0.5) * per_bit)]
            if not at(0) and at(9):
                out.append((i, sum(at(k + 1) << k for k in range(8))))
                i = int(i + 9.5 * per_bit)
                continue
        i += 1
    return out


def show(samples, names, width=100):
    step = max(1, len(samples) // width)
    for bit, name in enumerate(names):
        c = channel(samples, bit)
        cells = [set(c[k:k + step]) for k in range(0, step * width, step)]
        print(f"{name:>8} " + "".join("|" if len(s) == 2 else "-" if s == {1} else "_" for s in cells))


if __name__ == "__main__":
    import serial                            # pip install pyserial
    p = argparse.ArgumentParser()
    p.add_argument("port")
    p.add_argument("--divide", type=int, default=0)
    p.add_argument("--after", type=int, default=6000)
    p.add_argument("--trigger", default="0:fall", help="input:fall, rise, low or high")
    p.add_argument("--names", default="d0,d1,d2,d3,d4,d5,d6,d7")
    p.add_argument("--spi", action="store_true", help="inputs 0 to 3 are cs, sck, mosi, miso")
    o = p.parse_args()
    bit, kind = o.trigger.split(":")
    m = 1 << int(bit)
    la = Analyzer(serial.Serial(o.port, 1_000_000, timeout=2))
    la.setup(o.divide, o.after, m, m * (kind in ("rise", "high")), m * (kind in ("rise", "fall")))
    data = la.capture()
    show(data, o.names.split(","))
    if o.spi:
        for i, a, b in decode_spi(data, 0, 1, 2, 3):
            print(f"{i:6d}: {a:02X} {b:02X}")
