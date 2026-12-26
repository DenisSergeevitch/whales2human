"""How often did planned tests pass their own limit on chance, and how often would luck alone let them?

python3 luck.py a.csv b.csv final.csv --agree    how far two readers agree, no result by question
python3 luck.py final.csv --count                tests by question and recordings, no p
python3 luck.py final.csv --power                what a common weak shift would look like with these tests, made-up p
python3 luck.py final.csv --score                the planned score
Python 3 with NumPy and SciPy. Rules: plan.md and coding.md
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

KEYS = "row question planned p limit sides direction recordings passed".split()


def read(path):
    out = []
    for x in csv.reader(open(path)):
        if x and x[0].strip().isdigit():
            out.append(dict(zip(KEYS, (v.strip() for v in x))))
    return out


def number(v):
    return float(v.lstrip("<>=≤≥ ")) if v not in ("none", "") else np.nan


def tests(path, question=None):
    """planned tests with a chance value. luck: how often chance alone passes in the predicted direction"""
    out = []
    for r in read(path):
        p, a = number(r["p"]), number(r["limit"])
        if r["planned"] != "yes" or np.isnan(p) or question and r["question"] != question:
            continue
        a = .05 if np.isnan(a) else a
        two = r["sides"] == "two"
        # one number for every test: the chance of as much or more in the predicted direction
        q = p if not two else p / 2 if r["direction"] == "predicted" else 1 - p / 2 if r["direction"] == "opposite" else np.nan
        out.append(dict(r, q=q, a=a / 2 if two else a, hit=p <= a and r["direction"] != "opposite"))
    return out


def jack(v, w, g, level=.975):
    """mean of v over w and its range by leaving out one kind of recording, Student's t"""
    v, w, g = np.array(v, float), np.array(w, float), np.array(g)
    k = sorted(set(g))
    full = v.sum() / w.sum()
    if len(k) < 3:
        return full, np.nan, np.nan
    e = np.array([v[g != x].sum() / w[g != x].sum() for x in k])
    half = stats.t.ppf(1 - (1 - level) / 2, len(k) - 1) * np.sqrt((len(k) - 1) / len(k) * ((e - e.mean()) ** 2).sum())
    return full, full - half, full + half


def line(name, t):
    if not t:
        print(f"{name:10s} none")
        return None
    hit, luck = np.array([x["hit"] for x in t]), np.array([x["a"] for x in t])
    m, lo, hi = jack(hit - luck, np.ones(len(t)), [x["recordings"] for x in t])
    q = np.array([x["q"] for x in t])
    seen = ~np.isnan(q)
    q = q[seen]
    lean = jack(stats.norm.isf(q.clip(.0005, .9995)), np.ones(len(q)), [x["recordings"] for x, y in zip(t, seen) if y])
    print(f"{name:10s} {len(t):4d} tests, {hit.sum():3d} passed their limit, luck gives {luck.sum():5.1f}; {100 * m:+5.1f} in 100 ({100 * lo:+.1f} to {100 * hi:+.1f}) | "
          f"lean {lean[0]:+.2f} sd ({lean[1]:+.2f} to {lean[2]:+.2f}) | p below .5 in {(q < .5).sum()} of {len(q)} | p in steps of .1: {' '.join(str(c) for c in np.histogram(q, np.arange(0, 1.01, .1))[0])}")
    return lo, lean[1]


def main():
    if "--agree" in sys.argv:
        a, b = [{r["row"]: r for r in reversed(read(f))} for f in sys.argv[1:3]]
        both = sorted(set(a) & set(b), key=int)
        print(len(a), "and", len(b), "rows read,", len(both), "by both")
        for k in KEYS[1:]:
            same = sum((number(a[r][k]) == number(b[r][k]) or a[r][k] == b[r][k]) if k in ("p", "limit") else a[r][k] == b[r][k] for r in both)
            print(f"  {k:10s} the same in {same} of {len(both)}, {same / len(both):.0%}")
        return
    path = sys.argv[1]
    if "--count" in sys.argv:
        t = tests(path)
        print(len(read(path)), "tests in the list,", len(t), "planned with a chance value")
        for q, n in Counter(x["question"] for x in t).most_common():
            print(f"  {q:10s} {n:4d}  ", dict(Counter(x["recordings"] for x in t if x["question"] == q)))
    if "--power" in sys.argv:
        t = tests(path, "listener")
        a, g = np.array([x["a"] for x in t]), [x["recordings"] for x in t]
        rng = np.random.default_rng(3)
        for shift in (0, .25, .5, .75, 1):
            for same in (0, .3):        # how much all tests on one kind of recording share their luck
                pas, seen, leans = [], 0, 0
                for _ in range(400):
                    c = {x: rng.normal() for x in sorted(set(g))}
                    z = shift + np.sqrt(same) * np.array([c[x] for x in g]) + np.sqrt(1 - same) * rng.normal(size=len(t))
                    hit = stats.norm.sf(z) <= a
                    pas.append(hit.sum())
                    seen += jack(hit - a, np.ones(len(t)), g)[1] > 0
                    leans += jack(z.clip(-3.29, 3.29), np.ones(len(t)), g)[1] > 0
                print(f"  common shift {shift:.2f} sd, shared luck {same:.1f}: {np.mean(pas):5.1f} of {len(t)} pass (luck {a.sum():.1f}), more passes than luck in {seen / 4:.0f}%, a lean in {leans / 4:.0f}%")
    if "--score" in sys.argv:
        lo = line("listener", tests(path, "listener"))
        print("VERDICT 1, passes:", "more than luck" if lo and lo[0] > 0 else "not shown to be more than luck")
        print("VERDICT 2, lean:", "towards the prediction" if lo and lo[1] > 0 else "not shown")
        print("no vote:")
        for q in ("reply", "alike", "own", "pattern", "method", "animals"):
            line(q, tests(path, q))


if __name__ == "__main__":
    main()
