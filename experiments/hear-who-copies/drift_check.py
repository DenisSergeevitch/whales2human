"""Separate check of the drift-tolerant screen in second_review.py. Post hoc (2026-12-26), not a gate.

Usage: python3 -I experiments/hear-who-copies/drift_check.py CLALL_TXT

Shares no code with second_review.py or score.py. In place of a chain of clicks it scans
straight lines of lag against time: slopes from -3 to +3 ms per second in 0.1 ms steps, 3 ms
wide, lag up to 0.8 s. A block passes with at least 8 clicks and 30 % of the smaller list on
one line. Clocks are read from clocks.tsv. 078 is cut at the 078c break of T-429.
"""
import csv
import hashlib
import os
import sys
from collections import defaultdict

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
BREAK = 16346.25  # s on 078c
SLOPES = np.arange(-30, 31) * 1e-4


def on_line(a, b, s):
    L = a[:, None] - b[None, :]
    i, j = np.nonzero(np.abs(L) <= .8)
    L, t, most = L[i, j], a[i] - s - 15, 0
    for k in SLOPES if len(i) else ():
        x = L - k * t
        o = np.argsort(x)
        r = np.searchsorted(x[o], x[o] + .003, "right")
        q = np.argmax(r - np.arange(len(x)))
        most = max(most, len(np.unique(i[o][q:r[q]])))
    return most


def main():
    with open(sys.argv[1], "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA, "a different clall.txt"
    pairs = []
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clocks.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            A, B = (f"sw{r['date'][2:4]}_{t[2:]}" for t in r["pair"].split("/"))
            pairs.append((A, B, float(r["a_s"]), float(r["b_ppm"]) * 1e-6, BREAK if B.endswith("078c") else 1e9))
    d, want = defaultdict(list), {t for p in pairs for t in p[:2]}
    with open(sys.argv[1]) as f:
        for line in f:
            p = line.split()
            if p[-2].strip('"') in want:
                d[p[-2].strip('"')].append((float(p[-3]), float(p[-1])))
    print("blocks passing / covered, by depth gap 0-10, 10-50, 50-150, >=150 m")
    for A, B, a0, b0, brk in pairs:
        x, y = np.array(sorted(d[A])), np.array(sorted(d[B]))
        y[:, 0] += a0 + b0 * y[:, 0]
        for shift in (0, 97.3, 211.3):
            tb, hit, cov, planted, far, names = y[:, 0] + shift, [0] * 4, [0] * 4, 0, 0, []
            for k in range(int(max(x[0, 0], tb[0]) // 30), int(min(x[-1, 0], tb[-1]) // 30) + 1):
                s = 30 * k
                if s + 30 > brk + a0:
                    break
                ia, ib = (x[:, 0] >= s) & (x[:, 0] < s + 30), (tb >= s) & (tb < s + 30)
                nA, nB = ia.sum(), ib.sum()
                if min(nA, nB) < 10:
                    continue
                dz = abs(np.median(x[ia, 1]) - np.median(y[ib, 1]))
                g = int(np.searchsorted([10, 50, 150], dz, "right"))
                b, a = tb[(tb >= s - .8) & (tb < s + 30.8)], x[ia, 0]
                cov[g] += 1
                n = on_line(a, b, s)
                if n >= max(8, .3 * min(nA, nB)):
                    hit[g] += 1
                    names.append(f"{s} s ({n} of {min(nA, nB)}, {dz:.1f} m)")
                if shift == 0 and g >= 2:
                    late = np.abs(np.interp(a, tb, y[:, 1]) - x[ia, 1]) / 1500
                    far += 1
                    planted += on_line(a, np.sort(np.r_[b, a + late]), s) >= max(8, .3 * nA)
            what = "real lists" if shift == 0 else f"second tag moved {shift:+} s"
            print(f"{A}/{B[-1]} {what}: " + ", ".join(f"{h}/{c}" for h, c in zip(hit, cov))
                  + (f"; planted copies of A's train at 50 m or more, 0 m apart sideways: {planted}/{far}" if shift == 0 else ""))
            if names:
                print("  passing blocks (clicks on one line of the smaller list, depth gap): " + "; ".join(names))


if __name__ == "__main__":
    main()
