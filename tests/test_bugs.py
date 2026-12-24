"""Chapter 22: every bug shows itself in the wrong version and is gone in the right one."""
import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.simtime import get_sim_time
from cocotb.triggers import FallingEdge, RisingEdge, Timer

from book import Recorder, clock, fact

FIXED = os.environ["FIXED"] == "1"
NAME = "22-" + os.environ["DUT"] + ("-ok" if FIXED else "")
CASES = {}


def case(f):
    CASES[f.__name__] = f
    return f


def sgn(h):
    return h.value.to_signed()


@case
async def bug01(dut):
    await clock(dut.clk)
    rec = Recorder(NAME, clk=dut.clk, cnt=dut.cnt, tick=dut.tick)
    ticks = []
    for k in range(60):
        await FallingEdge(dut.clk)
        if k == 24:
            rec.stop()
        if int(dut.tick.value):
            ticks.append(k)
    return ticks[1] - ticks[0] == 10


@case
async def bug02(dut):
    await clock(dut.clk)
    rec, ok = Recorder(NAME, clk=dut.clk, a=dut.a, b=dut.b, avg=dut.avg), True
    for a, b in ((10, 20), (100, 120), (100, 150), (130, 140), (200, 250)):
        dut.a.value, dut.b.value = a, b
        await FallingEdge(dut.clk)
        ok &= int(dut.avg.value) == (a + b) // 2
    rec.stop()
    return ok


@case
async def bug03(dut):
    dut.limit.value = 60
    await clock(dut.clk)
    rec, ok = Recorder(NAME, clk=dut.clk, temp=dut.temp, limit=dut.limit, alarm=dut.alarm), True
    for t in (25, 59, 61, 10, 1, -2, -10):
        dut.temp.value = t % 256
        await FallingEdge(dut.clk)
        ok &= int(dut.alarm.value) == (t > 60)
    rec.stop()
    return ok


@case
async def bug04(dut):
    dut.rd.value, dut.addr.value = 0, 0
    await clock(dut.clk)
    rec, got = Recorder(NAME, clk=dut.clk, rd=dut.rd, addr=dut.addr, valid=dut.valid, data=dut.data), []
    for a in (None, 3, 4, 5, None, None, None):
        dut.rd.value = int(a is not None)
        dut.addr.value = a or 0
        await Timer(3, "ns")
        if int(dut.valid.value):  # the receiver looks just before the clock edge
            got.append(int(dut.data.value))
        await FallingEdge(dut.clk)
    rec.stop()
    return got == [9, 16, 25]


@case
async def bug05(dut):
    dut.valid.value, dut.ready.value = 0, 0
    await clock(dut.clk)
    rec, n = Recorder(NAME, clk=dut.clk, valid=dut.valid, ready=dut.ready, words=dut.words), 0
    for v, r in ((0, 1), (1, 1), (1, 1), (1, 0), (1, 0), (1, 1), (0, 1), (0, 0), (1, 0), (1, 1), (0, 0)):
        dut.valid.value, dut.ready.value = v, r
        n += v and r
        await FallingEdge(dut.clk)
    rec.stop()
    return int(dut.words.value) == n


@case
async def bug06(dut):
    dut.have.value = 0
    await clock(dut.clk)
    rec, n = Recorder(NAME, clk=dut.clk, have=dut.have, valid=dut.valid, ready=dut.ready), 0
    for k in range(9):
        dut.have.value = int(k > 0)
        await FallingEdge(dut.clk)
        n += int(dut.moved.value)
    rec.stop()
    return n > 3


@case
async def bug07(dut):
    for s in (dut.start, dut.done_a, dut.done_b):
        s.value = 0
    await clock(dut.clk)
    rec = Recorder(NAME, clk=dut.clk, start=dut.start, state=dut.state, done_a=dut.done_a, done_b=dut.done_b, busy=dut.busy)
    finished = 0
    for ta, tb in ((3, 5), (4, 4)):
        dut.start.value = 1
        await FallingEdge(dut.clk)
        dut.start.value = 0
        for k in range(1, 9):
            dut.done_a.value, dut.done_b.value = int(k == ta), int(k == tb)
            await FallingEdge(dut.clk)
        finished += not int(dut.busy.value)
    rec.stop()
    return finished == 2


