"""T-334. Post-score challenges on the same plot. No tuning or fitting."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import isfinite
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_layer import NAMES, PANELS, gulf_panels, minute, opportunities, summary
from trio_choice import gulf_pixels, sample_gulf


def origins(pixels, label, seconds):
    gains = []
    for second in seconds:
        z, flags = [], Counter()
        for j, (_, data, _, minutes) in enumerate(sample_gulf(pixels, second)):
            z.append({t: d for d, _, t in data.values()})
            for m in minutes:
                flags[int(m)] |= 1 << j
        trials, _ = opportunities(z)
        rows = [r for m, qs in trials.items() for q in qs
                if q.informative and (r := q.choose(flags[m]))]
        counts = Counter(r.trial.b for r in rows)
        gain = mean(r.gain for r in rows)
        gains.append(gain)
        print(label, second, len(rows), *(counts[b] for b in PANELS),
              *(round(mean(r.errors()[i] for r in rows), 5) for i in (0, 1, 2)),
              round(gain, 5))
    print("range", label, min(gains), max(gains), "positive, zero, negative",
          sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains))


def timing(trials, points):
    # Precompute all occupancies. One move must affect every view of the symbol.
    lookup = {(m, mask): [case for q in qs if q.informative and (case := q.choose(mask))]
              for m, qs in trials.items() for mask in range(8)}

    def selected(offsets):
        flags = Counter()
        for j, x in points:
            flags[minute(x + offsets.get((j, x), 0))] |= 1 << j
        return [r for m, mask in flags.items() for r in lookup.get((m, mask), ())]

    def evaluate(offsets):
        rows = selected(offsets)
        return sum(r.gain for r in rows), len(rows)

    def cases(offsets):
        return {(NAMES[r.trial.b], r.trial.t, NAMES[r.marked], r.gain) for r in selected(offsets)}

    original = cases({})
    for offset in product((-1, 0, 1), repeat=3):
        total, n = evaluate({p: offset[p[0]] for p in points})
        print("panel offsets", *offset, n, round(total/n, 5))

    # A three-pixel neighbourhood can cross at most one minute boundary.
    moves = [((j, x), d) for j, x in points for d in (-1, 1) if minute(x+d) != minute(x)]
    assert len(set(p for p, d in moves)) == len(moves)
    for k in (1, 2):
        results = [(evaluate(dict(c)), c) for c in combinations(moves, k)]
        (total, n), example = min(results)
        print(k, "changes, nonpositive / total", sum(s <= 0 for (s, n), c in results),
              len(results), "min sum", total, "n", n, "example",
              [(NAMES[j], x, d, minute(x), minute(x+d)) for (j, x), d in example])
        changed = cases(dict(example))
        print("B, t, marked, gain. Removed", sorted(original - changed),
              "added", sorted(changed - original))
        if total <= 0:
            break


def rotations(rows, flags):
    def costs(group):
        return [sum(abs(r.trial.target - r.trial.predictions[group[i-k].marked])
                    for i, r in enumerate(group)) for k in range(len(group))]

    by_b, cells = defaultdict(list), defaultdict(list)
    for r in rows:
        q = r.trial
        by_b[q.b].append(r)
        phase = (q.t >= 736) + (q.t >= 860)
        own = bool(flags[q.t-2] & (1 << q.b))
        direction = (q.change > 0) - (q.change < 0)
        cells[q.b, phase, own, direction].append(r)
    sums = list(map(sum, product(*(costs(group) for group in by_b.values()))))
    print("joint shifts as good or better", sum(s <= sums[0] for s in sums), len(sums),
          "cue and mean shift", sums[0] / len(rows), mean(sums) / len(rows))
    mixed = [g for g in cells.values() if len({r.marked for r in g}) > 1]
    print("mixed cells / all, rows", len(mixed), len(cells), sum(map(len, mixed)),
          "mean shift across all rows", sum(mean(costs(g)) for g in cells.values()) / len(rows))
    summary("mixed only", [r for g in mixed for r in g])


def main(path):
    z, points, flags = [], [], Counter()
    # Pre, during, post. SWSS Fig. 5.7.6. Rounded rates are a scale check only.
    rates = ((9, 10.2, 20), (10, 9.7, 17.8), (16, 11.2, 21.2))
    for j, (name, data, cols, minutes) in enumerate(gulf_panels(path)):
        z.append({t: d for d, _, t in data.values()})
        points.extend((j, int(x)) for x in cols)
        for t in minutes:
            flags[int(t)] |= 1 << j
        edges = [min(z[j]), 736, 860, max(z[j])+1]
        marks = list(map(minute, cols))
        for a, b, rate in zip(edges, edges[1:], rates[j]):
            print(name, a, b, "columns, bins, rate-implied", sum(a <= t < b for t in marks),
                  len(set(marks) & set(range(a, b))), round((b-a)*rate/60, 2))

    trials, _ = opportunities(z)
    rows = [r for m, qs in sorted(trials.items()) for q in qs
            if q.informative and (r := q.choose(flags[m]))]
    before, both = [], []
    missing = 0
    for r in rows:
        q = r.trial
        depths = z[q.b]
        if not all(isfinite(depths.get(t, float("nan"))) for t in range(q.t-4, q.t-1)):
            missing += 1
            continue
        start, layer = depths[q.t-2], q.layers[r.marked]
        if (start - depths[q.t-4]) * (layer - start) <= 0:
            before.append(r)
            if q.change * (layer - q.depth) <= 0:
                both.append(r)
    print("earlier history missing", missing)
    summary("no earlier approach", before)
    summary("both guards", both)
    for own in (False, True):
        summary(f"B symbol {own}", [r for r in rows
                if bool(flags[r.trial.t-2] & (1 << r.trial.b)) == own])
    rotations(rows, flags)
    timing(trials, points)
    print("grid second n top mid low motion shared cue gain")
    pixels = list(gulf_pixels(path))
    origins(pixels, "grid", range(60))
    # Half a column spans 2400/239 seconds. Modulo 60 seconds every
    # mark crossing or change of nearest column is a multiple of 60/239.
    origins(pixels, "boundary", (Fraction(60*k, 239) for k in range(239)))
    origins(pixels, "interior", (Fraction(60*k+30, 239) for k in range(239)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
