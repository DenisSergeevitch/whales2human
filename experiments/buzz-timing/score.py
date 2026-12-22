"""T-1006. Forecast the first minus second buzz-start flag on a second tag."""

import argparse
import importlib
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# Reuse T-368's verified input reader, five-bin history and logistic ridge.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
prior = importlib.import_module("buzz-direction.score")
MIN = prior.MIN  # clocks in tenths of a second
WEIGHT = .10
DRAWS = 999


@dataclass
class Window:
    a: str
    b: str
    ra: int
    rb: int
    rb2: int
    t: int
    own: tuple
    both: tuple
    x: int
    outcome: str
    active: float

    @property
    def y(self):
        return int(self.outcome[0]) - int(self.outcome[1])


def windows(tags, group, names, phase=0):
    rows, counts = [], Counter()
    extras = unknown = 0
    for b in names:
        rec = tags[b]
        unknown += np.isnan(rec.mark).sum()
        for i in range(phase, len(rec.t), 2):
            t = rec.t[i]
            history = prior.history(rec, i)
            if history is None:
                counts["B history"] += 1
                continue
            motion, marks = history
            if motion[0] < 20:
                counts["shallow"] += 1
                continue
            choices = []
            for a in names:
                if a == b:
                    continue
                tag = tags[a]
                j = tag.before(t, 300)
                if j < 0 or not 300 <= (lag := t - tag.t[j] - MIN) < 900:
                    continue
                h = prior.history(tag, j + 1)
                if h is not None:
                    choices.append((lag, a, int(tag.row[j]), *h))
            if not choices:
                counts["A coverage"] += 1
                continue
            extras += len(choices) - 1
            lag, a, ra, other, flags = min(choices)
            own = (*motion, *marks)
            both = (*own, *other, *flags[:-1], abs(motion[0] - other[0]), lag / 10)
            # Check follow-up only after choosing the caller and building predictors.
            if i + 1 >= len(rec.t) or not rec.base[i:i+2].all():
                counts["B edge/mask"] += 1
                continue
            if not np.isfinite(rec.mark[i:i+2]).all():
                counts["B unknown"] += 1
                continue
            outcome = "".join(str(int(v)) for v in rec.mark[i:i+2])
            rows.append(Window(a, b, ra, int(rec.row[i]), int(rec.row[i+1]), t,
                               own, both, int(flags[-1]), outcome, rec.active[i-3:i].sum()))
            counts["scored"] += 1
    n = sum(len(tags[b].t) for b in names)
    assert sum(counts.values()) == sum(len(tags[b].t[phase::2]) for b in names)
    assert len({(d.b, row) for d in rows for row in (d.rb, d.rb2)}) == 2 * len(rows)
    print("screen", group, phase, "minutes/unknown/grid", n, unknown, sum(counts.values()),
          dict(counts), "extra A", extras, "distinct A", len({(d.a, d.ra) for d in rows}))
    return rows


def ridge(train, test, field):
    x = np.array([getattr(d, field) for d in train])
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1.
    z = (x - center) / sd
    y = np.array([d.y for d in train])
    w = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return y.mean() + ((np.array([getattr(d, field) for d in test]) - center) / sd) @ w


def rotations(rows, residual, error, rng):
    # Independent random cyclic offsets, including identity, within contiguous runs.
    shifted = np.empty((DRAWS, len(rows)))
    runs = []
    for i, d in enumerate(rows):
        if not i or (d.a, d.b, d.t - 2*MIN) != (prev.a, prev.b, prev.t):
            runs.append([])
        runs[-1].append(i)
        prev = d
    for idx in runs:
        n = len(idx)
        offset = rng.integers(n, size=(DRAWS, 1))
        shifted[:, idx] = residual[idx][(np.arange(n) - offset) % n]
    null = (error**2 - (error - WEIGHT * shifted)**2).mean(axis=1)
    return null, len(runs), sum(len(run) == 1 for run in runs)


