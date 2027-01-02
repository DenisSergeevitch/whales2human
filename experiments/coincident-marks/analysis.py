"""Bounds on the number of distinct paired marks behind #3074."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
import csv
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

TOOLS = Path(__file__).resolve().parents[2] / "tools"


def pinned(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest
    return data.decode("utf-8-sig")


pinned(TOOLS / "coda_pairs.py", "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b")
pairs = pinned(TOOLS / "coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
sys.path.insert(0, str(TOOLS))
import coda_pairs as parent


def matching(edges):
    # Reassign an existing partner recursively to make room for each new mark.
    links = defaultdict(list)
    owner = {}
    if not edges:
        return 0
    matrix = np.zeros((1+max(i for d, i, j in edges), 1+max(j for d, i, j in edges)), int)
    for d, i, j in edges:
        links[i].append(j)
        matrix[i, j] = 1

    def place(i, seen):
        for j in links[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or place(owner[j], seen):
                owner[j] = i
                return True
        return False

    for i in links:
        place(i, set())
    idx = linear_sum_assignment(matrix, maximize=True)
    assert matrix[idx].sum() == len(owner)
    return len(owner)


def inspect(a, b, offset, printed=None):
    lags = sorted((y-x-offset, i, j)
                  for i, x in enumerate(a["clicks"]) for j, y in enumerate(b["clicks"])
                  if abs(y-x-offset) <= .2)
    score, first, optimum, around = (0, 0., set(), set()), 0, 0, 0
    overlap = False
    for k, (d, i, j) in enumerate(lags):
        band = [q for q in lags[k:] if q[0] <= d+.005]
        left = {u for _, u, v in band}
        right = {v for _, u, v in band}
        size = min(len(left), len(right))
        matched = matching(band)
        assert matched <= size
        optimum = max(optimum, matched)
        if printed is not None:
            clipped = [q for q in band if abs(q[0]+offset-printed) <= .0055+1e-12]
            around = max(around, matching(clipped))
        if size > score[0]:
            score = size, median(q[0] for q in band), left, right
            first = matched
            overlap = len(band) > size
    assert score == parent.shared(a, b, offset)
    return score[0], first, optimum, around, overlap


def examine(table, data):
    raw = list(parent.read(data))
    groups = defaultdict(list)
    for a in raw:
        groups[a["tag"]].append(a)
    published = {(int(p["line"]), int(p["other_line"])): p
                 for p in csv.DictReader(pairs.splitlines()) if p["table"] == table}
    restored = {(a["line"], b["line"]): (n, f"{d:.3f}", int(part))
                for a, b, n, d, part in parent.pairs(raw)}
    assert restored == {k: (int(v["together"]), v["other_tag_later_s"], int(v["part"]))
                        for k, v in published.items()}
    seen, groupsizes = set(), defaultdict(Counter)
    print(table, len(raw), "rows", len(published), "listed")
    for x, y in combinations(sorted(groups), 2):
        if x[:5] != y[:5]:
            continue
        fit = parent.clock(groups[x], groups[y])
        if fit is None and (x, y) not in parent.CLOCKS:
            continue
        for a, b in product(groups[x], groups[y]):
            start = a["clicks"][0]
            offset = fit(start) if fit else parent.CLOCKS[x, y]
            if abs(b["clicks"][0]-start-offset) >= 3:
                continue
            key = a["line"], b["line"]
            record = published.get(key)
            center = float(record["other_tag_later_s"]) if record else None
            count, first, best, clipped, repeated = inspect(a, b, offset, center)
            needed = max(3, .6*min(len(a["clicks"]), len(b["clicks"])))
            assert first <= best <= count
            strata = ["all"]
            if count >= needed:
                strata.append("threshold")
            if record:
                assert count == int(record["together"]) and count >= needed
                seen.add(key)
                strata.extend(["printed", x+"/"+y])
                if record["part"] == "1":
                    strata.append("parts")
                if record["click_twice"]:
                    strata.append("flagged")
            spaced = all(g > .005 for r in (a, b) for g in r["gaps"])
            if spaced:
                assert not repeated and first == count
            for group in strata:
                groupsizes[group].update(n=1, touched=count, crowded=int(repeated),
                                         loss_first=int(first < count), loss_best=int(best < count),
                                         lose_gate=int(best < needed <= count),
                                         lose_printed=int(record is not None and clipped < count))
            if first < count or (record and clipped < count):
                print("exception", x, y, key, count, first, best, clipped, bool(record))
    assert seen == set(published)
    print("unit n sum_together crowded first_loss best_loss loses_gate printed_band_loss")
    for label, totals in groupsizes.items():
        print(label, *totals.values())


if __name__ == "__main__":
    a = {"clicks": [0., .001, .100]}
    b = {"clicks": [0., .100, .101]}
    demo = inspect(a, b, 0.)
    assert demo[:3] == (3, 2, 2)
    print("synthetic: touched, first, best", *demo[:3])
    folder = Path(sys.argv[1])
    examine("S19A", pinned(folder / "retag.csv",
                           "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    examine("dialogues", pinned(folder / "sperm-whale-dialogues.csv",
                                "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"))
