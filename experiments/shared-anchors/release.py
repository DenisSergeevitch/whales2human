"""T-4418. Release possibly false links while retaining both observations."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import groupby, pairwise, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anchors
from frontier import FREE, A, B, same


def paths(words):
    """Two-edge label corrections, one-edge corrections, edge counts per path."""
    two, one = [], []
    counts = Counter()
    for k, word in enumerate(words):
        start = 0
        for label, sequence in groupby(word):
            end = start+len(list(sequence))
            edges = end-start-1
            if label and edges:
                counts[edges] += 1
                two.extend((k, j) for j in range(start+1, end-1, 2))
                if edges % 2:
                    one.append((k, end-1))
            start = end
    r = sum(a*n for a, n in counts.items())
    k = sum(((a+1)//2)*n for a, n in counts.items())
    assert r == 2*len(two)+len(one) and k == len(two)+len(one)
    return r, k, two+one, counts


def bound(r, k, e, f):
    return max(0, r-2*e-f, k-e-f)


@lru_cache(maxsize=None)
def unordered(a, b, others, left, right):
    """Try every next source without using the count formula."""
    if a+b+others == 0:
        return same(left, right)
    opts = []
    for i, size in enumerate((a, b, others)):
        if size:
            rem = [a, b, others]
            rem[i] -= 1
            label = (A, B, FREE)[i]
            opts.append(same(left, label)+unordered(*rem, label, right))
    return min(opts)


@lru_cache(maxsize=None)
def preserve(x, y, left, right):
    """Try either next recorded mark when each list keeps its local order."""
    if not x and not y:
        return same(left, right)
    options = []
    if x:
        options.append(same(left, x[0])+preserve(x[1:], y, x[0], right))
    if y:
        options.append(same(left, y[0])+preserve(x, y[1:], y[0], right))
    return min(options)


@lru_cache(maxsize=None)
def release_curves(word):
    """Every subset of links. The free outer boundaries carry no cost."""
    n = len(word)
    costs = [n]*(n+1)
    ordered = [n]*(n+1)
    for mask in range(1 << n):
        last = FREE
        first = 0
        value = fixed = 0
        for j in range(n+1):
            if mask & (1 << j):
                continue
            current = word[j] if j < n else FREE
            gap = word[first:j]
            a, b = gap.count(A), gap.count(B)
            h = unordered(a, b, 2*len(gap)-a-b, last, current)
            x = tuple(t if t == A else FREE for t in gap)
            y = tuple(t if t == B else FREE for t in gap)
            # Permitting internal disorder can help a particular release set.
            # Compare the optimized versions separately below.
            u = preserve(x, y, last, current)
            assert h <= u
            value += h
            fixed += u
            first, last = j+1, current
        k = mask.bit_count()
        costs[k] = min(costs[k], value)
        ordered[k] = min(ordered[k], fixed)
    assert all(min(costs[:j+1]) == min(ordered[:j+1]) for j in range(n+1))
    return tuple(costs)


def witness(words, labels, releases):
    corrections = set(labels)
    changed = splits = missing = 0
    for k, word in enumerate(words):
        projected = {A: [], B: []}
        true = []
        prior = FREE
        for j, original in enumerate(word):
            source = FREE if (k, j) in corrections else original
            assert original or source == FREE
            if same(prior, source):
                if splits < releases:
                    # Free mark in the other list first. Keep both local orders.
                    true.append(FREE)
                    projected[3-source].append(0)
                    projected[source].append(1)
                    splits += 1
                else:
                    true.append(FREE)
                    missing += 1
                    for side in projected:
                        projected[side].append(int(source == side))
            else:
                for side in projected:
                    projected[side].append(int(source == side))
            true.append(source)
            prior = source
        assert not any(same(x, y) for x, y in pairwise(true))
        for side, bits in projected.items():
            changed += sum(bit != int(x == side) for bit, x in zip(bits, word, strict=True))
    assert changed == len(labels) and splits <= releases
    return missing


def check(words):
    r, k, selected, sizes = paths(words)
    for e in range(k+1):
        for f in range(r+1):
            assert witness(words, selected[:e], f) == bound(r, k, e, f)
    return r, k, sizes


def toys():
    cases = budgets = 0
    for n in range(1, 7):
        for word in product((FREE, A, B), repeat=n):
            r, k, _ = check([word])
            costs = [[n]*(n+1) for _ in range(n+1)]
            for changed in product(*[(v, FREE) if v else (v,) for v in word]):
                e = sum(a != b for a, b in zip(changed, word))
                for f, h in enumerate(release_curves(changed)):
                    costs[e][f] = min(costs[e][f], h)
            for e in range(n+1):
                for f in range(n+1):
                    best = min(min(row[:f+1]) for row in costs[:e+1])
                    assert best == bound(r, k, e, f)
                    budgets += 1
            cases += 1
    print("Toy strings, joint budgets", cases, budgets)


def report(sample):
    data, _ = sample.runs("no_conflict")
    all_words = []
    for rank, day in enumerate(sample.days, 1):
        runs = data.get(day, [])
        if not runs:
            continue
        assert all(not x and not y for c in runs for x, y in c.gaps)
        words = [c.anchors for c in runs]
        assert all(max(w) <= 2 for w in words)
        r, k, sizes = check(words)
        print("Rank, R, K, edge length:paths", rank, r, k, *sorted(sizes.items()))
        all_words.extend(words)
    r, k, sizes = check(all_words)
    print("All R, K, edge length:paths", r, k, *sorted(sizes.items()))
    print("Pooled budget pairs checked", (r+1)*(k+1))
    print("Extra labels : minimum releases without hidden calls")
    print(*(f"{e}:{bound(r, k, e, 0)}" for e in range(k+1)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser()
    parser.add_argument("s19a", type=Path)
    toys()
    report(anchors.Sample(parser.parse_args().s19a))
