"""Chapter 10: how to find a hidden mistake."""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge, RisingEdge

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)
WRONG = os.environ.get("WRONG") == "1"


# [divide
async def divide(dut, a, b):
    """One division: start, wait for done, return (q, r)."""
    dut.a.value, dut.b.value, dut.start.value = a, b, 1
    await FallingEdge(dut.clk)
    dut.start.value = 0
    while not dut.done.value:
        await FallingEdge(dut.clk)
    return int(dut.q.value), int(dut.r.value)
# ]divide


# [model
def model(a, b):
    """What the block must answer, also for b = 0."""
    return divmod(a, b) if b else (2**32 - 1, a % 2**16)
# ]model


# [weighted
def weighted(w):
    """Random numbers that like the corners."""
    top = 2**w - 1
    return random.choice([
        random.randint(0, top),
        random.randint(0, 15),
        random.randint(top - 15, top),
        2 ** random.randrange(w),
        random.getrandbits(random.randint(1, w)),
    ])
# ]weighted


def bins(a, b):
    q, r = model(a, b)
    return {"b0": b == 0, "small": 0 < a < b, "b1": b == 1, "rest0": b > 1 and a > 0 and r == 0, "bigb": b >= 2**15 and a >= b, "maxa": a == 2**32 - 1}


@only("divider")
async def by_hand(dut):
    """The tests that everybody writes first. They pass even in the wrong version."""
    dut.start.value = 0
    await clock(dut.clk)
    for a, b in ((100, 7), (1000, 10), (0, 5), (7, 100), (65535, 255), (1_000_000, 1), (123_456_789, 1234)):
        assert await divide(dut, a, b) == model(a, b)
    if not WRONG:
        rec = Recorder("10-divide", clk=dut.clk, start=dut.start, busy=dut.busy, steps=dut.steps, q=dut.q, r=dut.r, done=dut.done)
        await divide(dut, 1000, 7)
        await FallingEdge(dut.clk)
        rec.stop()


@only("divider")
async def random_uniform(dut):
    dut.start.value = 0
    await clock(dut.clk)
    random.seed(1)
    failed, first, hits = 0, None, {}
    for k in range(1000):
        a, b = random.getrandbits(32), random.getrandbits(16)
        for n, h in bins(a, b).items():
            hits[n] = hits.get(n, 0) + h
        got = await divide(dut, a, b)
        if got != model(a, b):
            failed += 1
            first = first or (k + 1, a, b, *got, *model(a, b))
    if WRONG:
        assert first
        for n, v in zip(("n", "a", "b", "q", "r", "wantq", "wantr"), first):
            fact(f"10.first.{n}", v)
        fact("10.failed", failed)
    else:
        assert not failed
        for n, h in hits.items():
            fact(f"10.uniform.{n}", h)


@only("divider")
async def random_weighted(dut):
    if WRONG:
        return
    dut.start.value = 0
    await clock(dut.clk)
    random.seed(1)
    hits = {}
    for k in range(1000):
        a, b = weighted(32), weighted(16)
        if k % 20 == 0:
            a = b * random.randint(1, 2**16)
        for n, h in bins(a, b).items():
            hits[n] = hits.get(n, 0) + h
        assert await divide(dut, a, b) == model(a, b)
    for n, h in hits.items():
        fact(f"10.weighted.{n}", h)
    assert all(hits.values())


@only("arbiter")
async def arbiter(dut):
    n = len(dut.req)
    dut.req.value = 0
    await clock(dut.clk)
    last, waiting = 0, [0] * n
    for _ in range(3000):
        req = random.getrandbits(n) | random.getrandbits(n)
        dut.req.value = req
        await FallingEdge(dut.clk)
        order = [(last + i) % n for i in range(1, n + 1)]
        want = next((k for k in order if req >> k & 1), None)
        assert int(dut.grant.value) == (0 if want is None else 1 << want)
        last = last if want is None else want
