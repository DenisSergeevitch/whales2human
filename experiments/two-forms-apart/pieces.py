"""After the scores, no plan. Is it pace, or are some short kinds of call pieces of longer ones?

Two types are "pieces" if every gap of the shorter fits a stretch of the longer within .25 in log, or within LIMIT.
Usage: python3 -I experiments/two-forms-apart/pieces.py S28V.xlsx DominicaCodas.csv codas.csv [LIMIT]
Needs NumPy, pandas and openpyxl. The programs it calls refuse files with another SHA-256."""
import csv
import importlib.util
import pathlib
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd


def get(name):
    spec = importlib.util.spec_from_file_location(name[:-3], pathlib.Path(__file__).with_name(name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C, A = get("caribbean.py"), get("apart.py")
LIMIT, DEALS = float(sys.argv[4]) if len(sys.argv) > 4 else .25, 4000


def middle(calls):
    """Median gaps of a type, from its calls with the usual number of clicks."""
    size = Counter(len(g) for g in calls).most_common(1)[0][0]
    return np.median([g for g in calls if len(g) == size], axis=0)


def misfit(x, y):
    x, y = sorted((x, y), key=len)
    return min(np.abs(np.log(x / y[s:s + len(x)])).max() for s in range(len(y) - len(x) + 1))


def report(name, pairs, k, pace, med, rng):
    """pairs of type names, K of each, pace and median gaps by type."""
    names = sorted(pace)
    at = {t: i for i, t in enumerate(names)}
    p = np.array([pace[t] for t in names])
    x, y = np.array([[at[a], at[b]] for a, b in pairs]).T
    m = np.array([misfit(med[a], med[b]) for a, b in pairs])
    d, piece = np.abs(p[x] - p[y]), m < LIMIT

    def link(s, o):
        return C.corr(np.abs(p[o][x[s]] - p[o][y[s]]), k[s])
    for word, s in (("all pairs", m > -1), ("without pieces", ~piece)):
        if s.sum() < 8:
            print(f"{name}, {word}: {s.sum()} pairs, too few")
            continue
        real = link(s, np.arange(len(p)))
        null = np.array([link(s, rng.permutation(len(p))) for _ in range(DEALS)])
        print(f"{name}, {word}: {s.sum()} pairs, middle K {np.median(k[s]):+.2f}, link with pace {real:+.2f}, p {(1 + (null >= real - 1e-12).sum()) / (DEALS + 1):.3f}")
    alike = d < .3
    for word, s in (("pieces", alike & piece), ("others", alike & ~piece)):
        print(f"  alike in pace (under 1.35 times), {word}: {s.sum()} pairs" + (f", mean K {k[s].mean():+.2f}" if s.any() else ""))
    print(f"  link of K with pace {C.corr(d, k):+.2f}, with misfit {C.corr(m, k):+.2f}, of pace with misfit {C.corr(d, m):+.2f}")
    print(f"  link of K with pace, misfit held fixed {C.corr(d, k, m):+.2f}; with misfit, pace held fixed {C.corr(m, k, d):+.2f}")


def caribbean(rng):
    m = C.table(*sys.argv[1:3])
    kinds, code, rec, by_day = C.index(m)
    got = C.all_k(code, rec, by_day, kinds)
    pace = {t: float(np.median(m.pace.values[code == i])) for i, t in enumerate(kinds)}
    d, gaps = pd.read_csv(sys.argv[2], encoding="utf-8-sig"), defaultdict(list)
    for r in d.to_dict("records"):
        if r["CodaType"] in pace:
            g = [float(r[f"ICI{i}"] or 0) for i in range(1, min(int(r["nClicks"]), 10))]
            if g and min(g) > 0:
                gaps[r["CodaType"]].append(g)
    report("Caribbean", [(kinds[a], kinds[b]) for a, b in got], np.array([v[0] for v in got.values()]), pace, {t: middle(v) for t, v in gaps.items()}, rng)


def mediterranean(rng):
    A.calls(sys.argv[3])
    rows = list(csv.DictReader(open(sys.argv[3], encoding="utf-8-sig")))
    for place, name in (("HEL", "East Mediterranean"), ("BAL", "West Mediterranean")):
        gaps, day = defaultdict(list), defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
        for r in rows:
            g = [1000 * float(r["ICI%d" % i]) for i in range(1, min(int(r["nclicks"]), 10))]
            if r["loc"] == place and min(g) > 0:
                gaps[r["codatype"]].append(g)
                day[r["grpvar"]][r["file"]][r["codatype"]] += 1
        kinds = sorted(t for t, v in gaps.items() if len(v) >= 30)
        pairs, k = [], []
        for a, b in combinations(kinds, 2):
            use = []
            for files in day.values():
                n = [["C"] * f[a] + ["S"] * f[b] for f in files.values() if f[a] + f[b]]
                big = [f for f in n if len(f) >= 3]
                if min(sum(f.count(c) for f in n) for c in "CS") >= 3 and len(big) >= 2 and len({c for f in big for c in f}) == 2:
                    use.append(big)
            if len(use) >= 5:
                pairs.append((a, b))
                k.append(A.apart(use))
        report(name, pairs, np.array(k), {t: float(np.median([np.log(np.mean(g)) for g in gaps[t]])) for t in kinds}, {t: middle(gaps[t]) for t in kinds}, rng)


if __name__ == "__main__":
    caribbean(np.random.default_rng(20261228))
    mediterranean(np.random.default_rng(20261228))
