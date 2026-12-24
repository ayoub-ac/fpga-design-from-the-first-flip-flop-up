"""Chapters 11 to 14: pipelines, resets and clock domains."""
import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("sum8")
async def sum8(dut):
    w, name = len(dut.d) // 8, os.environ["RUN"]
    lat = 2 + os.environ["REGS"].count("1")
    limit = 5 * 2 ** (w - 1)
    random.seed(3)
    dut.limit.value, dut.valid_i.value, dut.d.value = limit, 0, 0
    await clock(dut.clk)
    for _ in range(6):
        await FallingEdge(dut.clk)
    rec = Recorder(name, clk=dut.clk, valid_i=dut.valid_i, valid_o=dut.valid_o, sum=dut.sum, over=dut.over) if name in ("12-sum8-0", "12-sum8-7") else None
    pipe = []
    for k in range(400):
        v = [random.getrandbits(w) for _ in range(8)]
        valid = int(k in (1, 2, 4)) if k < 12 else random.getrandbits(1)
        dut.d.value, dut.valid_i.value = sum(x << (w * i) for i, x in enumerate(v)), valid
        pipe.append((valid, sum(v)))
        await FallingEdge(dut.clk)
        if k == 9 and rec:
            rec.stop()
        if k >= lat - 1:
            valid, s = pipe[k - lat + 1]
            assert int(dut.valid_o.value) == valid
            assert int(dut.sum.value) == s and int(dut.over.value) == (s > limit)


@only("reset_sync")
async def reset_sync(dut):
    n = 3
    dut.rst_async.value = 0
    await clock(dut.clk)
    assert int(dut.rst.value) == 1  # initial value: the design starts in reset
    for _ in range(6):
        await FallingEdge(dut.clk)
    rec = Recorder("13-reset", clk=dut.clk, rst_async=dut.rst_async, chain=dut.chain, rst=dut.rst)
    await Timer(7, "ns")
    dut.rst_async.value = 1
    await Timer(1, "ns")
    assert int(dut.rst.value) == 1
    await Timer(13, "ns")
    dut.rst_async.value = 0
    for k in range(6):
        await RisingEdge(dut.clk)
        await Timer(1, "ns")
        assert int(dut.rst.value) == int(k < n - 1)
    rec.stop()


def two_clocks(dut, ta, tb):
    cocotb.start_soon(Clock(dut.clk_a, ta, "ps").start())
    cocotb.start_soon(Clock(dut.clk_b, tb, "ps").start())


@only("pulse_cross")
async def pulse_cross(dut):
    dut.pulse_a.value = 0
    ta, tb = 10000, int(os.environ["TB"])
    two_clocks(dut, ta, tb)
    got = 0

    async def listen():
        nonlocal got
        while True:
            await FallingEdge(dut.clk_b)
            got += int(dut.pulse_b.value)
    await FallingEdge(dut.clk_a)
    cocotb.start_soon(listen())
    rec = Recorder(f"14-pulse-{tb}", clk_a=dut.clk_a, pulse_a=dut.pulse_a, toggle_a=dut.toggle_a, clk_b=dut.clk_b, toggle_b=dut.toggle_b, pulse_b=dut.pulse_b)
    sent = 0
    gap = 2 + 2 * tb // ta
    for k in range(200):
        dut.pulse_a.value = 1
        await FallingEdge(dut.clk_a)
        dut.pulse_a.value = 0
        sent += 1
        for _ in range(gap + (random.randrange(4) if k else 4)):
            await FallingEdge(dut.clk_a)
        if k == 1:
            rec.stop()
    await Timer(10 * tb, "ps")
    assert got == sent


@only("word_cross")
async def word_cross(dut):
    dut.send_a.value, dut.data_a.value = 0, 0
    two_clocks(dut, 10000, int(os.environ["TB"]))
    got, sent = [], []

    async def listen():
        while True:
            await FallingEdge(dut.clk_b)
            if int(dut.new_b.value):
                got.append(int(dut.data_b.value))
    await FallingEdge(dut.clk_a)
    cocotb.start_soon(listen())
    rec = Recorder("14-word", clk_a=dut.clk_a, send_a=dut.send_a, busy_a=dut.busy_a, hold=dut.hold, req_a=dut.req_a, clk_b=dut.clk_b, req_b=dut.req_b, new_b=dut.new_b, data_b=dut.data_b) if os.environ["TB"] == "7300" else None
    cycles = 0
    for k in range(150):
        v = 0xCAFE if k == 0 else random.getrandbits(16)
        dut.data_a.value, dut.send_a.value = v, 1
        await FallingEdge(dut.clk_a)
        dut.send_a.value = 0
        dut.data_a.value = random.getrandbits(16)  # the input may change at once
        sent.append(v)
        while int(dut.busy_a.value):
            await FallingEdge(dut.clk_a)
            cycles += 1
        if k == 0 and rec:
            await FallingEdge(dut.clk_a)
            rec.stop()
    await Timer(200, "ns")
    assert got == sent
    fact(f"14.word.cycles.{os.environ['TB']}", round(cycles / 150 + 1, 1))


@only("count_cross")
async def count_cross(dut):
    gray = os.environ.get("GRAY") == "1"
    two_clocks(dut, 10000, 7300)
    wrong, n, worst, last = 0, 0, None, None
    await Timer(100, "ns")
    rec = Recorder(f"14-count-{'gray' if gray else 'bin'}", clk_a=dut.clk_a, cnt_a=dut.cnt_a, clk_b=dut.clk_b, cnt_b=dut.cnt_b)
    for k in range(4000):
        await FallingEdge(dut.clk_b)
        a, b = int(dut.cnt_a.value), int(dut.cnt_b.value)
        late = (a - b) % 16
        n += 1
        if late > 3:
            wrong += 1
            worst = worst or (k, a, b)
        if k == 40:
            rec.stop()
    fact(f"14.count.{'gray' if gray else 'bin'}.wrong", wrong)
    fact("14.count.n", n)
    assert (wrong == 0) == gray, (wrong, worst)
