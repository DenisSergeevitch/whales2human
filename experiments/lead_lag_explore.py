"""T-79 checks added AFTER scoring. Exploratory only, never part of the decision.

1. Fine lag profile (0.5 s bins, -4 to +4 s) of the wearer's move onsets around codas,
   with per-date counts in [-2, 0) and [0, 2), optionally shifting move times.
2. Sign of the added coefficient in each forecast, fit on all dates of a stage.

    python -I experiments/lead_lag_explore.py "$D" --stage dev
    python -I experiments/lead_lag_explore.py "$D" --stage dev --shift 0.5
    python -I experiments/lead_lag_explore.py "$D" --stage dev --own
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this folder only, for lead_lag.py
import lead_lag as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--stage", choices=["dev", "later"], required=True)
    ap.add_argument("--shift", type=float, default=0.0, help="add this many seconds to every move onset")
    ap.add_argument("--own", action="store_true", help="anchor on the wearer's own codas")
    a = ap.parse_args()
    codas = L.read_codas(a.inputs, a.stage)
    fine = np.arange(-4.0, 4.0 + 1e-9, 0.5)
    two = np.array([-2.0, 0.0, 2.0])
    prof = [np.zeros(len(fine) - 1), np.zeros(len(fine) - 1)]
    per = defaultdict(lambda: np.zeros(4))
    grids = defaultdict(list)
    for name, (stage, date, fname, digest, src) in L.TAGS.items():
        if stage != a.stage or name not in codas:
            continue
        path = a.inputs / "S06" / fname
        L.check(path, digest)
        tag = L.Tag(path)
        d = codas[name]
        moves = tag.onsets + a.shift
        anchors = [c[0] for c in d["wearer" if a.own else "other"]]
        o, e = L.lag_profile(tag, anchors, moves, d["bouts"], fine)
        prof[0] += o
        prof[1] += e
        o, e = L.lag_profile(tag, anchors, moves, d["bouts"], two)
        per[date] += np.array([o[0], e[0], o[1], e[1]])
        grids[date] += L.grid_rows(tag, d, tag.onsets)
    who = "wearer's own" if a.own else "other whales'"
    print(f"Stage {a.stage}, {who} codas, move times shifted by {a.shift:+.1f} s")
    print("lag bin (s)      observed  expected  excess")
    for k in range(len(fine) - 1):
        print(f"[{fine[k]:+4.1f}, {fine[k + 1]:+4.1f})  {prof[0][k]:8.0f}  {prof[1][k]:8.2f}  {prof[0][k] - prof[1][k]:+6.2f}")
    print("date        [-2,0) obs/exp   [0,2) obs/exp   excess before minus excess after")
    for date in sorted(per):
        v = per[date]
        print(f"{date}  {v[0]:4.0f}/{v[1]:7.2f}   {v[2]:4.0f}/{v[3]:7.2f}   {(v[0] - v[1]) - (v[2] - v[3]):+7.2f}")
    rows = [r for rs in grids.values() for r in rs]
    for label, (base, test, out) in (("forward", L.FORWARD), ("reverse", L.REVERSE)):
        X = np.array([[r[k] for k in base] + [r[test]] for r in rows], float)
        y = np.array([r[out] for r in rows], float)
        mu, sd, beta = L.fit_poisson(X, y)
        print(f"{label}: added coefficient {beta[-1]:+.3f} per SD, rate ratio per count "
              f"{np.exp(beta[-1] / sd[-1]):.3f}, {len(rows)} grid seconds")


if __name__ == "__main__":
    main()
