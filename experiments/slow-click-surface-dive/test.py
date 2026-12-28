"""Score once: six males off Andenes, 2005 and 2010. Slow clicks from Figure V.2 of Oliveira's thesis (S300Z), depths, buzzes and
regular clicking from S148M. The rule is in plan.md.

python3 -I test.py --data DIR_WITH_p106.svg_AND_Rd --out test.txt"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from blind import tables
import surface as S

R = S.R
DATE = {"sw05_196a": "2005-07-15", "sw05_199a": "2005-07-18", "sw05_199b": "2005-07-18", "sw05_199c": "2005-07-18",
        "sw10_147a": "2010-05-27", "sw10_149a": "2010-05-29"}


def run(T, use=("since", "dur", "clicking"), keep=None, draws=200000):
    X = {}
    for w, t in T.items():
        if keep is None or w in keep:
            M = S.moments(t)
            X[w] = M, S.expected(M, use), R.marked(t, M)
    return R.score(X, draws)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T, _ = tables(a.data)
    out = ["whale: dives, surfacings between two dives, surfacings kept, surface minutes with sound, marked minutes"]
    for w, t in T.items():
        M = S.moments(t)
        out.append(f"  {w}: {', '.join(map(str, S.surfacings(t)))}, {len(M)}, {int(R.marked(t, M).sum())}")
    out += ["", "score = expected minus seen minutes until the next dive, summed over cases; chance from 200,000 rolls of marks", R.HEAD]
    main = run(T)
    R.line("THE RULE", main, out)
    out.append("\nnot deciding:")
    R.line("alike in time at the surface only", run(T, ("since",)), out)
    R.line("also alike in max depth of the dive before", run(T, ("since", "dur", "clicking", "depth")), out)
    R.line("also alike in time since the last buzz", run(T, ("since", "dur", "clicking", "ago")), out)
    R.line("2005", run(T, keep=[w for w in T if w[2:4] == "05"]), out)
    R.line("2010", run(T, keep=[w for w in T if w[2:4] == "10"]), out)
    R.line("without sw05_196a", run(T, keep=[w for w in T if w != "sw05_196a"]), out)
    for d in sorted(set(DATE.values())):
        R.line(f"date {d}", run(T, keep=[w for w in T if DATE[w] == d]), out)
    C, _ = tables(a.data, fit=False)
    R.line("circles placed by the clock alone", run(C), out)
    out.append("\nwhale, cases, minutes seen, expected: " + ", ".join(f"{w} {n} {x:.0f} {e:.1f}" for w, (n, x, e) in main["each"].items()))
    out.append(f"expected minus seen without any one whale: at least {main['without']:.1f}")
    out.append(f"whale-level sign-flip chance: {main['flips']:.4f}")
    out.append("\n" + R.verdict(main))
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
