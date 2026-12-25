"""Depth and pitch around the three joint departures of 2 March 2015, asked for in review of #1428.

table_061.py S06 > departures-061.csv          writes the table
table_061.py --check departures-061.csv        the three gaps from the table alone, plain Python
"""
import csv
import sys
from pathlib import Path
from statistics import median

ADD = {"061b": 0.0, "061c": 3833.84}


def write(folder):
    import numpy as np
    from scipy.io import loadmat
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import corrected as c
    w = c.w
    tags = w.load(folder)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["departure", "tag", "tag_seconds", "seconds_from_gone", "depth_m", "pitch_deg"])
    rows = [r for r in w.shared(tags)[0] if r[4] and r[0] == "sw15_061"]
    for n, r in enumerate(rows, 1):
        for t, v in zip(r[1], r[3]):
            m = loadmat(Path(folder) / f"{t}prh10.mat", variable_names=["pitch"])["pitch"].ravel()
            p, fs = tags[t]["p"], tags[t]["fs"]
            g = w.sample(t, v[2], fs)
            for k in list(range(-1200, -200, 10)) + list(range(-200, 101)):      # 1 a second, then 10 a second
                i = g + int(round(k * fs / 10))
                out.writerow([n, t[5:], f"{i / fs:.1f}", f"{k / 10:.1f}", f"{p[i]:.2f}", f"{np.degrees(m[i]):.1f}"])


def check(path):
    part = {}
    for r in csv.DictReader(open(path)):
        part.setdefault((int(r["departure"]), r["tag"]), []).append([float(r[k]) for k in ("tag_seconds", "seconds_from_gone", "depth_m", "pitch_deg")])
    bend = {}
    for key, v in part.items():
        level = median(q[3] for q in v if -120 <= q[1] <= -20 and q[2] < 2)
        fine = [q for q in v if q[1] >= -20]
        zero = next(i for i, q in enumerate(fine) if q[1] == 0)
        i = zero - 1
        while sum(q[3] for q in fine[i - 5:i + 5]) / 10 <= level - 10:
            i -= 1
        bend[key] = fine[i][0] + ADD[key[1]]
    for n in (1, 2, 3):
        print(f"departure {n}: {abs(bend[n, '061b'] - bend[n, '061c']):.1f} s from the first bend to the second")


if __name__ == "__main__":
    check(sys.argv[2]) if sys.argv[1] == "--check" else write(sys.argv[1])
