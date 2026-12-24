"""builds.py - the Vivado builds behind the numbers of the book. Part and tool: XC7A35T-1CSG324C, Vivado 2025.2."""
PART = "xc7a35tcsg324-1"


def v(top, period=0, src=None, xdc=None, **gen):
    return dict(top=top, src=[f"{s}.vhd" for s in src or []] + [f"{top}.vhd"], period=period, gen=gen, xdc=xdc)


BUILDS = {
    "01-majority": v("majority"),
    "01-twins": v("twins"),
    "01-parity6": v("parity6"),
    **{f"02-adder{w}": v("adder", 2.0, W=w) for w in (8, 16, 32, 48, 64, 128)},
    **{f"02-mux{2**n}": v("mux", N_SEL=n) for n in (2, 3, 4, 5)},
    "02-delay-srl": v("delay_line", 2.5, N=32, WITH_RESET="false"),
    "02-delay-ff": v("delay_line", 2.5, N=32, WITH_RESET="true"),
    **{f"02-cmp-{k}": v("compare", 4.0, W=32, KIND=k) for k in ("eq", "lt", "const")},
    "02-event-meter": v("event_meter", 5.0),
    "03-ram-small": v("ram_sdp", 3.0, AW=5, DW=8),
    "03-ram-1kx32": v("ram_sdp", 3.0, AW=10, DW=32),
    "03-ram-1kx36": v("ram_sdp", 3.0, AW=10, DW=36),
    "03-ram-1kx37": v("ram_sdp", 3.0, AW=10, DW=37),
    "03-mult-25x18": v("mult_acc", 3.0, AW=25, BW=18),
    "03-mult-26x18": v("mult_acc", 3.0, AW=26, BW=18),
    "06-alu": v("alu", W=16),
    "06-prio-enc": v("prio_enc", N_OUT=3),
    "06-hex7seg": v("hex7seg"),
    "06-rotate": v("rotate"),
    "06-valve-bad": v("valve"),
    "06-valve-good": v("valve", FIXED="true"),
    "07-tick": v("tick", 5.0),
    "07-pwm8": v("pwm", 5.0),
    "07-debounce": v("debounce", 5.0),
    "08-sat-add16": v("sat_add", 5.0, W=16),
    "08-scale": v("scale", 5.0),
    "09-press": v("press", 5.0),
    "09-led-chain": v("led_chain", 5.0),
    "10-divider": v("divider", 5.0),
    **{f"12-sum8-{m}": v("sum8", 3.0, W=16, REGS=f"4'b{m:04b}") for m in (0, 2, 5, 7)},
    "13-reset": v("reset_sync", 5.0),
    "13-clock-gen": v("clock_gen", xdc="clock_gen.xdc"),
    "14-word": v("word_cross", src=["sync_bit"], xdc="word_cross.xdc"),
    "15-fifo1k": v("fifo", 4.0, AW=10, DW=36),
    "15-async1k": v("fifo_async", xdc="fifo_async.xdc", AW=10, DW=36),
    "15-dds": v("dds", 4.0),
    "16-fir": v("fir_sym", 2.5, src=["fir_pkg"]),
    "16-serial": v("fir_serial", 4.0, src=["fir_pkg"]),
    "17-tx": v("uart_tx", 5.0),
    "17-rx": v("uart_rx", 5.0, src=["sync_bit"]),
    "18-spi": v("spi_byte", 5.0),
    "19-skid": v("skid", 4.0, W=32),
    "19-axi": v("axi_regs", 5.0),
    "21-core": v("la_core", 5.0),
    **{f"22-bug{k}{'-ok' if f else ''}": v(f"bug{k}", 5.0, src=["divider"], FIXED="true" if f else "false") for k in (11, 12) for f in (0, 1)},
}
for k, b in BUILDS.items():
    b["src"] = [f"bugs/{s}" if s.startswith("bug") else s for s in b["src"]]
