"""formal.py - runs the proofs in formal/*.sby with SymbiYosys: python3 tools/formal.py [name ...]

Results: results/formal.json. A failed proof leaves its counterexample in results/waves/<file>-<task>.json.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BOOK = os.path.realpath(os.path.join(os.path.dirname(__file__), ".."))


def vcd(path):
    names, trace, t, scope = {}, {}, 0, []
    for line in open(path):
        w = line.split()
        if not w:
            continue
        if w[0] == "$scope":
            scope.append(w[2])
        elif w[0] == "$upscope":
            scope.pop()
        elif w[0] == "$var" and len(scope) == 1:
            names.setdefault(w[3], []).append(w[4])
        elif w[0][0] == "#":
            t = int(w[0][1:]) * 1000
        elif w[0][0] in "01xb" and names:
            v, code = (w[0][1:], w[1]) if w[0][0] == "b" else (w[0][0], w[0][1:])
            for n in names.get(code, []):
                trace.setdefault(n, []).append([t, v])
    return {"end": t, "signals": trace}


results = {}
bad = 0
os.makedirs(os.path.join(BOOK, "results", "waves"), exist_ok=True)
for f in sorted(glob.glob(os.path.join(BOOK, "formal", "*.sby"))):
    name = os.path.basename(f)[:-4]
    if sys.argv[1:] and not any(name.startswith(a) for a in sys.argv[1:]):
        continue
    d = tempfile.mkdtemp(prefix="sby-")
    text = open(f).read().replace("FPGA", BOOK)
    open(f"{d}/{name}.sby", "w").write(text)
    p = subprocess.run(["sby", "--yosys", "yosys -m ghdl", "-f", f"{name}.sby"], cwd=d, capture_output=True, text=True, timeout=300)
    for task in re.search(r"\[tasks\]\n(.*?)\n\n", text, re.S)[1].split("\n"):
        out = [x for x in p.stdout.split("\n") if f"[{name}_{task}]" in x]
        done = next((re.search(r"DONE \((\w+)", x)[1] for x in out if "DONE" in x), "ERROR")
        rule = [re.sub(r"^.*failed assertion ", "", x) for x in out if "failed assertion" in x or "Assert failed" in x][:1]
        k = next((int(m[1]) for x in out if (m := re.search(r"successful proof by k-induction.*?|Temporal induction successful.*?(\d+)?", x)) and m.lastindex), None)
        results[f"{name}.{task}"] = {"result": done, "rule": rule[0][:160] if rule else ""}
        print(f"{name}.{task}: {done} {rule[0][:140] if rule else ''}")
        if done == "ERROR":
            print("\n".join(x[:200] for x in out if "ERROR" in x or "error" in x))
        good = task.startswith("good")
        bad += (done == "PASS") != good
        tr = sorted(glob.glob(f"{d}/{name}_{task}/engine_*/trace*.vcd"))
        if tr:
            json.dump(vcd(tr[0]), open(os.path.join(BOOK, "results", "waves", f"{name}-{task}.json"), "w"), separators=(",", ":"))
    shutil.rmtree(d, ignore_errors=True)
path = os.path.join(BOOK, "results", "formal.json")
old = json.load(open(path)) if os.path.exists(path) else {}
json.dump({**old, **results}, open(path, "w"), indent=0, sort_keys=True)
sys.exit(bool(bad))
