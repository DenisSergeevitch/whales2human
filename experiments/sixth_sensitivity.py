"""T-38. Exact paired counts and refitted forecasts under local rotations."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, pairwise
from math import prod, sqrt
from pathlib import Path
from random import Random
import sys

import numpy as np

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import sixth


WEIGHTS = (1, 2, 4, "max")
DRAWS = 2000


def blocks(rows, cue, y):
    indices = defaultdict(list)
    for i, row in enumerate(rows):
        indices[row.a.rec, row.a.role, sum(row.a.gaps) < 600 * sixth.MS].append(i)
    groups = []
    for ix in indices.values():
        # Identical rotations keep their multiplicity, including ties at the maximum.
        shifts = np.array([np.roll(cue[ix], k) for k in range(len(ix))])
        groups.append((ix, shifts, (shifts @ y[ix]).tolist()))
    return groups


def weights(counts, w):
    """Weight individual offsets, including those with identical joint counts."""
    if w == "max":
        best = max(counts)
        return [int(j == best) for j in counts]
    return [w**j for j in counts]


def mass(counts, w):
    by_count = Counter()
    for j, weight in zip(counts, weights(counts, w), strict=True):
        by_count[j] += weight
    total = by_count.total()
    return {j: Fraction(v, total) for j, v in by_count.items() if v}


def shared_quantile(parts):
    """Draw all counts in this unit with the same U, preserving their marginals."""
    cdfs, edges = [], {0, 1}
    for part in parts:
        values = sorted(part)
        cuts = list(accumulate(part[j] for j in values))
        cdfs.append((cuts, values))
        edges.update(cuts)
    out = Counter()
    for left, right in pairwise(sorted(edges)):
        total = sum(values[bisect_right(cuts, left)] for cuts, values in cdfs)
        out[total] += right - left
    return out


def distribution(rows, groups, w, unit):
    units = defaultdict(list)
    for ix, _, counts in groups:
        r = rows[ix[0]]
        key = {"block": ix[0], "file": r.a.rec, "date": r.day}[unit]
        units[key].append(mass(counts, w))
    result = {0: Fraction(1)}
    for parts in units.values():
        joint = shared_quantile(parts)
        updated = Counter()
        for i, p in result.items():
            for j, q in joint.items():
                updated[i + j] += p * q
        result = updated
    if sum(result.values()) != 1:
        raise ArithmeticError("Lost probability mass")
    return result


def tail(dist, threshold):
    return sum(p for j, p in dist.items() if j >= threshold)


def cutoff(dist):
    return next((j for j in sorted(dist) if tail(dist, j) <= Fraction(1, 20)), None)


def count_check(label, rows, groups, observed, *, coupled=False):
    units = ("block", "file", "date") if coupled else ("block",)
    n = sum(len(ix) for ix, _, _ in groups)
    for unit in units:
        laws = [distribution(rows, groups, w, unit) for w in WEIGHTS]
        null = laws[0]
        critical = cutoff(null)
        means = [sum(j * p for j, p in d.items()) for d in laws]
        if unit == "block":
            independent = critical
            expected = means
        elif means != expected:
            raise ArithmeticError("Dependence changed marginal means")
        rates = [tail(d, critical) if critical is not None else 0 for d in laws]
        print("count", label, unit, "n", n, "J", observed,
              "range", min(null), max(null),
              "tail", f"{float(tail(null, observed)):.6f}", "cut", critical,
              "block_cut_size", f"{float(tail(null, independent)) if independent is not None else 0:.6f}",
              "means", *(f"{float(m):.4f}" for m in means),
              "pass", *(f"{float(p):.6f}" for p in rates))
        if label == "all":
            print("null", unit, *(f"{j}={float(null[j]):.8f}" for j in sorted(null)))


def draws(groups, cue, w, n):
    rng = Random(382026)
    choices = [(ix, shifts, list(accumulate(weights(counts, w))))
               for ix, shifts, counts in groups if np.ptp(cue[ix])]
    for _ in range(n):
        a = cue.copy()
        for ix, shifts, cumulative in choices:
            k = bisect_right(cumulative, rng.randrange(cumulative[-1]))
            a[ix] = shifts[k]
        yield a


def wilson(successes, n):
    z = 1.96
    p = successes / n
    center = p + z*z / (2*n)
    half = z * sqrt((p * (1-p) + z*z / (4*n)) / n)
    return ((center - half) / (1 + z*z/n), (center + half) / (1 + z*z/n))


def meets_conditions(gain, wins, n_dates, slope):
    return gain >= .005 and 3*wins >= 2*n_dates and slope > 0


def forecast(x, y, days, cue, baseline):
    full = np.column_stack((x, cue))
    _, slope = sixth.fit(full, y, full)
    predicted = sixth.heldout(full, y, days)
    if not (np.isfinite(predicted).all() and np.isfinite(slope)):
        raise ArithmeticError("Nonfinite fit")
    delta = (baseline - y)**2 - (predicted - y)**2
    gains = [delta[days == d].mean() for d in np.unique(days)]
    return float(np.mean(gains)), sum(g > 0 for g in gains), float(slope), predicted


def replay(label, rows, settings):
    x, y, cue, days = sixth.arrays(rows)
    groups = blocks(rows, cue, y)
    dates = list(dict.fromkeys(days))
    mixed = [group for group in groups if np.ptp(cue[group[0]])]
    movable = sum(len(ix) for ix, _, _ in mixed)
    best_offsets = prod(counts.count(max(counts)) for _, _, counts in mixed)
    print("sample", label, "n dates files blocks movable A6 B6 both", len(rows), len(dates),
          len({r.a.rec for r in rows}), len(groups), movable, cue.sum(), y.sum(), cue @ y)
    print("mixed", label, len(mixed), "maximizing offset tuples", best_offsets)
    if len(dates) < 5 or min(movable, cue.sum(), y.sum(), len(y)-cue.sum(), len(y)-y.sum()) < 20:
        raise ValueError("Insufficient support")
    count_check(label, rows, groups, cue @ y, coupled=True)
    if label == "all":
        varying = [ix for ix, _, counts in groups if len(set(counts)) > 1]
        print("variable joint count: blocks pairs files dates", len(varying), sum(map(len, varying)),
              len({rows[ix[0]].a.rec for ix in varying}), len({rows[ix[0]].day for ix in varying}))
        print("variable blocks by date", dict(Counter(rows[ix[0]].day for ix in varying)),
              "observed joints in fixed-count blocks",
              sum(counts[0] for _, _, counts in groups if len(set(counts)) == 1))
        for day in dates:
            kept = [g for g in groups if rows[g[0][0]].day != day]
            use = days != day
            # Keep original indices: dropping a whole date cannot split any group.
            count_check("omit_" + day, rows, kept, cue[use] @ y[use])
    baseline = sixth.heldout(x, y, days)
    gain, wins, slope, _ = forecast(x, y, days, cue, baseline)
    print("recorded", label, f"gain {gain:+.8f} wins {wins} slope {slope:+.8f}")
    maximum = sum(max(counts) for _, _, counts in groups)
    predictions = []
    for w in settings:
        gains, joints = [], []
        passed = 0
        for a in draws(groups, cue, w, DRAWS):
            gain, wins, slope, predicted = forecast(x, y, days, a, baseline)
            if w == "max":
                if a @ y != maximum:
                    raise ArithmeticError("Missed maximum")
                predictions.append(predicted)
            if not gains:
                print("first", label, w, "J", a @ y, f"gain {gain:+.8f} wins {wins} slope {slope:+.8f}")
            gains.append(gain)
            joints.append(a @ y)
            passed += int(meets_conditions(gain, wins, len(dates), slope))
        lo, hi = wilson(passed, DRAWS)
        print("draws", label, w, DRAWS, f"mean_J {np.mean(joints):.4f} mean_gain {np.mean(gains):+.8f}",
              "gain_only", sum(g >= .005 for g in gains), "all_three", passed,
              f"wilson {lo:.6f} {hi:.6f}")
    return np.vstack([baseline, *predictions])


def decompose(rows, keep, full, reduced):
    """Post hoc. Split the change in mean gain by held-out date."""
    _, y, _, days = sixth.arrays(rows)
    april = days == "sw106a"
    np.testing.assert_allclose(full[:, keep & april], reduced[:, april[keep]], rtol=0, atol=1e-12)

    def gains(probs, outcomes):
        losses = (probs - outcomes)**2
        return losses[0] - losses[1:].mean(axis=0)

    before, after = gains(full, y), gains(reduced, y[keep])
    differences = {}
    for day in dict.fromkeys(days):
        a = before[days == day].mean()
        b = after[days[keep] == day].mean()
        differences[day] = b - a
        print("date_max", day, "full release", f"{a:+.8f} {b:+.8f}")
    print("April 16 retained disputed", f"{before[april & keep].mean():+.8f}",
          f"{before[~keep].mean():+.8f}")
    n = len(differences)
    change = differences.pop("sw106a")
    print("equal-date change April other", f"{change/n:+.8f}", f"{sum(differences.values())/n:+.8f}")


def main(root):
    rows = sixth.sample(root)
    ids = {(c.rec, c.row) for r in rows for c in (r.a, r.b)}
    _, y, cue, days = sixth.arrays(rows)
    if (len(rows), len(ids), len(set(days)), sum(cue), sum(y), cue @ y) != (346, 692, 9, 57, 57, 20):
        raise ValueError("T-38 reconstruction differs")
    print("distinct file-row keys", len(ids))
    keep = np.array([not (r.b.rec == "sw106a004_31356" and r.b.row in (3230, 3232, 3234, 3236))
                     for r in rows])
    covered = [r for r, keep_row in zip(rows, keep) if keep_row]
    if (len(covered) != 342 or not np.all(cue[~keep] == 1) or not np.all(y[~keep] == 0)
            or any(r.a.rec == "sw106a004_31356" for r in covered)):
        raise ValueError("Expected one excluded recording with four fixed A-only sixths")
    full = replay("all", rows, WEIGHTS)
    reduced = replay("release", covered, ("max",))
    replay("six_dates", [r for r in rows if r.day not in ("sw106a", "sw061b", "sw085a")], ("max",))
    print("post hoc")
    decompose(rows, keep, full, reduced)
    replay("omit_april16", [r for r in rows if r.day != "sw106a"], ("max",))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