@case
async def bug08(dut):
    dut.button.value = 0
    await clock(dut.clk)
    rec = Recorder(NAME, clk=dut.clk, button=dut.button, button_1=dut.button_1, button_2=dut.button_2, state=dut.state)

    async def press(start_ps, length_ps):
        """The button changes start_ps after a clock edge."""
        await RisingEdge(dut.clk)
        await Timer(start_ps, "ps")
        dut.button.value = 1
        await Timer(length_ps, "ps")
        dut.button.value = 0
        await Timer(25, "ns")
        return bin(int(dut.state.value)).count("1") == 1

    good = [await press(3000, 10000), await press(8800, 10000)]  # the second one ends in the window of 1.5 ns
    rec.stop()
    if not FIXED:
        assert good == [True, False], good
    random.seed(4)
    bad, n = 0, 1000
    for _ in range(n):
        before = bin(int(dut.state.value)).count("1") == 1
        after = await press(random.randrange(1, 10000), 10000)
        bad += before and not after
        if not after and not FIXED:
            break
    return bad == 0 and all(good)


@case
async def bug09(dut):
    cocotb.start_soon(Clock(dut.clk_a, 10000, "ps").start())
    cocotb.start_soon(Clock(dut.clk_b, 7300, "ps").start())
    await Timer(50, "ns")
    rec, bad, last = Recorder(NAME, clk_a=dut.clk_a, cnt=dut.cnt, clk_b=dut.clk_b, seen=dut.seen), 0, None
    gray = [k ^ k >> 1 for k in range(16)]
    n = 16 if FIXED else 10
    for k in range(3000):
        await FallingEdge(dut.clk_b)
        v = gray.index(int(dut.seen.value))
        if last is not None and (v >= n or (v - last) % n > 1):
            bad += 1
            if bad == 1:
                fact("22.bug09.first", [get_sim_time("ns") - 50, last, v])
        last = v
        if k == 200:
            rec.stop()
    fact(f"22.bug09.{'ok' if FIXED else 'bad'}", bad)
    return bad == 0


@case
async def bug10(dut):
    dut.first.value, dut.a.value, dut.b.value = 0, 0, 0
    await clock(dut.clk)
    rec = Recorder(NAME, clk=dut.clk, first=dut.first, a=dut.a, b=dut.b, prod=dut.prod, acc=dut.acc)
    ok = True
    for packet in ((2, 3, 4), (5, 6, 7)):
        for i, a in enumerate(packet):
            dut.a.value, dut.b.value, dut.first.value = a, 10, int(i == 0)
            await FallingEdge(dut.clk)
            if i == 0 and packet[0] == 5:
                ok &= sgn(dut.acc) == 90
    dut.a.value, dut.first.value = 0, 0
    await FallingEdge(dut.clk)
    ok &= sgn(dut.acc) == 180
    await FallingEdge(dut.clk)
    rec.stop()
    return ok


@case
async def bug11(dut):
    """Both versions calculate the same; the difference is in the timing report."""
    dut.period.value = 20000
    await clock(dut.clk)
    for period in [20000, 60000, 65535, 1000, 1, 7] + [random.randint(1, 65535) for _ in range(60)]:
        dut.period.value = period
        for _ in range(62 if FIXED else 2):  # the slow version needs up to two divisions
            await FallingEdge(dut.clk)
        assert int(dut.rpm.value) == 60_000_000 // period
    return FIXED


@case
async def bug12(dut):
    """Both versions add the same; the difference is in the utilization report."""
    dut.rst.value, dut.a.value, dut.b.value = 0, 0, 0
    await clock(dut.clk)
    total, sums = 0, []
    for _ in range(300):
        a, b = random.randint(-2**24, 2**24 - 1), random.randint(-2**17, 2**17 - 1)
        dut.a.value, dut.b.value = a, b
        total += a * b
        sums.append((total + 2**47) % 2**48 - 2**47)
        await FallingEdge(dut.clk)
        if len(sums) > 2:
            assert sgn(dut.p) == sums[-3]
    return FIXED


@cocotb.test()
async def bug(dut):
    assert await CASES[os.environ["DUT"]](dut) == FIXED
