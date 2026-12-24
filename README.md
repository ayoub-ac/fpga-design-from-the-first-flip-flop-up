# FPGA Design from the First Flip-Flop Up — example code

Companion code for the book **FPGA Design from the First Flip-Flop Up** by Marcus Kellner: VHDL-2008 from a majority gate to a logic analyzer with eight inputs and 100 MS/s, with tests in Python, formal proofs and Vivado builds.

The listings of the book come from these files, and each has the name of its file.

## What you need

- [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) on Linux, macOS or Windows with WSL. It contains GHDL, cocotb, Yosys with the GHDL plugin and SymbiYosys.
- A C compiler and zlib, because GHDL links each test as a program: `sudo apt install gcc zlib1g-dev` on Debian, Ubuntu and WSL.
- For the builds: Vivado (the book uses 2025.2; the free edition is enough). The tests and proofs do not need it.

No board is necessary.

## Quick start

```sh
git clone https://github.com/ayoub-ac/fpga-design-from-the-first-flip-flop-up.git
cd fpga-design-from-the-first-flip-flop-up
source ~/oss-cad-suite/environment

python3 tools/sim.py               # all tests of all chapters, about two minutes
python3 tools/sim.py 15-fifo8      # one test: the name is in the book, under the waveform
python3 tools/formal.py            # the proofs of chapters 10, 15 and 19

export VIVADO=~/Xilinx/2025.2/Vivado
python3 tools/synth.py 16-fir      # one build: resources and timing
vivado -mode batch -source tools/bitstream.tcl -tclargs out   # the logic analyzer, complete
```

Some runs must fail, and the scripts know which: the wrong versions of the designs, the twelve bugs of Chapter 22 and the arbiter with a fixed priority. A failed proof leaves its counterexample in `results/waves/`.

Resources and times of the builds depend on the version of Vivado. With 2025.2 and the XC7A35T-1 you get the numbers of the book.

## Layout

| Folder | What |
|---|---|
| `rtl/` | The designs, one entity per file, and the constraints of the crossings and of the logic analyzer |
| `rtl/bugs/` | The twelve bugs of Chapter 22; the generic `FIXED` switches the correction on |
| `tests/` | The test benches. `catalog.py` says which files and generics belong to a test, `builds.py` does the same for Vivado |
| `formal/` | The rules in PSL and the SymbiYosys files |
| `tools/` | `sim.py`, `formal.py`, `synth.py`, the Tcl scripts, `fir_design.py` (the filter of Chapter 16) and `la.py` (the PC side of the logic analyzer) |

The scripts write their results to `results/`.

## The logic analyzer

`rtl/la_top.xdc` has the pins of the Arty A7-35. It has been simulated through all layers and built with Vivado, timing met. It has not been run on a board by the author.

```sh
pip install pyserial
python3 tools/la.py /dev/ttyUSB1 --trigger 0:fall --names cs,sck,mosi,miso --spi
```

## Errata and questions

Corrections to the book are listed in this repository's [issues](https://github.com/ayoub-ac/fpga-design-from-the-first-flip-flop-up/issues). If you find an error in the book or the code, please open an issue with the page or listing number.

## License

The code is released under the [MIT license](LICENSE).

AMD, Artix and Vivado are trademarks of Advanced Micro Devices, Inc. Arty is a product of Digilent. This project is independent and is not affiliated with, endorsed by, or sponsored by these companies.
