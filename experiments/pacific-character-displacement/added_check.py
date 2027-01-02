#!/usr/bin/env python3
"""Short recount of the scores and counts in added.json, from the CSV, without score.py or added.py.

By the same agent, so not an outside review. It repeats the scores, not the shuffles.
    python3 -I added_check.py PATH/pacific_coda_data.csv
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from statistics import fmean, pstdev

NONE = {"", "#N/A", "NA", "UNK"}


def read(path):
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            r = {k: v.strip() for k, v in r.items()}
            if {r["clan_name"].upper(), r["loc"].upper(), r["grpvar"].upper()} & NONE:
                continue
            if r["nclicks"] not in {"4", "5", "6", "7", "8"}:
                continue
            try:
                date.fromisoformat(r["date"])
                year, n = int(r["year"]), int(r["nclicks"])
                gaps = [float(r[f"ICI{j}"] or 0) for j in range(1, 31)]
            except ValueError:
                continue
            g = gaps[: n - 1]
            if any(gaps[n - 1:]) or not all(0.02 < x <= 3 for x in g):
                continue
            key = (r["date"], r["grpvar"], r["coda_type"], n, tuple(round(x, 6) for x in g))
            if key not in seen:
                seen.add(key)
                yield r["clan_name"], r["loc"], r["grpvar"], year, r["date"], n, g


def recount(codas):
    cells = defaultdict(list)
    for clan, loc, rep, year, _, n, g in codas:
        cells[n, rep, clan, loc, year].append([fmean(map(math.log, g))] + [x / sum(g) for x in g])
    strata, groups, reps = defaultdict(lambda: ([], [])), set(), set()
    kept = sorted((k, [fmean(c) for c in zip(*v)]) for k, v in cells.items() if len(v) >= 5)
    for (n, rep, clan, loc, year), _ in kept:
        groups.add((clan, loc, year))
        reps.add(rep)
    for (a, x), (b, y) in combinations(kept, 2):
        if a[0] == b[0] and a[2] != b[2]:
            d = (abs(x[0] - y[0]), math.dist(x[1:], y[1:]))
            strata[(*sorted((a[2], b[2])), a[0])][a[3] != b[3]].append((abs(a[4] - b[4]), a[1], b[1], d, a[3]))
    plain, first, mean, pairs = [], [], [], defaultdict(list)
    places, used, over, tied = Counter(), Counter(), 0, 0
    for (c1, c2, n), (same, other) in strata.items():
        if not same or not other:
            continue
        plain.append([fmean(p[3][k] for p in same) - fmean(p[3][k] for p in other) for k in (0, 1)])
        pairs[c1, c2].append(plain[-1])
        f, m = [], []
        for p in same:
            places[p[4]] += 1
            over += p[0] > 10
            near = min(abs(p[0] - q[0]) for q in other)
            if near <= 5:
                ties = [q for q in other if abs(p[0] - q[0]) == near]
                one = min(ties, key=lambda q: (q[1], q[2]))
                used[n, one[1], one[2]] += 1
                tied += len(ties) > 1
                f.append([p[3][k] - one[3][k] for k in (0, 1)])
                m.append([p[3][k] - fmean(q[3][k] for q in ties) for k in (0, 1)])
        if f:
            first.append([fmean(c) for c in zip(*f)])
            mean.append([fmean(c) for c in zip(*m)])
    out = {s: [fmean(c) for c in zip(*v)] for s, v in (("plain", plain), ("year_first", first), ("year_mean", mean))}
    out["spread"] = [pstdev([fmean(v[k] for v in vs) for vs in pairs.values()]) for k in (0, 1)]
    counts = [len(reps), len(groups), dict(places), over, sum(used.values()), tied, len(used), max(used.values())]
    return out, counts


def main():
    codas = list(read(sys.argv[1]))
    want = json.loads((Path(__file__).resolve().parent / "added.json").read_text(encoding="utf-8"))
    scored = Counter((c[2], c[5]) for c in codas)
    assert want["eligible_codas"] == len(codas)
    assert want["codas_scored"] == sum(n for n in scored.values() if n >= 5)
    for name, inside in (("1992_06_to_1993_04", True), ("other_rows", False)):
        part = [c[6] for c in codas if ("1992-06" <= c[4][:7] <= "1993-04") == inside]
        gaps = [round(1000 * x, 1) for g in part for x in g]
        on, w = sum(x % 25 in (0, 15) for x in gaps), want["coarse_timing"][name]
        assert (len(part), len(gaps), on) == (w["codas"], w["gaps"], w["on_steps"]), (name, len(part), len(gaps), on)
        print(name, f"{on} of {len(gaps)} gaps on steps, {on / len(gaps):.1%}")
    for name, rows in (
        ("all", codas),
        ("without_GAL", [c for c in codas if c[1] != "GAL"]),
        ("without_1992_06_to_1993_04", [c for c in codas if not "1992-06" <= c[4][:7] <= "1993-04"]),
    ):
        w = want[name]
        got, counts = recount(rows)
        for s, v in got.items():
            for m, x in zip(("tempo", "rhythm"), v):
                assert abs(x - w["observed"][s][m]) < 1e-9, (name, s, m, x)
        assert counts == [w["repertoires"], w["clan_place_year_groups"], w["same_place_pairs"],
                          w["same_place_pairs_over_10_years_apart"], *w["planned_tie_rule"].values()], (name, counts)
        print(name, "agrees:", ", ".join(f"{s} {v[0]:+.4f} {v[1]:+.4f}" for s, v in got.items()))
    print("PASS: all scores and counts of added.json come back")


if __name__ == "__main__":
    main()
