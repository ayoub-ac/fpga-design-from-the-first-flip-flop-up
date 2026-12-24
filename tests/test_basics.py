"""Chapters 1 to 3: gates, look-up tables, adder, multiplexer, delay line, RAM and multiplier."""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge, Timer

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


# [majority
@only("majority")
async def majority(dut):
    init = 0
    for k in range(8):
        dut.a.value, dut.b.value = k & 1, k >> 1 & 1
        dut.c.value = k >> 2 & 1
        await Timer(1, "ns")
        want = int(bin(k).count("1") >= 2)
        assert int(dut.y.value) == want
        init |= want << k
    assert init == 0xE8
    fact("01.majority.init", f"{init:02X}")
# ]majority


@only("twins")
async def twins(dut):
    for k in range(16):
        bits = [k >> i & 1 for i in range(4)]
        dut.a.value, dut.b.value, dut.c.value, dut.d.value = bits
        await Timer(1, "ns")
        assert (int(dut.both.value), int(dut.any.value)) == (int(all(bits)), int(any(bits)))


@only("parity6")
async def parity6(dut):
    init = 0
    for k in range(64):
        dut.d.value = k
        await Timer(1, "ns")
        assert int(dut.y.value) == bin(k).count("1") % 2
        init |= int(dut.y.value) << k
    fact("01.parity.init", f"{init:016X}")


@only("adder")
async def adder(dut):
    w = len(dut.a)
    await clock(dut.clk)
    pipe = []
    for _ in range(300):
        a, b = random.getrandbits(w), random.getrandbits(w)
        dut.a.value, dut.b.value = a, b
        await FallingEdge(dut.clk)
        pipe.append((a + b) % 2**w)
        if len(pipe) > 1:
            assert int(dut.s.value) == pipe[-2]


@only("mux")
async def mux(dut):
    n = len(dut.d)
    for _ in range(200):
        d, s = random.getrandbits(n), random.randrange(n)
        dut.d.value, dut.sel.value = d, s
        await Timer(1, "ns")
        assert int(dut.y.value) == d >> s & 1


@only("compare")
async def compare(dut):
    want = {"eq": lambda a, b: a == b, "lt": lambda a, b: a < b, "const": lambda a, b: a == 49_999_999}[os.environ["KIND"]]
    await clock(dut.clk)
    last = None
    for _ in range(400):
        a = random.choice([49_999_999, random.getrandbits(32)])
        b = random.choice([a, a ^ 1, a ^ 1 << 31, random.getrandbits(32)])
        dut.a.value, dut.b.value = a, b
        await FallingEdge(dut.clk)
        if last is not None:
            assert int(dut.y.value) == last
        last = int(want(a, b))


@only("event_meter")
async def event_meter(dut):
    async def pulse(sig):
        sig.value = 1
        await FallingEdge(dut.clk)
        sig.value = 0
    for s in (dut.start, dut.stop, dut.event, dut.limit_we):
        s.value = 0
    await clock(dut.clk)
    for limit, n in ((1000, 37), (20, 90), (1000, 0)):
        dut.limit.value = limit
        await pulse(dut.limit_we)
        await pulse(dut.start)
        await FallingEdge(dut.clk)
        for _ in range(n):
            if dut.done.value == 1:
                break
            dut.event.value = 1
            await FallingEdge(dut.clk)
            dut.event.value = 0
            await FallingEdge(dut.clk)
        await pulse(dut.stop)
        for _ in range(4):
            await FallingEdge(dut.clk)
        assert int(dut.result.value) == min(n, limit)


@only("delay_line")
async def delay_line(dut):
    n = int(os.environ["N"])
    await clock(dut.clk)
    dut.rst.value = 0
    sent = []
    for k in range(4 * n):
        sent.append(random.getrandbits(1))
        dut.d.value = sent[-1]
        await FallingEdge(dut.clk)
        assert int(dut.q.value) == (sent[k - n + 1] if k >= n - 1 else 0)


async def ram_story(dut):
    """Write two words, read them, and read one while it is written (Figure 3.2)."""
    rec = Recorder("03-ram-read", clk=dut.clk, we=dut.we, waddr=dut.waddr, wdata=dut.wdata, raddr=dut.raddr, rdata=dut.rdata)
    for we, wa, wd, ra in ((1, 5, 0xA1, 0), (1, 6, 0xB2, 0), (0, 0, 0, 5), (0, 0, 0, 6), (1, 5, 0xC3, 5), (0, 0, 0, 5), (0, 0, 0, 0)):
        dut.we.value, dut.waddr.value, dut.wdata.value, dut.raddr.value = we, wa, wd, ra
        await FallingEdge(dut.clk)
    rec.stop()


@only("ram_sdp")
async def ram(dut):
    lat = 2 if os.environ.get("OUT_REG") else 1
    aw, dw = len(dut.waddr), len(dut.wdata)
    await clock(dut.clk)
    if lat == 1:
        await ram_story(dut)
        dut.we.value = 0
    model, reads = [int(x.value) for x in dut.ram] if lat == 1 else [0] * 2**aw, []
    for k in range(3000):
        we, wa, wd, ra = random.getrandbits(1), random.randrange(2**aw), random.getrandbits(dw), random.randrange(2**aw)
        if random.random() < 0.2:
            ra = wa  # read and write the same word: this RAM returns the old one
        dut.we.value, dut.waddr.value, dut.wdata.value, dut.raddr.value = we, wa, wd, ra
        reads.append(model[ra])
        if we:
            model[wa] = wd
        await FallingEdge(dut.clk)
        if k >= lat - 1:
            assert int(dut.rdata.value) == reads[k - lat + 1], f"cycle {k}"


@only("mult_acc")
async def mult_acc(dut):
    aw, bw, pw = len(dut.a), len(dut.b), len(dut.p)
    await clock(dut.clk)
    acc, out = 0, []
    for k in range(1500):
        a, b = random.randrange(-2 ** (aw - 1), 2 ** (aw - 1)), random.randrange(-2 ** (bw - 1), 2 ** (bw - 1))
        clr = k == 0 or random.random() < 0.1
        dut.a.value, dut.b.value, dut.clr.value = a, b, int(clr)
        acc = a * b if clr else acc + a * b
        out.append(acc)
        await FallingEdge(dut.clk)
        if k >= 2:
            assert dut.p.value.to_signed() == out[k - 2]
