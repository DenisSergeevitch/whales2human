"""T-4501. Compare two separate edits, always recomputing the legal shifts."""
from collections import Counter
from fractions import Fraction
from functools import cache
from math import fsum, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import credit
import readings


def low_a(raw, other, centers, weights):
    """Minimum for A only. Split the priority search at nonoverlapping blocks."""
    if not centers or not other:
        return Fraction()
    _, (windows, _), (_, denominator) = credit.cells(raw, other, centers)
    masses = Counter()
    for a, _, b, _, diff in windows:
        masses[a, b] += diff
    parts = []
    end = -1
    for (a, b), delta in sorted(masses.items()):
        if not delta:
            continue
        if a >= end:
            parts.append([])
        parts[-1].append((a, b, delta))
        end = max(end, b)

    @cache
    def best(block, i, j):
        if i >= j:
            return 0
        active = [(a, b, d) for a, b, d in parts[block] if a >= i and b <= j]
        if not active:
            return 0
        return min(weights[k]*sum(d for a, b, d in active if a <= k < b)
                   + best(block, i, k) + best(block, k+1, j) for k in range(i, j))

    total = 0
    for block, cells in enumerate(parts):
        total += best(block, cells[0][0], max(u[1] for u in cells))
    return Fraction(total, denominator)


def cut(raw, mobile, centers, weights, lost):
    """Erase the selected time and reconstruct the stretches."""
    blocks = []
    for t in raw:
        if t == lost:
            continue
        if not blocks or t-blocks[-1][-1] > 60*readings.T:
            blocks.append([])
        blocks[-1].append(t)
    for z in blocks:
        indices = [i for i, t in enumerate(centers) if z[0] <= t <= z[-1]]
        keep = [t for t in mobile if t != lost and z[0] <= t <= z[-1]]
        if keep and indices:
            yield (z, keep, [centers[i] for i in indices], [weights[i] for i in indices])


@cache
def perturb(raw, mobile, centers, weights):
    assert not set(mobile).intersection(centers)
    baseline = low_a(raw, mobile, centers, weights)
    # Check every unedited score against the original full optimization.
    _, cells, (_, denom) = credit.cells(raw, mobile, centers)
    rows = credit.prepare(cells, weights, 1)
    direct = credit.replay(rows, next(credit.orders(rows)))[0]
    assert baseline == Fraction(direct, denom)
    unknown, deleted = [], []
    for lost in mobile:
        retained = [u for u in mobile if u != lost]
        unknown.append(low_a(raw, retained, centers, weights))
        erased = cut(raw, mobile, centers, weights, lost)
        deleted.append(sum((low_a(*r) for r in erased), Fraction()))
    return baseline, unknown, deleted


def examine(runs):
    n = Counter((g, d) for *_, centers in runs for _, g, d in centers)
    size = {}
    for g, _ in n:
        u, v = n[g, True], n[g, False]
        if min(u, v) >= 5:
            size[g] = sqrt(u*v/(u+v))
    norm = fsum(size.values())
    baseline = []
    changes = [[], []]
    for _, _, raw, mobile, cues in runs:
        t = tuple(t for t, g, _ in cues if g in size)
        if not t or not mobile:
            continue
        g, = {g for _, g, _ in cues if g in size}
        u, v = n[g, True], n[g, False]
        weights = tuple(v if d else -u for _, g, d in cues if g in size)
        scale = size[g]/norm/(u*v)
        initial, *cases = perturb(raw, mobile, t, weights)
        baseline.append(scale*float(initial))
        for group, edits in zip(changes, cases, strict=True):
            group.append([scale*float(initial-y) for y in edits])
    value = fsum(baseline)
    print("Original minimum, active stretches", f"{value:+.9f}", len(baseline))
    for label, blocks in zip(("Unassigned", "Missing"), changes, strict=True):
        drop = sorted((max(z) for z in blocks if max(z) > 0), reverse=True)
        scores = [value-x for z in blocks for x in z]
        negative = sum(z < -1e-9 for z in scores)
        print(label, "edits on active stretches, reversals, unresolved, min",
              len(scores), negative, sum(abs(z) <= 1e-9 for z in scores),
              f"{min(scores):+.9f}")
        for i in range(1, len(drop)+1):
            after = value - fsum(drop[:i])
            if after <= 1e-9:
                print("Budget, before, after", i, f"{value-fsum(drop[:i-1]):+.9f}",
                      f"{after:+.9f}")
                break
        else:
            print("No crossing", f"{value-fsum(drop):+.9f}")


def main(csv_path, folder):
    t = readings.T
    z = [v*t for v in (0, 3, 60, 120, 122)]
    split = list(cut(z, [z[1], z[2], z[4]], [0, z[3]], [1, -1], z[2]))
    assert [r[0] for r in split] == [z[:2], z[3:]]
    print("60 s bridge check passed")
    table = readings.read(csv_path, folder)
    _, full = readings.panel(table)
    print("Main")
    examine(full)
    print("Both exclusions")
    examine(readings.panel(table, late=True, clocks=True)[1])
    keep = set()
    for day in {d for _, d, *_ in full}:
        counts = Counter()
        for tag, d, *_, c in full:
            if d == day:
                counts[tag] += len(c)
        keep.add(min(counts, key=lambda x: (-counts[x], x)))
    print("One view")
    examine([run for run in full if run[0] in keep])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
