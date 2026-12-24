"""Chapters 17 and 18: UART and SPI."""
import os
import random

import cocotb
from cocotb.simtime import get_sim_time
from cocotb.triggers import FallingEdge, First, RisingEdge, Timer
from cocotb.types import Logic

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)
now = lambda: get_sim_time("ps") / 1000


# [line
async def send_line(rxd, byte, bit_ns, stop=1):
    """What a PC puts on the wire: start bit, 8 bits, stop bit."""
    for level in [0] + [byte >> i & 1 for i in range(8)] + [stop]:
        rxd.value = level
        await Timer(round(bit_ns * 1000), "ps")
    rxd.value = 1
# ]line


async def collect(dut, got, errors):
    while True:
        await FallingEdge(dut.clk)
        if int(dut.valid.value):
            got.append(int(dut.data.value))
        errors[0] += int(dut.error.value)


@only("uart_rx")
async def uart_rx(dut):
    dut.rxd.value = 1
    await clock(dut.clk)
    bit = 1e9 / 1e6
    got, errors = [], [0]
    cocotb.start_soon(collect(dut, got, errors))
    await Timer(500, "ns")
    rec = Recorder("17-rx", rxd=dut.rxd, state=dut.state, n=dut.n, data=dut.data, valid=dut.valid)
    await send_line(dut.rxd, 0x4B, bit)
    await Timer(300, "ns")
    rec.stop()
    sent = [0x4B] + [random.getrandbits(8) for _ in range(40)]
    for b in sent[1:]:
        await send_line(dut.rxd, b, bit)
    await Timer(300, "ns")
    assert got == sent and errors[0] == 0
    # a glitch is no start bit, a missing stop bit is an error
    dut.rxd.value = 0
    await Timer(200, "ns")
    dut.rxd.value = 1
    await Timer(12, "us")
    assert got == sent
    await send_line(dut.rxd, 0x00, bit, stop=0)
    await Timer(12, "us")
    assert errors[0] == 1 and got == sent


@only("uart_rx")
async def tolerance(dut):
    """How wrong may the baud rate of the sender be?"""
    dut.rxd.value = 1
    await clock(dut.clk)
    got, errors = [], [0]
    cocotb.start_soon(collect(dut, got, errors))
    await Timer(500, "ns")
    good = []
    for tenth in range(-70, 71, 2):
        got.clear()
        errors[0] = 0
        sent = [0x55, 0x00, 0xFF, 0x80, 0x7F]
        for b in sent:
            await send_line(dut.rxd, b, 1000 / (1 + tenth / 1000))
            await Timer(1500, "ns")
        await Timer(2, "us")
        if got == sent and not errors[0]:
            good.append(tenth / 10)
    assert good[0] < -4 and good[-1] > 4
    fact("17.slow", good[0])
    fact("17.fast", good[-1])


@only("uart_tx")
async def uart_tx(dut):
    dut.valid.value, dut.data.value = 0, 0
    await clock(dut.clk)
    sent = [0x4B] + [random.getrandbits(8) for _ in range(30)]
    got = []

    async def listen():
        while True:
            await FallingEdge(dut.txd)
            await Timer(500, "ns")
            assert int(dut.txd.value) == 0
            v = 0
            for i in range(8):
                await Timer(1000, "ns")
                v |= int(dut.txd.value) << i
            await Timer(1000, "ns")
            assert int(dut.txd.value) == 1
            got.append(v)

    cocotb.start_soon(listen())
    rec = Recorder("17-tx", txd=dut.txd, n=dut.n, valid=dut.valid, ready=dut.ready)
    for k, b in enumerate(sent):
        dut.data.value, dut.valid.value = b, 1
        await Timer(1, "ps")
        while not int(dut.ready.value):
            await FallingEdge(dut.clk)
        await FallingEdge(dut.clk)
        dut.valid.value = 0
        if k == 1:
            await Timer(1500, "ns")
            rec.stop()
    await Timer(12, "us")
    assert got == sent


