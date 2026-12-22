"""T-613. Does 01 on A predict a new start on B better than 10?"""

import argparse
import itertools
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

# Reuse T-368's hash checks, UTC grids, five-minute motion and ridge fits.
base = SimpleNamespace(**run_path(str(Path(__file__).with_name("buzz-direction") / "score.py")))
MINUTE = base.MIN  # tenths of a second


@dataclass
class Decision:
    a: str
    b: str
    rows: tuple  # two A row names, B row name
    start: int   # first A minute
    t: int       # start of B target
    own: tuple
    both: tuple
    x: int       # most recent A flag
    y: int       # B outcome


def decisions(tags, group, names):
    out, counts = [], Counter()
    extra = 0
    for b in names:
        rec = tags[b]
        for i, t in enumerate(rec.t):
            hb = base.history(rec, i)
            if hb is None:
                counts["B_history"] += 1
                continue
            motion, flags = hb
            if motion[0] < 20:
                counts["shallow"] += 1
                continue
            choices = []
            for a in names:
                if a == b:
                    continue
                tag = tags[a]
                j = tag.before(t, 300)
                if j < 1:
                    continue
                lag = t - tag.t[j] - MINUTE
                ha = base.history(tag, j + 1)
                if 300 <= lag < 900 and ha is not None:
                    choices.append((lag, a, j, ha))
            if not choices:
                counts["A_history"] += 1
                continue
            extra += len(choices) - 1
            lag, a, j, (other, marks) = min(choices)
            if marks[-2] == marks[-1]:
                counts["11" if marks[-1] else "00"] += 1
                continue
            if not rec.base[i]:
                counts["outside_baseline"] += 1
                continue
            if not np.isfinite(rec.mark[i]):
                counts["unknown"] += 1
                continue
            tag = tags[a]
            start = tag.t[j-1]
            assert rec.t[i-4] <= start and start + 2 * MINUTE + lag == t
            own = (*motion, *flags)
            both = (*own, *other, *marks[:-2], abs(motion[0] - other[0]), lag/10)
            rows = (tag.row[j-1], tag.row[j], rec.row[i])
            out.append(Decision(a, b, rows, start, t, own, both, int(marks[-1]), int(rec.mark[i])))
            counts["scored"] += 1
    assert sum(counts.values()) == sum(len(tags[b].t) for b in names)
    print("screen", group, sum(counts.values()), dict(counts), "extra_A", extra)
    return out


def bounds(intervals):
    """Size, extreme total gains, number of solutions and mean total gain."""
    ends = []
    best = [(0, 0., 0., 1, 0.)]
    for start, end, gain in sorted(intervals, key=lambda x: x[1]):
        n, lo, hi, count, avg = best[bisect_right(ends, start)]
        take = (n+1, lo+gain, hi+gain, count, avg+gain)
        skip = best[-1]
        if take[0] == skip[0]:
            # Taking and skipping the last decision partition the solutions.
            total = count + skip[3]
            mean = (count / total) * take[4] + (skip[3] / total) * skip[4]
            best.append((n+1, min(skip[1], take[1]), max(skip[2], take[2]), total, mean))
        else:
            best.append(max(take, skip))
        ends.append(end)
    return best[-1]


def check_bounds():
    # Tied ends, touching edges, and a high-gain interval costing a decision.
    pool = [(0, 2, -2), (1, 2, 1), (2, 4, 3), (3, 5, -1), (0, 5, 80), (4, 6, 2)]
    for mask in range(1 << len(pool)):
        rows = [r for i, r in enumerate(pool) if mask >> i & 1]
        for n in range(len(rows), -1, -1):
            values = [sum(r[2] for r in subset) for subset in itertools.combinations(rows, n)
                      if all(a[1] <= b[0] for a, b in itertools.pairwise(subset))]
            if values:
                result = bounds(rows)
                assert result[:4] == (n, min(values), max(values), len(values))
                assert np.isclose(result[4], np.mean(values))
                break


