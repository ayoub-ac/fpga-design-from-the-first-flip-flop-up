"""fir_design.py - low-pass filter with a Kaiser window: python3 tools/fir_design.py  ->  rtl/fir_pkg.vhd"""
import cmath
import json
import math
import os

BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# [design
FS, PASS, STOP = 100.0, 10.0, 16.0     # MHz
TAPS, BITS, ATT = 64, 18, 62.0         # dB


def bessel(x):
    term, total, k = 1.0, 1.0, 1
    while term > 1e-12 * total:
        term *= (x / 2 / k) ** 2
        total, k = total + term, k + 1
    return total


def design(taps=TAPS):
    fc = (PASS + STOP) / 2 / FS            # the middle, as part of FS
    beta = 0.1102 * (ATT - 8.7)
    h = []
    for n in range(taps):
        t = n - (taps - 1) / 2
        w = 2 * math.pi * fc * t
        sinc = 2 * fc * math.sin(w) / w
        window = bessel(beta * math.sqrt(1 - (2 * t / (taps - 1)) ** 2))
        h.append(sinc * window)
    return [v / sum(h) for v in h]         # gain 1 at 0 Hz


def quantize(h, bits):
    return [round(v * 2 ** (bits - 1)) for v in h]
# ]design


def gain_db(h, f):
    s = abs(sum(v * cmath.exp(-2j * math.pi * f / FS * n) for n, v in enumerate(h)))
    return 20 * math.log10(max(s, 1e-9))


if __name__ == "__main__":
    h = design()
    c = quantize(h, BITS)
    assert c == c[::-1]
    rows = [c[i:min(i + 6, TAPS // 2)] for i in range(0, TAPS // 2, 6)]
    body = ",\n    ".join(", ".join(f"{v:6d}" for v in r) for r in rows)
    text = f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Written by tools/fir_design.py: {TAPS} taps, pass {PASS:g} MHz, stop {STOP:g} MHz
package fir_pkg is
  constant HALF_TAPS : positive := {TAPS // 2};
  type coeff_t is array (0 to HALF_TAPS - 1) of integer;
  constant COEFF : coeff_t := (   -- Q1.{BITS - 1}, the other half is symmetric
    {body});
  constant HALF : positive := 2 ** 16;      -- one half of the last bit
  function limit(p : signed(47 downto 0)) return signed;
end package;

package body fir_pkg is
  -- [limit
  -- cuts 17 bits and limits; the half has been added before
  function limit(p : signed(47 downto 0)) return signed is
    constant ZEROS : signed(47 downto 32) := (others => '0');
  begin
    if p(47 downto 32) = ZEROS or p(47 downto 32) = not ZEROS then
      return p(32 downto 17);               -- all copies of the sign
    elsif p(47) = '0' then
      return to_signed(32767, 16);
    end if;
    return to_signed(-32768, 16);
  end function;
  -- ]limit
end package body;
"""
    open(os.path.join(BOOK, "rtl", "fir_pkg.vhd"), "w", newline="\n").write(text)
    curves = {"float": h, **{str(b): [v / 2 ** (b - 1) for v in quantize(h, b)] for b in (8, 12, 18)}}
    out = {k: [[f / 4, round(gain_db(v, f / 4), 2)] for f in range(0, 201)] for k, v in curves.items()}
    facts = {"16.pass": min(g for f, g in out["18"] if f <= PASS), "16.sum": sum(abs(v) for v in c) / 2**17, "16.dc": sum(c)}
    for k in curves:
        facts[f"16.stop.{k}"] = max(g for f, g in out[k] if f >= STOP)
    json.dump(out, open(os.path.join(BOOK, "results", "fir.json"), "w"))
    for k, v in facts.items():
        json.dump(round(v, 3), open(os.path.join(BOOK, "results", "facts", f"{k}.json"), "w"))
    print(facts, c[:6], max(c))
