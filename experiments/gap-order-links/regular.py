"""Post-score endpoint diagnostic from diagnostic.md, with direct checks."""
import runpy
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median

study = runpy.run_path(str(Path(__file__).with_name("score.py")))
from check import sweep  # #3029, same directory as study's parent

require = study["parent"].require


def regular(times, split):
    threshold = 1.5 * median(study["gaps"](times)) if len(times) > 1 else 0
    starts = [0] + [i for i, (a, b) in enumerate(pairwise(times), 1)
                    if split and b - a > threshold] + [len(times)]
    result = []
    anchors = 0
    for first, end in pairwise(starts):
        n = end - first - 1
        anchors += min(2, n+1)
        length = times[end-1] - times[first]
        for j in range(n+1):
            offset = (2*j*length + n) // (2*n) if n else 0
            result.append(times[first] + offset)
    return result, anchors


def verify_regular(t, split, expected):
    jumps = sorted(b-a for a, b in pairwise(t))
    m = len(jumps)
    limit = 3 * (jumps[m//2] + jumps[(m-1)//2]) if m else 0
    last = 0
    for i in range(len(t)):
        if split and i+1 < len(t) and 4*(t[i+1] - t[i]) <= limit:
            continue
        if not split and i+1 < len(t):
            continue
        for k in range(last, i+1):
            mean = Fraction((i-k)*t[last] + (k-last)*t[i], i-last) if i > last else t[i]
            require(0 <= mean + Fraction(1, 2) - expected[k] < 1, "Rounding mismatch")
        last = i+1


def diagnostic(rows, trains, split):
    totals, days, hard = Counter(), {}, Counter()
    for r in rows:
        x = trains[r["query"]].local
        q, anchors = regular(x, split)
        verify_regular(x, split, q)
        refs = [trains[i].local for i in r["refs"]]
        a, b, vote = study["predict"](q, refs)
        scores = [sweep(q, ref, 400) for ref in refs]
        require([a, b] == [s[0] for s in scores], "Matching discrepancy")
        left, right = (Fraction(n, size) for n, size, _ in scores)
        require(vote == (None if left == right else int(right > left)), "Ranking discrepancy")
        moved = study["displaced"](x, q)
        grade = "tie" if vote is None else "hit" if r["refs"][vote] == r["linked"] else "wrong"
        totals.update([grade])
        totals.update(anchors=anchors, marks=len(q), unchanged=int(x == q), displaced=moved)
        days.setdefault(r["evening"], Counter()).update([grade])
        if moved * 2 >= len(q):
            hard.update([grade])
        if grade != "hit":
            print("Query", r["query"], grade, "linked", r["linked"], "candidates", r["refs"], [a, b])
    print("Totals", dict(totals), "at least half displaced", dict(hard))
    print("Evenings", {k: dict(days[k]) for k in sorted(days)})


if __name__ == "__main__":
    for panel, data in study["parent"].load().items():
        cases, _ = study["baseline"](panel, data)
        for within in (True, False):
            print(panel, "inside runs" if within else "whole train")
            diagnostic(cases, data, within)
