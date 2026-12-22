"""T-588. Separate April training information from April evaluation."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vowel_move as vm


def select(root, details):
    def key(c):
        return c["pair"], c["row"]

    hand = vm.build(root)
    auto = {key(c): c for c in vm.build(root, auto=True)}
    common = [c for c in hand if key(c) in auto]
    print("hand auto common", len(hand), len(auto), len(common))
    codas, dates = vm.load(root)
    last, offsets, kept = {}, {}, []
    for c in common:
        a, b = c["pair"]
        if (a, b) not in offsets:
            lo, hi = sorted((a, b))
            off, _ = vm.clock(codas[lo], codas[hi])
            offsets[a, b] = off if a == lo else -off
            if vm.sensors(root, b, dates[b])[2] != 10:
                raise ValueError("Expected a 10 Hz recipient")
    def sample(c):
        return vm.index(10, c["t0"] + offsets[c["pair"]])

    for c in sorted(common, key=lambda c: (c["pair"][1], sample(c), c["t0"], c["row"])):
        b = c["pair"][1]
        k = sample(c)
        if b in last and k < last[b]+50:
            if details:
                print("overlap", c["row"], b, k)
            continue
        last[b] = k
        kept.append(dict(c, sample=k, auto=auto[key(c)]["cue"]))
    print("kept", len(kept), Counter(c["pair"] for c in kept))
    return kept


def test(cases, field, details):
    day = np.array([c["date"] for c in cases])
    labels = np.array([c[field] for c in cases])
    first, *later = sorted(set(day))
    april = np.flatnonzero(day == first)
    if first != "2014-04-29" or len(april) != 7 or len(later) != 3:
        raise ValueError("Check recording dates and common sample")

    def score(name, sample=cases, cue=labels, dates=later, show=False):
        target = np.array([c["y2"] for c in sample])
        gain, folds, base, full, _ = vm.lodo(sample, target, cue, dates)
        if show:
            print(name, "equal-date gain", gain)
            for d, (n, b, f) in folds.items():
                print(name, d, n, b, f, b-f)
            if details:
                for c, b, f in zip(sample, base, full):
                    if np.isfinite(b):
                        print("case", name, c["row"], *c["pair"], c["sample"], b, f)
        return gain, folds

    print(field, "April rows", [cases[i]["row"] for i in april],
          "i labels", int(labels[april].sum()))
    score("all", dates=[first]+later, show=True)
    actual, folds = score("later", show=True)
    omit, _ = score("omit", [c for c in cases if c["date"] != first],
                    labels[day != first], show=True)
    for drop in later:
        print("drop test", drop, np.mean([b-f for d, (_, b, f) in folds.items() if d != drop]))
    for i in april:
        print("drop training", cases[i]["row"],
              score(None, cases[:i]+cases[i+1:], np.delete(labels, i))[0])

    def assign(values):
        cue = labels.copy()
        cue[april] = values
        return score(None, cue=cue)[0]

    values = []
    for ones in combinations(range(len(april)), int(labels[april].sum())):
        perm = np.zeros(len(april))
        perm[list(ones)] = 1
        values.append(assign(perm))
    print("assignments N min mean max actual-minus-mean better tied",
          len(values), min(values), np.mean(values), max(values), actual-np.mean(values),
          sum(v > actual+1e-8 for v in values), sum(abs(v-actual) <= 1e-8 for v in values))
    print("better than omission", sum(v > omit for v in values),
          "positive", sum(v > 0 for v in values))
    print("nonzero shifts", [float(assign(np.roll(labels[april], k))) for k in range(1, len(april))])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    selected = select(args.data, args.rows)
    for field in ("auto", "cue"):
        test(selected, field, args.rows)
