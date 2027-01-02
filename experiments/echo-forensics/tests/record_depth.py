"""record_depth.py: the depth of the tag at each clip, read directly from its pressure record (S06 sw15_061bprh10.mat), not from the call table.
Writes `clock_s` and `record_m` into inputs/recorder-depth.csv and prints how far the clock would have to be wrong. Needs numpy and scipy.

    python experiments/echo-forensics/tests/record_depth.py sw15_061bprh10.mat recorder_depth.csv      # second file: output of recorder_depth.py"""
import csv
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import s06
from scipy.io import loadmat

out = {}
for name, m in (("raw", loadmat(sys.argv[1])), ("repaired", s06.loadmat(sys.argv[1]))):
    out[name] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
clock = {r["clip"]: float(r["t"]) for r in csv.DictReader(open(sys.argv[2]))}
p, fs = out["repaired"]
at = lambda t: float(np.interp(t * fs, np.arange(len(p)), p))
path = HERE / "inputs/recorder-depth.csv"
rows = list(csv.DictReader(open(path)))
off = []
for r in rows:
    t = clock[r["clip"]]
    r["clock_s"], r["record_m"] = round(t, 1), round(at(t), 1)
    raw = out["raw"][0]
    off.append(abs(np.interp(t * fs, np.arange(len(raw)), raw) - at(t)))
with open(path, "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(f"raw against repaired record: at most {max(off):.2f} m apart at these {len(rows)} moments")
joined = [r for r in rows if r["joined"] == "1"]
for s in (-10, -5, -2, 0, 2, 5, 10):
    v = [float(r["delay_as_recorder_depth_m"]) / at(r["clock_s"] + s) for r in joined if r["wearer_calls"] == "0"]
    print(f"clock {s:+d} s, calls of another whale: within 3% {sum(abs(a - 1) <= .03 for a in v)}, smaller {sum(a < .97 for a in v)}, larger {sum(a > 1.03 for a in v)}")
for r in joined:
    if float(r["s_between_meter_readings"]) > 60:
        e, t = float(r["delay_as_recorder_depth_m"]), float(r["clock_s"])
        need = next((d / 10 for d in range(0, 3000) if min(abs(at(t + d / 10) - e), abs(at(t - d / 10) - e)) <= .03 * e), None)
        print(r["clip"], "echo", e, "table", r["meter_m"], "record", r["record_m"], "ratio", round(e / r["record_m"], 3), "clock error needed for 3%:", need, "s")
