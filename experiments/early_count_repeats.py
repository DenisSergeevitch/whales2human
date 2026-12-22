"""Do the repeated listings in S429C affect the two-second forecast?"""
from argparse import ArgumentParser
from collections import Counter
from decimal import Decimal
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_count as forecast


def longest(pairs):
    """Longest run with both original and repeat indices increasing by one."""
    best = (0, None, None)
    n = 0
    for old, new, first_id, later_id in pairs:
        if not n or old != prev_old+1 or new != prev_new+1:
            start = first_id, later_id
            n = 0
        n += 1
        if n > best[0]:
            best = n, start, (first_id, later_id)
        prev_old, prev_new = old, new
    return best


def load(root):
    keys = {f'"sw17_{k}"'.encode(): k for k in forecast.START}
    counts = {k: Counter() for k in forecast.START}
    first = {k: {} for k in forecast.START}
    identical = {k: [] for k in forecast.START}
    mismatches = {k: Counter() for k in forecast.START}
    with forecast.checked(root, "S429C/clall.txt").open("rb") as f:
        next(f)
        for index, row in enumerate(f):
            identity, seconds, tag, depth = row.split()
            if tag not in keys:
                continue
            k = keys[tag]
            u = round(float(seconds)*forecast.S)
            rid = int(identity.strip(b'"'))
            counts[k][u] += 1
            if u not in first[k]:
                first[k][u] = index, rid, seconds, depth
                continue
            i, r, sec, z = first[k][u]
            mismatches[k]["decimal"] += Decimal(sec.decode()) != Decimal(seconds.decode())
            mismatches[k]["literal time"] += sec != seconds
            mismatches[k]["literal depth"] += z != depth
            if (seconds, depth) == (sec, z):
                identical[k].append((i, index, r, rid))
    raw, distinct = {}, {}
    for k, freq in counts.items():
        ticks = sorted(freq)
        runs = [len(list(group)) for dup, group in groupby(ticks, key=lambda t: freq[t] > 1) if dup]
        print(k, "multiplicity", dict(Counter(freq.values())), "mismatches", dict(mismatches[k]),
              "longest literal run and paired row IDs", longest(identical[k]),
              "sorted runs, max length", len(runs), max(runs, default=0))
        origin = forecast.START[k]*forecast.S
        repeated = [t for t in ticks if freq[t] > 1]
        if repeated:
            print("duration, seconds from pre-approach cutoff to first repeat",
                  (repeated[-1]-repeated[0])/forecast.S,
                  (origin+repeated[0])/forecast.S-forecast.WINDOW[k[:3]][1])
        raw[k] = [origin+t for t in ticks for _ in range(freq[t])]
        distinct[k] = [origin+t for t in ticks]
    return distinct, raw


def compare(pair, clean, raw):
    np.testing.assert_array_equal(clean[:, :2], raw[:, :2])
    np.testing.assert_array_equal(clean[:, -4], raw[:, -4])
    for flag in (1, 0):
        mask = clean[:, -4] == flag
        c, r = clean[mask], raw[mask]
        changed = r != c
        print(pair, "A", "a" if flag else "b", len(c), "changed target/repeat/early/any feature",
              *(int(changed[:, j].sum()) for j in (2, 3, -3)), int(changed[:, 3:].any(1).sum()))
        if changed[:, 2].any():
            j = (r[:, 2]-c[:, 2]).argmax()
            print("largest target difference at t, distinct, raw",
                  int(c[j, 0]), int(c[j, 2]), int(r[j, 2]))


def main(root):
    assert longest([(0, 3, 1, 4), (1, 4, 2, 5), (2, 6, 3, 7)]) == (2, (1, 4), (2, 5))
    clean, raw = load(root)
    context = forecast.positions(root), forecast.pressure(root)
    print("models", *forecast.MODELS)
    unique, full = {}, {}
    for pair in forecast.WINDOW:
        unique[pair] = forecast.design((clean, *context), pair)
        full[pair] = forecast.design((raw, *context), pair)
        compare(pair, unique[pair], full[pair])
    for held, other in (("182", "186"), ("186", "182")):
        for label, train, test in (("distinct", unique, unique), ("raw", full, full),
                                   ("raw training only", full, unique)):
            print(label)
            forecast.score(held, train[other], test[held], .01, False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
