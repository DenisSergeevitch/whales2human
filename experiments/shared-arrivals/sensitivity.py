"""Post-score diagnostics under the same coverage and minimum-edit rules."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from itertools import chain, combinations, product
from math import ceil, floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import Sample
from switches import A, B, AB, OTHER, families, limits, worn

LO, HI = 1-F(20, 10**6), 1+F(20, 10**6)


def threshold(left, right):
    if not left or not right:
        return F(0)
    candidates = {LO, HI}
    for (x, y), (a, b) in combinations(left+right, 2):
        if y != b:
            q = F(x-a, y-b)
            if LO < q < HI:
                candidates.add(q)
    def cost(q):
        top = max(x-q*y for x, y in left)
        bottom = min(x-q*y for x, y in right)
        return max(F(0), (top-bottom)/(2*(1+q)))
    return min(map(cost, candidates))


def feasible(left, right, slack):
    # Independently eliminate b and use t = q/(1+q). For every A,B pair
    # (x_A - x_B)(1-t) - (y_A - y_B)t <= 2 slack.
    lo, hi = LO/(1+LO), HI/(1+HI)
    for (xa, ya), (xb, yb) in product(left, right):
        d = xa-xb
        a, b = d-2*slack, d+ya-yb
        if b > 0:
            lo = max(lo, a/b)
        elif b < 0:
            hi = min(hi, a/b)
        elif a > 0:
            return False
    return lo <= hi


def duration(marks, scale):
    x = [(a, b) for a, b, t in marks if t == A]
    y = [(a, b) for a, b, t in marks if t == B]
    slack = threshold(x, y)
    assert feasible(x, y, slack)
    unit = F(scale, 10**6)
    if slack > 0:
        assert not feasible(x, y, (ceil(slack/unit)-1)*unit)
    return floor(slack/unit), ceil(slack/unit)


def named_score(mask, mode, choice):
    n = len(mask)
    sequence = []
    for z in mask:
        if z == OTHER:
            z = {"one": 3, "new": 3+len(sequence),
                 "alternate": 4 if sequence and sequence[-1] == 3 else 3}[mode]
        elif z == AB:
            z = choice
        sequence.append(z)
    changes = sum(x != y for x, y in zip(sequence, sequence[1:]))
    return changes - F(sum(k*(n-k) for k in Counter(sequence).values()), n)


def split(paths, mode):
    start = 0
    for v in paths:
        yield mode[start:start+len(v)]
        start += len(v)
    assert start == len(mode)


def restricted(paths, modes, same):
    low = high = None
    for mode in modes:
        a = b = F(0)
        for mask in split(paths, mode):
            n, m = len(mask), mask.count(OTHER)
            repeat = sum(u == v == OTHER for u, v in zip(mask, mask[1:]))
            base = (m*m-n*repeat if same else m)-n
            x, y = worn(mask, n)
            a += F(base+x, n)
            b += F(base+y, n)
        low = a if low is None else min(low, a)
        high = b if high is None else max(high, b)
    return low, high


def fixed(paths, mode, choice):
    masks = list(split(paths, mode))
    tests = [sum(named_score(m, name, choice) for m in masks)
             for name in ("one", "new", "alternate")]
    scores = [limits(bytes(choice if k == AB else k for k in m)) for m in masks]
    return (*tests, sum(x for x, _ in scores), sum(y for _, y in scores))


def show(label, results):
    for i, row in enumerate([*results, list(map(sum, zip(*results, strict=True)))], 1):
        print(label, i if i <= len(results) else "All", *(f"{float(t):+.5f}" for t in row))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    sample = Sample(parser.parse_args().s19a)
    src, _, _ = sample.select()
    fits, bounds = [], []
    for i, paths in enumerate(src.values(), 1):
        marks = list(chain.from_iterable(paths))
        print("Date", i, "required tolerance [microseconds]", *duration(marks, sample.scale))
        _, modes = families(marks, sample.scale//2000, 20)
        fits.append((paths, min(modes)))
        bounds.append((*restricted(paths, modes, True), *restricted(paths, modes, False)))
    print("All fits | one outsider min max | new each time min max")
    show("AllFits", bounds)
    print("Fixed fit | one outsider, new each time, alternate two | any partition min max")
    for choice in (A, B):
        results = [fixed(paths, mode, choice) for paths, mode in fits]
        show("Prefer"+str(choice), results)
        if sum(r[-2] for r in results) < 0 < sum(r[-1] for r in results):
            break


if __name__ == "__main__":
    main()
