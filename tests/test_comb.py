"""Chapter 6: combinational VHDL."""
import os
import random

import cocotb
from cocotb.triggers import Timer

from book import Recorder

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


@only("alu")
async def alu(dut):
    w = len(dut.a)
    m = 2**w - 1
    for k in range(4000):
        a, b, op = random.getrandbits(w), random.getrandbits(w), random.randrange(8)
        if k % 5 == 0:
            b = a
        dut.a.value, dut.b.value, dut.op.value = a, b, op
        await Timer(1, "ns")
        y = [a + b, a - b, a & b, a | b, a ^ b, a << 1, a >> 1, b][op] & m
        assert int(dut.y.value) == y and int(dut.zero.value) == (y == 0)


@only("prio_enc")
async def prio_enc(dut):
    n = len(dut.req)
    for req in range(2**n):
        dut.req.value = req
        await Timer(1, "ns")
        assert int(dut.found.value) == (req > 0)
        # 'range counts down, so the last assignment belongs to bit 0
        assert int(dut.index.value) == ((req & -req).bit_length() - 1 if req else 0)


@only("hex7seg")
async def hex7seg(dut):
    lit = ["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg", "abcefg", "cdefg", "adef", "bcdeg", "adefg", "aefg"]
    for d in range(16):
        dut.digit.value = d
        await Timer(1, "ns")
        assert int(dut.seg_n.value) == 127 ^ sum(1 << "abcdefg".index(c) for c in lit[d]), d


@only("rotate")
async def rotate(dut):
    w = len(dut.d)
    for _ in range(500):
        d, s = random.getrandbits(w), random.randrange(w)
        dut.d.value, dut.sh.value = d, s
        await Timer(1, "ns")
        assert int(dut.q.value) == (d << s | d >> (w - s)) & (2**w - 1)


@only("valve")
async def valve(dut):
    fixed = os.environ.get("FIXED") == "1"
    steps = [(0, 1, 0), (1, 0, 0), (1, 0, 1), (1, 0, 0), (0, 0, 0), (0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 0, 0), (0, 1, 0)]
    dut.level_low.value, dut.level_high.value, dut.manual.value = steps[0]
    await Timer(1, "ns")
    rec = Recorder(f"06-valve-{'good' if fixed else 'bad'}", level_low=dut.level_low, level_high=dut.level_high, manual=dut.manual, open_v=dut.open_v)
    seen = []
    for low, high, man in steps:
        dut.level_low.value, dut.level_high.value, dut.manual.value = low, high, man
        await Timer(10, "ns")
        want = 1 if man else (0 if high else low)
        seen.append(int(dut.open_v.value) == want)
    rec.stop()
    assert all(seen) == fixed, seen
