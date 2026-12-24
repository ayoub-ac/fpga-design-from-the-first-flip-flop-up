"""Chapter 15: FIFOs and tables."""
import math
import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


async def writer(clk, dut, words, chance, sent):
    k = 0
    while k < len(words):
        valid = int(random.random() < chance[0])
        dut.wr_valid.value, dut.wr_data.value = valid, words[k]
        await Timer(1, "ps")
        taken = valid and int(dut.wr_ready.value)
        await FallingEdge(clk)
        if taken:
            sent.append(words[k])
            k += 1
    dut.wr_valid.value = 0


async def reader(clk, dut, got, chance):
    while True:
        ready = int(random.random() < chance[1])
        dut.rd_ready.value = ready
        await Timer(1, "ps")
        if ready and int(dut.rd_valid.value):
            got.append(int(dut.rd_data.value))
        await FallingEdge(clk)


@only("fifo")
async def fifo(dut):
    depth = 2 ** (len(dut.count) - 1)
    dut.rst.value, dut.wr_valid.value, dut.rd_ready.value, dut.wr_data.value = 0, 0, 0, 0
    await clock(dut.clk)
    if depth == 8:
        rec = Recorder("15-fifo", clk=dut.clk, wr_valid=dut.wr_valid, wr_data=dut.wr_data, count=dut.count, rd_valid=dut.rd_valid, rd_data=dut.rd_data, rd_ready=dut.rd_ready)
        for v, d, r in ((1, 0x11, 0), (1, 0x22, 0), (1, 0x33, 0), (0, 0, 0), (0, 0, 1), (0, 0, 1), (0, 0, 0), (0, 0, 1), (0, 0, 1)):
            dut.wr_valid.value, dut.wr_data.value, dut.rd_ready.value = v, d, r
            await FallingEdge(dut.clk)
        rec.stop()
    chance, got, sent = [0.9, 0.2], [], []
    cocotb.start_soon(reader(dut.clk, dut, got, chance))
    words = [random.getrandbits(8) for _ in range(3000)]
    task = cocotb.start_soon(writer(dut.clk, dut, words, chance, sent))
    full = empty = 0
    while not task.done():
        await FallingEdge(dut.clk)
        full += int(dut.count.value) == depth
        empty += int(dut.count.value) == 0
        assert int(dut.count.value) <= depth
        if random.random() < 0.01:
            chance[0], chance[1] = random.choice([(1, 1), (0.9, 0.2), (0.2, 0.9), (1, 0), (0, 1)]) if depth < 100 else random.choice([(1, 1), (1, 0.1), (0.1, 1)])
    chance[1] = 1
    for _ in range(depth + 4):
        await FallingEdge(dut.clk)
    assert got == sent == words
    assert empty > 0 and (full > 10 or depth > 100)
    # one word in and one out in every cycle
    chance[1] = 1
    n0 = len(got)
    dut.wr_valid.value = 1
    for _ in range(100):
        await FallingEdge(dut.clk)
    assert len(got) - n0 >= 98


@only("fifo_async")
async def fifo_async(dut):
    ta, tb = (int(x) for x in os.environ["CLOCKS"].split(","))
    dut.wr_rst.value, dut.rd_rst.value, dut.wr_valid.value, dut.rd_ready.value, dut.wr_data.value = 1, 1, 0, 0, 0
    cocotb.start_soon(Clock(dut.wr_clk, ta, "ps").start())
    cocotb.start_soon(Clock(dut.rd_clk, tb, "ps").start())
    await Timer(200, "ns")
    dut.wr_rst.value, dut.rd_rst.value = 0, 0
    await FallingEdge(dut.wr_clk)
    chance, got, sent = [1, 1], [], []
    words = [random.getrandbits(8) for _ in range(2500)]
    if ta == 10000:
        rec = Recorder("15-async", wr_clk=dut.wr_clk, wr_valid=dut.wr_valid, wr_data=dut.wr_data, wgray=dut.wgray, rd_clk=dut.rd_clk, wgray_2=dut.wgray_2, rd_valid=dut.rd_valid, rd_data=dut.rd_data)
    cocotb.start_soon(reader(dut.rd_clk, dut, got, chance))
    if ta == 10000:
        await writer(dut.wr_clk, dut, [0x11, 0x22], chance, [])
        await Timer(70, "ns")
        rec.stop()
        got.clear()
    task = cocotb.start_soon(writer(dut.wr_clk, dut, words, chance, sent))
    blocked = 0
    while not task.done():
        await FallingEdge(dut.wr_clk)
        blocked += int(dut.wr_valid.value) and not int(dut.wr_ready.value)
        if random.random() < 0.01:
            chance[0], chance[1] = random.choice([(1, 1), (1, 0.1), (0.1, 1), (1, 0)])
    chance[1] = 1
    await Timer(400 * tb, "ps")
    assert got == sent == words
    assert blocked > 10


@only("dds")
async def dds(dut):
    f = 1_000_000
    step = round(f / 100e6 * 2**32)
    fact("15.dds.step", step)
    dut.step.value = step
    await clock(dut.clk)
    rec = Recorder("15-dds", clk=dut.clk, sine=dut.sine)
    phase, worst = 0, 0
    for k in range(1000):
        await FallingEdge(dut.clk)
        want = round(32767 * math.sin(2 * math.pi * (phase >> 22) / 1024))
        assert abs(dut.sine.value.to_signed() - want) <= 1
        phase = (phase + step) % 2**32
        if k == 249:
            rec.stop()
