"""Chapter 16: the filter in both forms against exact integers in Python."""
import json
import math
import os
import random
import re

import cocotb
from cocotb.triggers import FallingEdge

from book import OUT, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)
text = open(os.path.join(OUT, "..", "rtl", "fir_pkg.vhd")).read()
half = [int(v) for v in re.findall(r"-?\d+", text[text.index("symmetric") + 9:text.index("constant HALF ")])]
H = half + half[::-1]


def model(xs, n):
    v = (sum(h * xs[n - k] for k, h in enumerate(H) if n >= k) + 2**16) >> 17
    return max(-32768, min(32767, v))


@only("fir_sym")
async def fir_sym(dut):
    assert len(H) == 64
    dut.x.value = 0
    await clock(dut.clk)
    xs, ys = [], []

    async def push(x):
        dut.x.value = x
        xs.append(x)
        await FallingEdge(dut.clk)
        ys.append(dut.y.value.to_signed())

    for x in [16384] + [0] * 140:
        await push(x)
    lat = next(k for k in range(141) if all(ys[n] == model(xs, n - k) for n in range(k, 141)))
    fact("16.latency", lat + 1)
    for _ in range(600):
        await push(random.choice([random.randint(-32768, 32767), random.choice([-32768, 32767])]))
    for sign in (1, -1):  # the worst signal: the signs of the coefficients
        for h in H:
            await push(32767 if h * sign > 0 else -32768)
    for _ in range(70):
        await push(0)
    assert 32767 in ys and -32768 in ys
    for n in range(lat, len(xs)):
        assert ys[n] == model(xs, n - lat), n
    # gain at some frequencies, measured with sine waves
    points = []
    for f in (1, 4, 7, 9, 10, 11, 12, 13, 14, 15, 16, 18, 21, 25, 30, 37, 45):
        start = len(ys) + 80
        for n in range(280):
            await push(round(30000 * math.sin(2 * math.pi * f / 100 * n)))
        seg = ys[start:start + 200]
        re_ = sum(v * math.cos(2 * math.pi * f / 100 * k) for k, v in enumerate(seg))
        im = sum(v * math.sin(2 * math.pi * f / 100 * k) for k, v in enumerate(seg))
        points.append([f, round(20 * math.log10(max(math.hypot(re_, im) / 100 / 30000, 1e-6)), 2)])
    json.dump(points, open(os.path.join(OUT, "fir_measured.json"), "w"))


@only("fir_serial")
async def fir_serial(dut):
    dut.x.value, dut.x_valid.value = 0, 0
    await clock(dut.clk)
    xs, ys = [], []
    for k in range(260):
        x = random.randint(-32768, 32767) if k > 70 else 16384 * (k == 0)
        xs.append(x)
        dut.x.value, dut.x_valid.value = x, 1
        await FallingEdge(dut.clk)
        dut.x_valid.value = 0
        n = 1
        while not int(dut.y_valid.value) and n < 90:
            await FallingEdge(dut.clk)
            n += 1
        assert n < 90
        ys.append(dut.y.value.to_signed())
        assert ys[-1] == model(xs, k), (k, ys[-1], model(xs, k))
    fact("16.serial.latency", n)
    # new samples every 64 cycles: the results of consecutive samples overlap in the pipeline
    got = []
    for k in range(40):
        x = random.randint(-32768, 32767)
        xs.append(x)
        dut.x.value, dut.x_valid.value = x, 1
        for i in range(64):
            await FallingEdge(dut.clk)
            dut.x_valid.value = 0
            if int(dut.y_valid.value):
                got.append(dut.y.value.to_signed())
    assert got == [model(xs, 260 + k) for k in range(len(got))] and len(got) >= 38
