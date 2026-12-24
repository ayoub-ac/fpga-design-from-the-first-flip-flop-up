"""Chapter 21: the logic analyzer, from the pins to the decoded bytes."""
import json
import os
import random
import sys

import cocotb
from cocotb.triggers import FallingEdge, Timer

from book import OUT, clock

sys.path.insert(0, os.path.join(OUT, "..", "tools"))
from la import decode_spi  # noqa: E402

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("la_core")
async def la_core(dut):
    aw = len(dut.after_t)
    depth = 2**aw
    for s in (dut.probe, dut.arm, dut.divide, dut.mask, dut.value, dut.edges, dut.after_t, dut.rd_en):
        s.value = 0
    await clock(dut.clk)
    for trial in range(12):
        divide = random.choice([0, 0, 1, 4])
        after = random.randint(1, depth - 2)
        bit = random.randrange(8)
        level = random.getrandbits(1)
        dut.divide.value, dut.after_t.value = divide, after
        dut.mask.value, dut.value.value, dut.edges.value = 1 << bit, level << bit, 1 << bit
        history = []

        async def world():
            v = 0
            while True:
                await FallingEdge(dut.clk)
                if random.random() < 0.05:
                    v ^= 1 << random.randrange(8)
                dut.probe.value = v
                if int(dut.sample.value):
                    history.append(v)
        task = cocotb.start_soon(world())
        for _ in range(30):
            await FallingEdge(dut.clk)
        dut.arm.value = 1
        await FallingEdge(dut.clk)
        dut.arm.value = 0
        while not int(dut.done.value):
            await FallingEdge(dut.clk)
        task.cancel()
        got = []
        for _ in range(depth):
            await FallingEdge(dut.clk)
            await FallingEdge(dut.clk)
            got.append(int(dut.rd_data.value))
            dut.rd_en.value = 1
            await FallingEdge(dut.clk)
            dut.rd_en.value = 0
        # the trigger sample is where the settings say
        t = depth - 1 - after
        assert got[t] >> bit & 1 == level and got[t - 1] >> bit & 1 == 1 - level, (trial, t)
        # the samples are a part of what was at the inputs, without a gap
        n = len(history)
        assert any(history[k:k + depth] == got for k in range(max(0, n - depth - 40), n - depth + 1)), trial


@only("la_top")
async def la_top(dut):
    """The PC sets the trigger over the UART; the inputs see the EEPROM read of Chapter 18."""
    bit_ps = 200_000
    dut.rxd.value, dut.pins.value = 1, 0b1001
    await clock(dut.clk)
    received = []

    async def listen():
        while True:
            await FallingEdge(dut.txd)
            v = 0
            await Timer(bit_ps * 3 // 2, "ps")
            for i in range(8):
                v |= int(dut.txd.value) << i
                await Timer(bit_ps, "ps")
            assert int(dut.txd.value) == 1
            received.append(v)

    cocotb.start_soon(listen())

    async def send(*data):
        for b in data:
            for level in [0] + [b >> i & 1 for i in range(8)] + [1]:
                dut.rxd.value = level
                await Timer(bit_ps, "ps")

    async def command(*data):
        n = len(received)
        await send(*data)
        while len(received) == n:
            await Timer(bit_ps, "ps")
        return received[-1]

    depth = 1024
    await command(ord("D"), 0, 0)
    await command(ord("P"), 900 >> 8, 900 & 255)
    await command(ord("T"), 1, 0, 1)  # input 0, level 0, must have changed
    assert await command(ord("A")) == ord("B")
    await Timer(3, "us")

    wave = json.load(open(os.path.join(OUT, "waves", "18-read.json")))["signals"]
    events = sorted((t, i, v) for i, n in enumerate(("cs_n", "sck", "mosi", "miso")) for t, v in wave[n])
    pins, last = [1, 0, 0, 1], 0
    for t, i, v in events:
        if t > last:
            await Timer(round(t - last), "ps")
            last = t
        pins[i] = int(v) if v in "01" else random.getrandbits(1) if v == "X" else 1
        dut.pins.value = sum(b << k for k, b in enumerate(pins))
    while await command(ord("S")) != ord("D"):
        await Timer(1, "us")
    received.clear()
    await send(ord("R"))
    while len(received) < depth:
        await Timer(bit_ps, "ps")
    spi = decode_spi(received, 0, 1, 2, 3)
    assert [a for _, a, _ in spi] == [0x03, 0x12, 0x34, 0x00] and spi[3][2] == 0x7E, spi
    json.dump({"samples": received, "spi": spi, "trigger": depth - 1 - 900}, open(os.path.join(OUT, "la.json"), "w"))
    # the analyzer is ready for the next capture
    assert await command(ord("A")) == ord("B")
