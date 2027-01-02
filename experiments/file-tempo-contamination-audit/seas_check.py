"""Second program for seas.json. It imports no program of this repository and reads the table by itself.

  python3 -I seas_check.py data_MedSpermWhales_AnalysedCodas.csv seas.json

Whole nanoseconds, coda types before files, other random numbers. Limits in seas-plan.md.
"""
import csv
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
# codanum of the second rows, copied from the page of T-3340
SECOND = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039), 2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


def read(path, leave=frozenset()):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if not 3 <= n <= 10 or int(r["codanum"]) in leave:
                continue
            assert r["loc"] in ("BAL", "HEL") and r["grpvar"] and r["file"] and r["codatype"]
            try:
                gaps = tuple(int(Fraction(r[f"ICI{k}"]) * 10**9) for k in range(1, n))
            except ValueError:
                continue
            if min(gaps) <= 0:
                continue
            day = int(r["year"]), int(r["month"]), int(r["day"])
            good = r["codacontam"].strip().lower() == "clean" and Fraction(r["codamax"]) >= Fraction(4, 5)
            rows.append((r["loc"], day, gaps, r["grpvar"], r["file"], (r["codatype"], n), good))
    times = Counter(r[:3] for r in rows)
    return [r for r in rows if times[r[:3]] == 1]


def table(rows):
    """{(sea, day, group): {type: {file: twice the median length}}}"""
    spans = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for sea, day, gaps, group, name, kind, _ in rows:
        spans[sea, day, group][kind][name].append(sum(gaps))
    return {v: {k: {f: sorted(x)[len(x) // 2] + sorted(x)[(len(x) - 1) // 2] for f, x in files.items()} for k, files in kinds.items()}
            for v, kinds in spans.items()}


def units(tab):
    """{sea: [[date mean, twice the score, comparisons]]}"""
    pairs = defaultdict(list)
    for (sea, day, group), kinds in tab.items():
        for a, b in combinations(kinds.values(), 2):
            for f, g in combinations(sorted(a.keys() & b.keys()), 2):
                x = (a[f] - a[g]) * (b[f] - b[g])
                pairs[sea, day, group, f, g].append(1 + (x > 0) - (x < 0))
    days = defaultdict(list)
    for (sea, day, *_), marks in pairs.items():
        days[sea, day].append(marks)
    out = {"BAL": [], "HEL": []}
    for (sea, day), lists in sorted(days.items()):
        out[sea].append((sum(sum(m) / len(m) for m in lists) / len(lists) / 2, sum(map(sum, lists)), sum(map(len, lists))))
    return out


def two(some):
    return sum(u[0] for u in some) / len(some), sum(u[1] for u in some) / 2 / sum(u[2] for u in some)


def less(a, b):
    return [x - y for x, y in zip(two(a), two(b))]


def run(rows, rng):
    tab = table(rows)
    u = units(tab)
    bal, hel = u["BAL"], u["HEL"]
    seen, n = less(bal, hel), len(bal)
    again = [(two([bal[int(rng.random() * n)] for _ in bal]), two([hel[int(rng.random() * len(hel))] for _ in hel])) for _ in range(10_000)]
    dealt = []
    for _ in range(10_000):
        mixed = rng.sample(bal + hel, n + len(hel))
        dealt.append(less(mixed[:n], mixed[n:]))
    files = []
    for _ in range(2_000):
        moved = {v: {k: dict(zip(f, rng.sample(list(f.values()), len(f)))) for k, f in kinds.items()} for v, kinds in tab.items()}
        w = units(moved)
        files.append(less(w["BAL"], w["HEL"]))
    out = [less(bal[:i] + bal[i + 1:], hel) for i in range(n)] + [less(bal, hel[:i] + hel[i + 1:]) for i in range(len(hel))]
    middle = lambda x: [sorted(x)[250], sorted(x)[9750]]
    p = lambda draws, i: (1 + sum(abs(d[i]) >= abs(seen[i]) - 1e-12 for d in draws)) / (len(draws) + 1)
    exact, loose = {}, {}
    for sea, x in u.items():
        exact["dates", sea], exact["comparisons", sea] = len(x), sum(a[2] for a in x)
        exact["score_above_half", sea], exact["largest_date", sea] = sum(a[1] - a[2] for a in x) / 2, max(a[2] for a in x)
    for i, m in enumerate(("equal_dates", "pooled")):
        exact[m, "BAL"], exact[m, "HEL"], exact[m, "difference"] = two(bal)[i], two(hel)[i], seen[i]
        exact[m, "one_date_left_out"] = [min(d[i] for d in out), max(d[i] for d in out)]
        loose[m, "BAL_range"], loose[m, "HEL_range"] = middle([a[i] for a, _ in again]), middle([b[i] for _, b in again])
        loose[m, "difference_range"] = middle([a[i] - b[i] for a, b in again])
        loose[m, "p_seas_shuffled"], loose[m, "p_files_shuffled"] = p(dealt, i), p(files, i)
    return exact, loose


def main():
    path, saved = sys.argv[1:]
    with open(path, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == SHA, "wrong table"
    with open(saved, encoding="utf-8") as f:
        saved = json.load(f)
    assert saved["input_sha256"] == SHA
    rows, once = read(path), read(path, SECOND)
    good = [r for r in rows if r[-1]]
    shared = {r[1] for r in good if r[0] == "BAL"} & {r[1] for r in good if r[0] == "HEL"}
    runs = {"main": good, "without_date_in_both_seas": [r for r in good if r[1] not in shared],
            "second_copies_out": [r for r in once if r[-1]], "no_filter": rows}
    assert runs.keys() == saved["runs"].keys()
    assert saved["runs"]["main"]["dates"]["in_both"] == len(shared)
    rng, same = random.Random(31), 0
    for name, some in runs.items():
        exact, loose = run(some, rng)
        for limits, found in ((None, exact), (True, loose)):
            for (a, b), mine in found.items():
                theirs = saved["runs"][name][a][b]
                limit = 1e-9 if limits is None else 0.015 if "range" in b else 0.03 if "files" in b else 0.02
                for x, y in zip(*((v if isinstance(v, list) else [v]) for v in (mine, theirs)), strict=True):
                    assert abs(x - y) <= limit, (name, a, b, mine, theirs)
                    same += 1
        for m in ("equal_dates", "pooled"):
            low, high = loose[m, "difference_range"]
            assert saved["runs"][name][m]["shown"] == (loose[m, "p_seas_shuffled"] < 0.05 and (low > 0 or high < 0)), (name, m)
            print(f"{name:26} {m:11} difference {100 * exact[m, 'difference']:+.2f} ({100 * low:+.1f} to {100 * high:+.1f}), "
                  f"p seas {loose[m, 'p_seas_shuffled']:.4f}, p files {loose[m, 'p_files_shuffled']:.4f}")
    print(f"PASS: {same} numbers of seas.json came out again, {len(runs)} runs")


if __name__ == "__main__":
    main()
