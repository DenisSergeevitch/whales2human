"""Post hoc (written after the frozen NOT SUPPORTED result): how large a rise could this design see?

Adds a planted rise of delta metres to Y on the real S=1 anchors (Y - delta),
keeps everything else, and reruns the frozen score, sign, 199-draw rotation and
pre-trend rule (the pre-trend placebo is unchanged by the plant). Imports the
scorer unchanged.

    python3 -I experiments/small_caller_rise_power.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import small_caller_rise as sc  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    codas = sc.load(a.retag)
    pts = []
    for tag in sorted(sc.DATE):
        c = codas.get(tag, [])
        if sum(x["f"] == 1 for x in c) < 10 or sum(x["f"] == 0 for x in c) < 1:
            continue
        rec = sc.load_prh(a.tags, tag)
        if rec is not None:
            pts += sc.build(tag, c, rec)[0]
    y0 = [p["y"] for p in pts]
    Gp = -0.2574  # frozen pre-trend value; unchanged by planting on Y
    for delta in (0.0, 1.0, 2.0, 3.0, 5.0):
        for p, y in zip(pts, y0):
            p["y"] = y - delta * p["S"]
        res = sc.score(pts)
        G, npos, nd, MB = sc.summ(res)
        beta = sc.coef_all(pts)
        dates = list(sc.scored(res))
        rng = np.random.default_rng(sc.SEED + 1)
        null = []
        for _ in range(199):
            for p, v in zip(pts, sc.rotate(pts, rng)):
                p["Sr"] = int(v)
            r = sc.score(pts, "Sr", dates=dates)
            null.append(float(np.mean([r[x]["mb"] - r[x]["mc"] for x in dates])))
        pv = (1 + sum(x >= G for x in null)) / 200
        ok = (G > 0 and G >= 0.01 * MB and npos >= math.ceil(2 * nd / 3) and beta < 0 and pv <= 0.05 and Gp < G / 2)
        print(f"planted rise {delta:.0f} m: G {G:+.4f} ({100 * G / MB:+.2f}%) positive {npos}/{nd} "
              f"beta {beta:+.2f} rotation p {pv:.3f} -> {'would pass' if ok else 'would not pass'}")


if __name__ == "__main__":
    main()
