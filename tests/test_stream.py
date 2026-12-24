"""Chapter 19: valid and ready."""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge, Timer

from book import Recorder, clock, fact

only = lambda name: cocotb.test(skip=os.environ.get("DUT") != name)


# [source
async def source(clk, valid, ready, data, words, chance):
    """Offers words with random pauses and never takes one back."""
    for w in words:
        while random.random() > chance:
            await FallingEdge(clk)
        data.value, valid.value = w, 1
        await Timer(1, "ps")
        while not int(ready.value):
            await FallingEdge(clk)
            await Timer(1, "ps")
        await FallingEdge(clk)
        valid.value = 0
# ]source


@only("skid")
async def skid(dut):
    dut.rst.value, dut.s_valid.value, dut.s_data.value, dut.m_ready.value = 0, 0, 0, 0
    await clock(dut.clk)
    rec = Recorder("19-skid", clk=dut.clk, s_valid=dut.s_valid, s_ready=dut.s_ready, s_data=dut.s_data, m_valid=dut.m_valid, m_ready=dut.m_ready, m_data=dut.m_data)
    got, k = [], 0
    ready = [1, 1, 1, 0, 0, 1, 1, 1, 1, 1]
    for i in range(10):
        dut.s_valid.value, dut.s_data.value, dut.m_ready.value = int(k < 6), 0xA0 + k if k < 6 else 0, ready[i]
        await Timer(1, "ps")
        take, give = int(dut.s_valid.value) & int(dut.s_ready.value), int(dut.m_valid.value) & ready[i]
        if give:
            got.append(int(dut.m_data.value))
        await FallingEdge(dut.clk)
        k += take
    rec.stop()
    assert got == [0xA0 + i for i in range(6)]
    for c_in, c_out in ((1, 1), (1, 0.4), (0.4, 1), (0.6, 0.6)):
        words = [random.getrandbits(8) for _ in range(500)]
        got.clear()
        n = 0
        task = cocotb.start_soon(source(dut.clk, dut.s_valid, dut.s_ready, dut.s_data, words, c_in))
        hold = None
        while len(got) < len(words):
            dut.m_ready.value = int(random.random() < c_out)
            await Timer(1, "ps")
            v, r, d = int(dut.m_valid.value), int(dut.m_ready.value), int(dut.m_data.value)
            assert hold is None or (v and d == hold)
            hold = d if v and not r else None
            if v and r:
                got.append(d)
            await FallingEdge(dut.clk)
            n += 1
        assert got == words
        if c_in == c_out == 1:
            assert n <= 503


@only("axi_regs")
async def axi_regs(dut):
    for s in (dut.rst, dut.awvalid, dut.wvalid, dut.arvalid, dut.bready, dut.rready, dut.event, dut.awaddr, dut.araddr, dut.wdata, dut.wstrb):
        s.value = 0
    await clock(dut.clk)
    dut.rst.value = 1
    await FallingEdge(dut.clk)
    dut.rst.value = 0

    async def answer(valid, ready, data=None):
        for _ in range(random.randrange(4)):
            await FallingEdge(dut.clk)
        ready.value = 1
        await Timer(1, "ps")
        while not int(valid.value):
            await FallingEdge(dut.clk)
            await Timer(1, "ps")
        v = int(data.value) if data is not None else 0
        await FallingEdge(dut.clk)
        ready.value = 0
        return v

    async def write(a, v, strb=15):
        dut.wstrb.value = strb
        aw = cocotb.start_soon(source(dut.clk, dut.awvalid, dut.awready, dut.awaddr, [a], random.choice([1, 0.3])))
        w = cocotb.start_soon(source(dut.clk, dut.wvalid, dut.wready, dut.wdata, [v], random.choice([1, 0.3])))
        b = cocotb.start_soon(answer(dut.bvalid, dut.bready))
        await aw
        await w
        await b

    async def read(a):
        ar = cocotb.start_soon(source(dut.clk, dut.arvalid, dut.arready, dut.araddr, [a], random.choice([1, 0.3])))
        v = await answer(dut.rvalid, dut.rready, dut.rdata)
        await ar
        return v

    rec = Recorder("19-axi", clk=dut.clk, awvalid=dut.awvalid, awready=dut.awready, awaddr=dut.awaddr, wvalid=dut.wvalid, wready=dut.wready, wdata=dut.wdata, bvalid=dut.bvalid, bready=dut.bready)
    dut.awaddr.value, dut.awvalid.value = 8, 1
    await FallingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.wdata.value, dut.wvalid.value, dut.wstrb.value = 0x1234, 1, 15
    await FallingEdge(dut.clk)
    dut.awvalid.value, dut.wvalid.value = 0, 0
    await FallingEdge(dut.clk)
    dut.bready.value = 1
    await FallingEdge(dut.clk)
    dut.bready.value = 0
    await FallingEdge(dut.clk)
    rec.stop()
    model = {0: 0xF19A0001, 4: 0, 8: 0x1234}
    for _ in range(300):
        a = random.choice([0, 4, 8])
        if random.random() < 0.5:
            v, s = random.getrandbits(32), random.randrange(16)
            await write(a, v, s)
            if a:
                mask = sum(255 << 8 * i for i in range(4) if s >> i & 1)
                model[a] = model[a] & ~mask | v & mask
        else:
            assert await read(a) == model[a]
    assert int(dut.control.value) == model[4] and int(dut.limit.value) == model[8]
    dut.event.value = 1
    for _ in range(25):
        await FallingEdge(dut.clk)
    dut.event.value = 0
    assert await read(12) == 25
    await write(12, 0)
    assert await read(12) == 0
