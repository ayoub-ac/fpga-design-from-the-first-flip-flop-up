"""Chapter 9: state machines."""
import os
import random

import cocotb
from cocotb.simtime import get_sim_time
from cocotb.triggers import FallingEdge, RisingEdge, Timer, with_timeout

from book import Recorder, clock

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("press")
async def press(dut):
    t_long = int(os.environ["T_LONG"])
    dut.btn.value, dut.tick.value = 0, 1
    await clock(dut.clk)
    counts = {"short": 0, "long": 0}

    async def hold(n, pause=4):
        for level, k in ((1, n), (0, pause)):
            dut.btn.value = level
            for _ in range(k):
                await FallingEdge(dut.clk)
                counts["short"] += int(dut.short.value)
                counts["long"] += int(dut.long.value)

    await hold(0, 2)
    rec = Recorder("09-press", clk=dut.clk, btn=dut.btn, state=dut.state, timer=dut.timer, short=dut.short, long=dut.long)
    await hold(3)
    await hold(t_long + 4)
    rec.stop()
    assert counts == {"short": 1, "long": 1}
    for _ in range(200):
        counts.update(short=0, long=0)
        n = random.randint(1, 2 * t_long)
        await hold(n)
        # t_long ticks are counted after the edge that enters PRESSED
        assert counts == ({"short": 1, "long": 0} if n <= t_long else {"short": 0, "long": 1}), n


# [model
async def led_model(dut, words):
    """Measures every pulse and collects 24 bits to a color."""
    bits, end = [], None
    while True:
        await RisingEdge(dut.dout)
        start = get_sim_time("ns")
        if end is not None and bits:
            assert 580 <= start - end <= 1000, "low time"
        await FallingEdge(dut.dout)
        end = get_sim_time("ns")
        high = end - start
        assert 220 <= high <= 380 or 580 <= high <= 1000, "high time"
        bits.append(high > 500)
        if len(bits) == 24:
            words.append(sum(b << (23 - i) for i, b in enumerate(bits)))
            bits = []
# ]model


@only("led_chain")
async def led_chain(dut):
    dut.valid.value, dut.color.value = 0, 0
    await clock(dut.clk)
    got, sent = [], []
    cocotb.start_soon(led_model(dut, got))

    async def send(c, more):
        dut.color.value, dut.valid.value = c, 1
        while True:
            await Timer(1, "ns")
            taken = int(dut.ready.value)
            await FallingEdge(dut.clk)
            if taken:
                break
        sent.append(c)
        if not more:
            dut.valid.value = 0

    await send(0xA50F33, True)
    rec = Recorder("09-led", dout=dut.dout, state=dut.state, bits=dut.bits, ready=dut.ready)
    await Timer(6, "us")
    rec.stop()
    colors = [random.getrandbits(24) for _ in range(5)] + [0, 0xFFFFFF]
    for k, c in enumerate(colors):
        await send(c, k < len(colors) - 1)
    await with_timeout(FallingEdge(dut.dout), 40, "us")
    await Timer(40, "us")
    assert got == sent
    # the chain takes the colors after a pause of more than 280 us
    t0 = get_sim_time("us")
    await RisingEdge(dut.ready)
    assert get_sim_time("us") - t0 > 230