def evaluate(group, train, primary, other, rng, details):
    test = primary + other  # both grids use exactly the same primary training windows
    cut = len(primary)
    y = np.array([d.y for d in test])
    x = np.array([d.x for d in test])
    own = ridge(train, test, "own")
    context = ridge(train, test, "both")
    q = prior.logistic(prior.forecast(train, test, "both", "x"))
    r = x - q
    updated = context + WEIGHT * r
    losses = np.array([y**2, (y-own)**2, (y-context)**2, (y-updated)**2])
    gain = losses[2] - losses[3]
    if details:
        for i, d in enumerate(test):
            print("row", group, int(i >= cut), d.a, d.ra, d.b, d.rb, d.rb2, d.both[-1],
                  d.x, d.outcome, *(f"{v[i]:.12f}" for v in (own, context, q, updated, gain)))
    g, y, x, r = (v[:cut] for v in (gain, y, x, r))
    error = y - context[:cut]
    scores = losses[:, :cut].mean(axis=1)
    print("score", group, cut, "zero/B/both/update", *(f"{v:.8f}" for v in scores),
          "gain", f"{g.mean():+.8f}", "better/tie/worse", (g > 0).sum(), (g == 0).sum(), (g < 0).sum())
    for cue in [0, 1]:
        freq = Counter(d.outcome for d in primary if d.x == cue)
        print("outcomes", group, cue, "00/01/10/11", *(freq[k] for k in ("00", "01", "10", "11")))
    direction = defaultdict(list)
    for i, d in enumerate(primary):
        direction[d.a, d.b].append(i)
    for (a, b), idx in direction.items():
        print("direction", group, a, b, "n/lag/gain", len(idx), primary[idx[0]].both[-1],
              f"{g[idx].mean():+.8f}")
    quiet = np.array([not any(d.own[-3:]) for d in primary])
    time = np.array([d.active for d in primary])
    no_start = g[quiet].mean() if quiet.any() else np.nan
    print("no prior start", group, quiet.sum(), "buzz time positive/unknown",
          (time[quiet] > 0).sum(), np.isnan(time[quiet]).sum(), "gain", no_start)
    block = np.array([d.t // (10*MIN) for d in primary])
    deleted = [g[block != k].mean() for k in np.unique(block)]
    null, runs, fixed = rotations(primary, r, error, rng)
    linear, quadratic = 2*np.mean(error*r), np.mean(r*r)
    flat_linear = 2*np.mean(y*r)
    print("zero update", group, "gain", WEIGHT*flat_linear - WEIGHT**2*quadratic)
    odd = gain[cut:].mean()
    print("control", group, "odd", len(other), odd, "runs/singletons", runs, fixed,
          "linear/quadratic", linear, quadratic)
    enough = np.ptp(x) == 1 and set(y) >= {-1, 1}
    return scores, [cut, np.count_nonzero(y), enough], [odd, no_start, linear, quadratic, flat_linear], deleted, null


def summarize(results, dev):
    scores, counts, checks, deleted, null = zip(*results)
    k = len(results)
    zero, own, base, cue = np.mean(scores, axis=0)
    gains = np.array([v[2]-v[3] for v in scores])
    mean = gains.mean()
    n, mixed, usable = np.sum(counts, axis=0)
    odd, no_start, linear, quadratic, flat_linear = np.mean(checks, axis=0)
    flat_best = max(0., flat_linear)/(2*quadratic)
    print("zero diagnostic", "gain", WEIGHT*flat_linear - WEIGHT**2*quadratic,
          "best/gain", flat_best, flat_best**2*quadratic)
    best = max(0., linear) / (2 * quadratic)
    omit = (gains.sum() - gains)/(k-1)
    boot = np.mean(list(itertools.product(gains, repeat=k)), axis=1)
    blocks = [mean + (v-gains[i])/k for i, vals in enumerate(deleted) for v in vals]
    control = np.mean(null, axis=0)
    exceed = np.sum(control >= mean - 1e-14)
    print("equal groups", n, mixed, usable, "zero/B/both/update", zero, own, base, cue, "gain", mean)
    print("omit", omit, "bootstrap", len(boot), np.quantile(boot, [.025, .975]),
          "blocks", len(blocks), min(blocks), max(blocks))
    print("weight", linear, quadratic, "best/gain/relative", best, best**2*quadratic, best**2*quadratic/base)
    print("shifts", exceed, "of", DRAWS, "mean", control.mean(), "odd", odd, "no prior start", no_start)
    if dev:
        return
    if n < 200 or mixed < 40 or usable < 3:
        print("INCONCLUSIVE (support)")
    elif mean <= 0 or (gains > 0).sum() < 3:
        print("RETIRE")
    elif (mean >= .01*base and cue < min(zero, own) and gains[0] > 0
          and omit.min() > 0 and exceed <= .05*DRAWS and odd > 0):
        print("CANDIDATE")
    else:
        print("INCONCLUSIVE (controls)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dev", action="store_true", help="leave out one earlier group at a time")
    parser.add_argument("--details", action="store_true", help="print all forecasts and gains")
    args = parser.parse_args()
    tags = prior.read(args.folder, args.dev)
    groups = prior.EARLY if args.dev else prior.EARLY | prior.LATE
    primary = {g: windows(tags, g, names) for g, names in groups.items()}
    if args.details:
        print("fields group phase A Arow B Brow Brow2 lag cue outcome own context q updated saved")
    rng = np.random.default_rng(1006)
    results = []
    for g, names in (prior.EARLY if args.dev else prior.LATE).items():
        train = [d for key in prior.EARLY if key != g for d in primary[key]]
        odd = windows(tags, g, names, 1)
        results.append(evaluate(g, train, primary[g], odd, rng, args.details))
    summarize(results, args.dev)


if __name__ == "__main__":
    main()