def rotations(test, x, q, p, y, rng):
    blocks = defaultdict(list)
    for i, d in enumerate(test):
        blocks[d.a, d.b, d.t // (30*MINUTE)].append(i)
    shifted = np.empty((999, len(x)))
    mixed = 0
    for _, idx in sorted(blocks.items()):
        n = len(idx)
        offsets = rng.integers(n, size=(999, 1))
        shifted[:, idx] = x[idx][(np.arange(n) - offsets) % n]
        if len(set(x[idx])) > 1:
            mixed += n
    print("rotation blocks, decisions in mixed blocks", len(blocks), mixed)
    update = p + .5 * p * (1-p) * (shifted-q)
    return ((y-p)**2 - (y-update)**2).mean(axis=1)


def report(name, train, test, rng, details):
    def predict(features, target):
        return base.logistic(base.forecast(train, test, features, target))

    own = predict("own", "y")
    p, q = predict("both", "y"), predict("both", "x")
    x, y = (np.array([getattr(d, key) for d in test]) for key in ("x", "y"))
    step = p * (1-p) * (x-q)
    updated = p + .5 * step
    losses = (y - np.array([own, p, updated]))**2
    gain = losses[1] - losses[2]
    # Saving at weight w is linear*w - quadratic*w**2.
    linear, quadratic = 2*(y-p)*step, step**2
    assert np.allclose(gain, .5*linear - .25*quadratic)

    def disjoint(savings):
        return bounds((r.start, r.t + MINUTE, g) for r, g in zip(test, savings))

    n, lo, hi, count, avg = disjoint(gain)
    perfect = disjoint((x-p)**2 - (x-updated)**2)
    print("largest sets", name, count, "mean", avg/n, "perfect lower", perfect[1]/n)
    print("pair", name, "own context updated", *losses.mean(axis=1),
          "gain", gain.mean(), "better tied worse", sum(gain > 0), sum(gain == 0), sum(gain < 0))
    print("disjoint", name, n, lo/n, hi/n, "slope curvature", linear.mean(), quadratic.mean())

    prior = np.array([r.own[-5] for r in test], int)
    gap = np.array([not any(r.own[-4:]) for r in test])
    for b in ["all", *sorted({r.b for r in test})]:
        use = np.array([b == "all" or r.b == b for r in test])
        counts = []
        for flag in (1, 0):
            k = use & (x == flag)
            counts.append(f"{y[k].sum()}/{k.sum()}({prior[k].sum()})")
        quiet = use & gap
        print("recipient", name, b, "01 10 starts/n(prior)", *counts, "gain", gain[use].mean(),
              "gap n starts gain", quiet.sum(), y[quiet].sum(), gain[quiet].mean() if quiet.any() else "-")
    if details:
        for i, r in enumerate(test):
            lag = (r.t-r.start-2*MINUTE)/10
            print("row", name, r.a, *r.rows[:2], r.b, r.rows[2], lag, "01" if x[i] else "10",
                  y[i], prior[i], int(gap[i]), own[i], p[i], q[i], updated[i], gain[i])
    null = rotations(test, x, q, p, y, rng)
    return (len(y), len(set(x)) == len(set(y)) == 2, losses.mean(axis=1), linear.mean(),
            quadratic.mean(), lo/n, hi/n, avg/n, null)


def summarize(results):
    size, mixed, scores, linear, quadratic, low, high, avg, null = zip(*results.values())
    own, context, updated = np.mean(scores, axis=0)
    gains = np.array([c-u for _, c, u in scores])
    k = len(gains)
    boot = np.mean(list(itertools.product(gains, repeat=k)), axis=1)
    omissions = (gains.sum()-gains)/(k-1)
    exceed = sum(np.mean(null, axis=0) >= gains.mean()-1e-14)
    a, b = np.mean(linear), np.mean(quadratic)
    w = np.clip(a/(2*b), 0, 1) if b else 0
    print("equal", sum(size), "mixed", sum(mixed), "own context updated", own, context, updated)
    print("saved vs own context", own-updated, gains.mean(), "rotations >= observed", exceed)
    print("omissions", omissions, "bootstrap", np.quantile(boot, [.025, .975]))
    print("disjoint range", np.mean(low), np.mean(high), "mean", np.mean(avg))
    print("hindsight slope curvature weight ceiling", a, b, w, a*w-b*w*w)
    if "241" in results:
        if sum(size) < 200 or min(size) < 20 or sum(mixed) < 3:
            print("INCONCLUSIVE")
        elif (min(context, own)-updated >= .001 and sum(gains > 0) >= 3
              and gains[list(results).index("241")] > 0 and min(omissions) > 0
              and exceed < 50 and np.mean(low) > 0):
            print("CANDIDATE")
        else:
            print("RETIRE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dev", action="store_true", help="read and score only the earlier archive")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    check_bounds()
    tags = base.read(args.folder, args.dev)
    groups = base.EARLY if args.dev else base.EARLY | base.LATE
    data = {g: decisions(tags, g, names) for g, names in groups.items()}
    if args.details:
        print("fields group A A1 A2 B Btarget lag order y prior gap own context q updated saved")
    for phase in [base.EARLY] if args.dev else [base.EARLY, base.LATE]:
        rng = np.random.default_rng(701)
        scores = {}
        for g in phase:
            train = [r for key in base.EARLY if key != g for r in data[key]]
            scores[g] = report(g, train, data[g], rng, args.details)
        summarize(scores)


if __name__ == "__main__":
    main()
