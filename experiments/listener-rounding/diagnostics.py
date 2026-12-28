"""Post-result checks specified in diagnostics-plan.md."""
from collections import Counter
from itertools import combinations

import numpy as np

from search import score
from weekly import draws, fixed


def decisive(f, leaves, complete):
    """Give one pair per necessary bit, differing only at that peak."""
    def label(x):
        return x.roster if complete else score(x.roster, f.splits)

    needed, pairs = 0, {}
    for a, b in combinations(leaves, 2):
        if label(a) == label(b):
            continue
        conflict = (a.on ^ b.on) & ~(a.free | b.free)
        if conflict.bit_count() == 1:
            # Copy required ones into the other box's free coordinates.
            x, y = a.on | (b.on & a.free), b.on | (a.on & b.free)
            assert x ^ y == conflict
            needed |= conflict
            pair = (min(x, y), max(x, y))
            if conflict not in pairs or pair < pairs[conflict]:
                pairs[conflict] = pair
    # No two different outcomes may agree on all retained bits.
    for a, b in combinations(leaves, 2):
        if label(a) != label(b):
            assert (a.on ^ b.on) & ~(a.free | b.free) & needed
    return pairs


def necessary(f, leaves, complete):
    return sum(decisive(f, leaves, complete))


def report_bits(data):
    for complete in (False, True):
        fields, files, wrong, outside = Counter(), 0, 0, 0
        for f, leaves in data:
            def outcome(row):
                return row if complete else score(row, f.splits)

            bits = necessary(f, leaves, complete)
            files += (bits != 0)
            fields.update(int(flag) for b, flag in zip(f.bits(), f.flags) if bits & b)
            old = outcome(f.printed)
            wrong += old != outcome(leaves[0].roster)
            outside += all(old != outcome(q.roster) for q in leaves)
        print("roster" if complete else "(N,D)", "necessary, loud/alike/both, files,",
              "incompatible none/every", sum(fields.values()), fields[1], fields[2],
              fields[3], files, wrong, outside)


def allocations(rows, budget):
    """One minimum-cost witness per weekly (N,D) combination at this cost."""
    if not rows:
        if budget == 0:
            yield ()
        return
    for s in rows[0]:
        if s.cost <= budget:
            for tail in allocations(rows[1:], budget - s.cost):
                yield (s,) + tail


def annual(table):
    # In 2022 the set of weeks never changes, so draws can be shared.
    rows = list(table.values())
    assert all(bool(row[0].n) == bool(row[-1].n) for row in rows)
    k = sum(bool(row[0].n) for row in rows)
    w = draws(k)
    checked = []
    for cost in range(1 + sum(max(s.cost for s in row) for row in rows)):
        tried = 0
        for choice in allocations(rows, cost):
            tried += 1
            n, d = (w @ np.array([(s.n, s.d) for s in choice if s.n])).T
            # Strict necessary conditions. At most 100 of 4,000 can lie
            # on or below the lower limit, likewise for the upper limit.
            if ((25*d[1:] <= -12*n[1:]).sum() > 100 or
                    (25*d[1:] >= 12*n[1:]).sum() > 100):
                continue
            count, _, weeks, p, a, b = fixed(choice)
            if count >= 300 and weeks >= 12 and -4 < p < 4 and -4 < a <= b < 4:
                return checked, choice
        checked.append(tried)
    return checked, None


def repeat_draws(table, witness):
    """Repeat only the two *fixed* 2022 reconstructions, no further search."""
    baseline = [next(s for s in row if s.cost == 0) for row in table.values()]
    pairs = [np.array([(s.n, s.d) for s in states if s.n], dtype=np.int64)
             for states in (baseline, witness)]
    assert np.array_equal(pairs[0][:, 0] > 0, pairs[1][:, 0] > 0)
    k = len(pairs[0])

    def intervals(seed, times):
        rng = np.random.default_rng(seed)
        samples = np.empty((times, 2))
        for start in range(0, times, 4000):
            w = rng.integers(0, k, (min(4000, times-start), k))
            for j, panel in enumerate(pairs):
                n, d = panel[w].sum(1).T
                samples[start:start+len(w), j] = 100*d / (12*n)
        return np.percentile(samples, [2.5, 97.5], axis=0, method="linear")

    passes = Counter()
    for seed in range(1, 101):
        lo, hi = intervals(seed, 4000)
        passes[tuple((lo > -4) & (hi < 4))] += 1
    print("seeds 1-100, neither / only witness / only baseline / both pass",
          *(passes[a, b] for a in (False, True) for b in (False, True)))
    for name, limits in zip(("none", "three"), intervals(0, 1_000_000).T):
        print("million draws", name, *(f"{v:+.6f}" for v in limits))