# [eeprom
class Eeprom:
    """25LC256 at 3.3 V: DS20001822J, table 1-2, 2.5 V <= VCC < 4.5 V."""
    CSS, CSH, CSD, SU, HD, HI, LO, V = 100, 200, 50, 20, 40, 100, 100, 100

    def check(self, what, got, need):
        assert got >= need, f"{what}: {got:.1f} ns instead of {need} ns"

    async def answer(self, bit):
        """SO is unknown until V after the falling edge."""
        await Timer(self.wire, "ns")
        self.dut.miso.value = Logic("X")
        await Timer(self.V, "ns")
        self.dut.miso.value = bit
# ]eeprom

    def __init__(self, dut, wire_ns):
        self.dut, self.wire = dut, wire_ns
        self.memory = [(7 * a + a // 256) % 256 for a in range(32768)]
        cocotb.start_soon(self.run())
        cocotb.start_soon(self.watch_mosi())

    async def watch_mosi(self):
        self.mosi_t = 0
        while True:
            await self.dut.mosi.value_change
            if hasattr(self, "rise") and not int(self.dut.cs_n.value):
                self.check("hold of SI", now() - self.rise, self.HD)
            self.mosi_t = now()

    async def run(self):
        cs_high = 0
        while True:
            await FallingEdge(self.dut.cs_n)
            cs_low = now()
            self.check("CS high", cs_low - cs_high, self.CSD)
            bits, fall = [], cs_low
            while True:
                await First(RisingEdge(self.dut.sck), RisingEdge(self.dut.cs_n))
                if int(self.dut.cs_n.value):
                    self.check("CS hold", now() - self.rise, self.CSH)
                    break
                self.rise = now()
                self.check("clock low", self.rise - fall, self.CSS if not bits else self.LO)
                self.check("setup of SI", self.rise - self.mosi_t, self.SU)
                bits.append(int(self.dut.mosi.value))
                await FallingEdge(self.dut.sck)
                fall = now()
                self.check("clock high", fall - self.rise, self.HI)
                if len(bits) >= 24:
                    word = int("".join(map(str, bits[:24])), 2)
                    assert word >> 16 == 0x03, "only READ is modeled"
                    byte, i = divmod(len(bits) - 24, 8)
                    value = self.memory[(word + byte) % 32768]
                    cocotb.start_soon(self.answer(value >> (7 - i) & 1))
            cs_high = now()
            self.dut.miso.value = Logic("Z")



@only("eeprom_read")
async def eeprom(dut):
    late = os.environ["LATE"] == "1"
    dut.start.value, dut.addr.value, dut.len.value, dut.miso.value = 0, 0, 0, Logic("Z")
    chip = Eeprom(dut, wire_ns=8)
    await clock(dut.clk)
    await Timer(303, "ns")
    await FallingEdge(dut.clk)
    got = []

    async def listen():
        while True:
            await FallingEdge(dut.clk)
            if int(dut.valid.value):
                got.append(str(dut.data.value))

    cocotb.start_soon(listen())
    bad = 0
    for k in range(12):
        a, n = (0x1234, 1) if k == 0 else (random.randrange(32768), random.randint(1, 9))
        got.clear()
        rec = Recorder("18-read", cs_n=dut.cs_n, sck=dut.sck, mosi=dut.mosi, miso=dut.miso, data=dut.data, valid=dut.valid) if k == 0 and late else None
        dut.addr.value, dut.len.value, dut.start.value = a, n - 1, 1
        await FallingEdge(dut.clk)
        dut.start.value = 0
        while int(dut.busy.value):
            await FallingEdge(dut.clk)
        if rec:
            rec.stop()
        want = [f"{chip.memory[(a + i) % 32768]:08b}" for i in range(n)]
        bad += got != want
        assert not late or got == want, (k, a, n, got, want)
    assert (bad == 0) == late, bad
