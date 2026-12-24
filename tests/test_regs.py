"""Chapter 7: registers."""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from book import Recorder, clock

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("tick")
async def tick(dut):
    p = int(os.environ["PERIOD"])
    dut.en.value = 1
    await clock(dut.clk)
    seen = []
    for k in range(6 * p):
        await FallingEdge(dut.clk)
        if int(dut.tick.value):
            seen.append(k)
    assert len(seen) >= 5 and all(b - a == p for a, b in zip(seen, seen[1:]))
    dut.en.value = 0
    await FallingEdge(dut.clk)
    for _ in range(2 * p):
        await FallingEdge(dut.clk)
        assert int(dut.tick.value) == 0


@only("edge_detect")
async def edge_detect(dut):
    dut.d.value = 0
    await clock(dut.clk)
    rec = Recorder("07-edge", clk=dut.clk, d=dut.d, d_1=dut.d_1, rise=dut.rise, fall=dut.fall)
    last = 0
    for k, d in enumerate([0, 1, 1, 1, 0, 0, 1, 0, 0] + [random.getrandbits(1) for _ in range(300)]):
        dut.d.value = d
        await FallingEdge(dut.clk)
        assert (int(dut.rise.value), int(dut.fall.value)) == (int(d and not last), int(last and not d))
        last = d
        if k == 8:
            rec.stop()


@only("pwm")
async def pwm(dut):
    w = len(dut.duty) - 1
    n = 2**w
    dut.duty.value = 3
    await clock(dut.clk)
    for _ in range(2 * n):
        await FallingEdge(dut.clk)
    if n == 8:
        rec = Recorder("07-pwm", clk=dut.clk, cnt=dut.cnt, duty=dut.duty, duty_r=dut.duty_r, q=dut.q)
        for _ in range(3):
            await FallingEdge(dut.clk)
        dut.duty.value = 6
        for _ in range(17):
            await FallingEdge(dut.clk)
        rec.stop()
    for duty in [0, 1, n // 2, n - 1, n] + [random.randint(0, n) for _ in range(12)]:
        dut.duty.value = duty
        for _ in range(2 * n + 1):
            await FallingEdge(dut.clk)
        high = 0
        for _ in range(n):
            await FallingEdge(dut.clk)
            high += int(dut.q.value)
        assert high == duty


@only("debounce")
async def debounce(dut):
    n = int(os.environ["N"])
    dut.btn.value = 0
    await clock(dut.clk)
    for _ in range(3):
        await FallingEdge(dut.clk)
    rec = Recorder("07-debounce", clk=dut.clk, btn=dut.btn, sync=dut.sync, cnt=dut.cnt, q=dut.q)
    for b in (1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1):
        dut.btn.value = b
        await FallingEdge(dut.clk)
    rec.stop()
    assert int(dut.q.value) == 1
    # random bouncing never changes the output, a stable level always does
    for level in [0, 1] * 20:
        for _ in range(random.randrange(30)):
            dut.btn.value = random.getrandbits(1) if random.random() < 0.7 else level
            await FallingEdge(dut.clk)
            if random.random() < 0.3:
                dut.btn.value = 1 - level
                await FallingEdge(dut.clk)
        dut.btn.value = level
        for _ in range(n + 3):
            await FallingEdge(dut.clk)
        assert int(dut.q.value) == level
    # shorter than n: ignored
    for _ in range(10):
        dut.btn.value = 0
        for _ in range(random.randint(1, n - 1)):
            await FallingEdge(dut.clk)
            assert int(dut.q.value) == 1
        dut.btn.value = 1
        for _ in range(n + 3):
            await FallingEdge(dut.clk)
            assert int(dut.q.value) == 1


@only("swap")
async def swap(dut):
    var = os.environ.get("USE_VAR") == "1"
    for s, v in ((dut.load, 0), (dut.swap, 0), (dut.d1, 3), (dut.d2, 12)):
        s.value = v
    await clock(dut.clk)
    dut.load.value = 1
    await FallingEdge(dut.clk)
    rec = Recorder(f"07-swap-{'var' if var else 'sig'}", clk=dut.clk, load=dut.load, swap=dut.swap, a=dut.a, b=dut.b)
    await FallingEdge(dut.clk)
    dut.load.value = 0
    await FallingEdge(dut.clk)
    out = []
    for _ in range(3):
        dut.swap.value = 1
        await FallingEdge(dut.clk)
        out.append((int(dut.a.value), int(dut.b.value)))
        dut.swap.value = 0
        await FallingEdge(dut.clk)
    rec.stop()
    assert out == ([(12, 12)] * 3 if var else [(12, 3), (3, 12), (12, 3)])
