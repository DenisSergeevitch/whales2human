"""Check T-880 by counting adjacency in partly forbidden permutations."""

from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import permutations, product
from math import factorial, isclose
from pathlib import Path
from statistics import fmean
import argparse
import csv


def audit_pairs(pairs):
    """Return mean adjacent fraction and whether adjacency can change."""
    n = len(pairs)
    a, b = zip(*pairs)
    # Each coefficient at degree k counts placements of k forbidden
    # matches. Track available first and second positions at the last
    # index, plus all possible adjacent edges on unused positions.
    poly = [(1, 0, 0, 0)]
    for leader, runner in [(a.count(i), b.count(i)) for i in range(4)]:
        new = [[0]*4 for _ in range(len(poly) + min(leader, runner))]
        weight = 1
        for k in range(min(leader, runner)+1):
            u, v = leader-k, runner-k
            for h, (base, prev_u, prev_v, adj) in enumerate(poly):
                term = new[h+k]
                term[0] += base * weight
                term[1] += u * base * weight
                term[2] += v * base * weight
                term[3] += (adj + prev_u*v + prev_v*u) * weight
            weight = -weight * u * v // (k+1)
        poly = new
    # Complete the remaining permutation freely. An adjacent edge
    # consumes one additional slot.
    count = sum(t[0]*factorial(n-i) for i, t in enumerate(poly))
    total = sum(t[3]*factorial(n-i-1) for i, t in enumerate(poly[:n]))
    expected = total / (count*n)

    # A change in the total is possible iff some simple cycle changes it.
    edges = defaultdict(set)
    for i, j in set(pairs):
        for k in range(4):
            if k != i and k != j:
                edges[j, k].add(int(abs(i-k) == 1) - int(abs(i-j) == 1))
    variable = any(sum(changes) for length in range(2, 5)
                   for cycle in permutations(range(4), length)
                   for changes in product(*(edges[p, q] for p, q in
                                             zip(cycle, cycle[1:]+cycle[:1]))))
    if n <= 7:
        values = [sum(abs(i-j) == 1 for i, j in zip(a, perm)) for perm in permutations(b)
                  if all(i != j for i, j in zip(a, perm))]
        assert len(values) == count and sum(values) == total
        assert variable == (min(values) != max(values))
    return expected, int(variable)


def check(path, archive, reference):
    digest = {"S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
              "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
    if sha256(path.read_bytes()).hexdigest() != digest[archive]:
        raise ValueError(archive)
    groups, support = defaultdict(list), defaultdict(Counter)
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if archive == "S02":
                y, m, d = map(int, r["date"].split("-")) if r["nclicks"] == "5" else (0, 0, 0)
                k, c, u = r["coda_type"], r["clan_name"], r["grpvar"]
            else:
                if r["nClicks"] != "5":
                    continue
                d, m, y = map(int, r["Date"].replace("/", "-").split("-"))
                k, c, u = r["CodaType"], r["Clan"], r["Unit"]
            if not y or "#N/A" in (k, c) or u == "ZZZ" or "NOISE" in k:
                continue
            x = tuple(Decimal(r[f"ICI{j}"]) for j in range(1, 5))
            if min(x) > 0:
                support[k][y] += 1
                groups[(y, m, d), c, u, k].append((i, x))
    for strict in (0, 1):
        days = defaultdict(list)
        audited = small = 0
        for (day, c, u, k), entries in groups.items():
            y = day[0]
            valid = [t for t, s in support.items() if len(set(s)-{y}) >= 3 and sum(s.values())-s[y] >= 20]
            if len(valid) < 2 or k not in valid:
                continue
            selected = [(i, x) for i, x in entries if not strict or len(set(x)) == 4]
            n = len(selected)
            if n < 5:
                continue
            pairs = []
            for row, x in selected:
                a = x.index(max(x))
                b = max((j for j in range(4) if j != a), key=x.__getitem__)
                pairs.append((a, b))
            obs = sum(abs(a-b) == 1 for a, b in pairs)
            exp, varying = audit_pairs(pairs)
            key = archive, strict, selected[0][0]
            ref = reference.pop(key)
            if (n, obs, varying) != (int(ref[3]), int(ref[4]), int(ref[6])) or not isclose(exp, float(ref[5]), abs_tol=1e-13):
                raise AssertionError(key)
            audited += 1
            small += n <= 7
            days[day].extend([obs/n-exp]*n)
        years = defaultdict(list)
        for day, differences in days.items():
            years[day[0]].append(fmean(differences))
        print(archive, "no ties", strict, "cells", audited, "enumerated", small,
              "gain", f"{fmean(map(fmean, years.values())):+.9f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pacific", "dominica", "details"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with args.details.open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    reference = {(v[0], int(v[1]), int(v[2])): v for v in rows}
    assert len(rows) == len(reference)
    check(args.pacific, "S02", reference)
    check(args.dominica, "S01", reference)
    assert not reference
