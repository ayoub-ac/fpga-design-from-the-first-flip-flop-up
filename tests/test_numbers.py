"""Chapter 8: signed numbers, saturation and fixed point."""
import math
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from book import clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("sat_add")
async def sat_add(dut):
    w = len(dut.a)
    lo, hi = -(2 ** (w - 1)), 2 ** (w - 1) - 1
    await clock(dut.clk)
    pairs = [(a, b) for a in range(lo, hi + 1) for b in range(lo, hi + 1)] if w <= 6 else [(random.choice([lo, hi, -1, 0, 1, random.randint(lo, hi)]), random.choice([lo, hi, -1, 0, 1, random.randint(lo, hi)])) for _ in range(5000)]
    for a, b in pairs:
        dut.a.value, dut.b.value = a, b
        await FallingEdge(dut.clk)
        assert dut.sat.value.to_signed() == max(lo, min(hi, a + b))
        assert dut.wrap.value.to_signed() == (a + b - lo) % 2**w + lo


@only("scale")
async def scale(dut):
    await clock(dut.clk)
    gain = round(0.7 * 2**14)
    fact("08.gain", gain)
    lim = lambda v: max(-32768, min(32767, v))
    out, xs = [], []
    err = {"floor": [], "round": []}
    vec = [(random.randint(-20000, 20000), gain) for _ in range(6000)] + [(random.randint(-32768, 32767), random.randint(-32768, 32767)) for _ in range(3000)]
    for k, (x, g) in enumerate(vec):
        dut.x.value, dut.gain.value = x, g
        xs.append((x, g))
        await FallingEdge(dut.clk)
        if k >= 1:
            x0, g0 = xs[-2]
            f, r = dut.y_floor.value.to_signed(), dut.y.value.to_signed()
            assert f == lim(x0 * g0 >> 14)
            assert r == lim((x0 * g0 + 2**13) >> 14)
            if k <= 6000:
                exact = x0 * g0 / 2**14
                err["floor"].append(f - exact)
                err["round"].append(r - exact)
    for k, e in err.items():
        fact(f"08.{k}.mean", round(sum(e) / len(e), 3))
        fact(f"08.{k}.rms", round(math.sqrt(sum(v * v for v in e) / len(e)), 3))
        fact(f"08.{k}.worst", round(max(map(abs, e)), 3))
