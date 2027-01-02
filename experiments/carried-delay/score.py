"""Costs, false alarms and uncertainty for the carried-delay experiment, plan.md."""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trains import KINDS, METHODS, POSITIONS, calibrate, change, collect, costs  # noqa: E402

# Rows in this table are frozen after running --dev. Held panels never read development records.
CUT = [
    [0.065691531, 0.093219399, 0.05134255, 0.143993093],
    [0.222026849, 0.101244459, 0.050726216, 0.145768011],
    [0.047101277, 0.096029281, 0.053132107, 0.145076737],
    [0.028251388, 0.014627007, 0.006778126, 0.060742288],
]


def calls(blocks, limit, size):
    """Counts per setting, detector and outcome. Last column is a step called at the wrong index."""
    counts = np.zeros((4, 4, 6), dtype=np.int64)
    for q, kind in enumerate(KINDS):
        for j in range(1, 9):
            if kind != "untouched" or j == 1:
                loss = costs(change(blocks, j, kind, size))
                best = loss.argmin(axis=2) + 1
                alarm = loss.min(axis=2) < limit[-1]
            if j in POSITIONS:
                row = POSITIONS.index(j)
                counts[row, :, q] += (loss[:, :, j-1] < limit[row]).sum(axis=0)
            if kind == "step":
                counts[-1, :, q] += (alarm & (best == j)).sum(axis=0)
                counts[-1, :, -1] += (alarm & (best != j)).sum(axis=0)
            else:
                counts[-1, :, q] += alarm.sum(axis=0)
    return counts


def natural(g):
    """Each row was selected before the late mark, never by its following gap."""
    x, y = (g[:, 5:] / np.median(g[:, :5], axis=1)[:, None]).T
    pred = np.stack([2-x, np.ones_like(x), x, (1+x)/2], axis=1)
    loss = np.minimum(np.abs(pred - y[:, None]), 1.)
    continued = (y >= .5) & (y <= 1.5)
    for subset in ((x >= 1.15) & (x <= 1.35), (x >= .975) & (x <= 1.025)):
        both = subset & continued
        numbers = [int(subset.sum()), int(both.sum())]
        def avg(mask):
            return loss[mask].mean(axis=0) if mask.any() else np.full(4, np.nan)
        yield numbers, np.r_[1-both.sum()/subset.sum() if subset.any() else np.nan,
                             avg(subset), avg(both)]


def net(rates):
    return rates[..., 0] - rates[..., 1:5].max(axis=-1)


def difference(rates):
    v = net(rates)
    return v[..., 3] - v[..., :3].max(axis=-1)


def verdict(rows, panel):
    rates = rows.mean(axis=0)
    lead = difference(rates)
    meets = rates[3, 0] >= .50 and rates[3, 1:5].max() <= .15 and lead >= .10
    print("pair advantage", round(float(lead), 7))
    if panel == "transfer":
        n = len(rows)
        index = np.random.default_rng(406).integers(n, size=(9999, n))
        low, high = np.quantile(difference(rows[index].mean(axis=1)), [.025, .975])
        omit = difference((rows.sum(axis=0) - rows)/(n-1))
        print("95% bootstrap", round(low, 7), round(high, 7))
        print("omit year", *np.round(omit, 7))
        meets = meets and low > 0 and omit.min() > 0
    print(panel, "passes", bool(meets))


def benchmark(groups, panel, limit, full, size):
    print("benchmark", panel, "all-complete" if full else "steady", "size", size, flush=True)
    results = []
    for label, (g, stable, _) in groups.items():
        blocks = g if full else g[stable]
        n = len(blocks)
        tally = sum(calls(blocks[i:i+5000], limit, size) for i in range(0, n, 5000))
        rates = tally / (n * np.array([1, 1, 1, 8])[:, None, None])
        if size == .25 and not full:
            print(label, "known 4", n, "pair counts", *tally[0, 3],
                  "all scores", *np.round(net(rates[0]), 6), flush=True)
        results.append(rates)
    rates = np.stack(results)
    print("position rule hit untouched mark slower missing wrong-index score")
    for k, r in zip(POSITIONS, rates.mean(axis=0)):
        for method, values in zip(METHODS, r):
            print(k or "scan", method, *np.round(values, 6), round(net(values), 6))
    if size == .25 and not full and panel != "dev":
        verdict(rates[:, 0], panel)


def describe(groups):
    print("natural: n, continuing, outside fraction then errors for mark, step, slower, half",
          "in all and in continuing")
    for i, category in enumerate(("late", "near")):
        agg, numbers = [], []
        for label, (_, _, g) in groups.items():
            count, row = list(natural(g))[i]
            agg.append(row)
            numbers.append(count)
            print(category, label, *count, *np.round(row, 6))
        print(category, "overall", *np.sum(numbers, axis=0), *np.round(np.nanmean(agg, axis=0), 7))


def horizons(groups):
    """Secondary natural timing check fixed after development. No intervention or fitted threshold."""
    for restrict in (False, True):
        averages = []
        total = 0
        for label, (all_g, ok, _) in groups.items():
            g = all_g[ok] if restrict else all_g
            m = np.median(g[:, :5], axis=1)
            x = g[:, 5] / m
            take = (x >= 1.15) & (x <= 1.35)
            later = g[take][:, [6, 7, 8, 12]] / m[take, None]
            change = np.minimum(1, np.abs(later - 1)) - np.minimum(1, np.abs(later - x[take, None]))
            if len(change):
                gain = change.mean(axis=0)
                print("timing", "steady" if restrict else "complete", label, len(change), *np.round(gain, 7))
                if len(change) >= 20:
                    total += len(change)
                    averages.append(gain)
        n = len(averages)
        if not n:
            continue
        means = np.mean(averages, axis=0)
        print("gap2/3/4/8", "steady" if restrict else "complete", n, total,
              *np.round(means, 7), "drop", round(means[0]-means[3], 7))
        if not restrict and n >= 8:
            pick = np.random.default_rng(406).integers(n, size=(9999, n))
            boot = np.array(averages)[pick].mean(axis=1)
            print("gap2 and drop 95%", np.quantile([boot[:, 0], boot[:, 0]-boot[:, 3]], [.025, .975], axis=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    mode = ap.add_mutually_exclusive_group(required=True)
    for key in ("dev", "transfer", "outside"):
        mode.add_argument("--"+key, dest="panel", action="store_const", const=key)
    ap.add_argument("--views", action="store_true", help="also print per-tag or per-dive totals")
    ap.add_argument("--primary", action="store_true", help="omit broader and off-size diagnostics")
    args = ap.parse_args()
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    print("counts: group views raw unique eligible-history selected >=2 >=10 steady")
    groups = collect(args.folder, args.panel, args.views)
    if args.panel == "dev":
        limit = calibrate(groups)
        print("limits", limit.tolist())
        if CUT is not None:
            np.testing.assert_array_equal(limit, CUT)
    else:
        if CUT is None:
            sys.exit("No locked thresholds")
        limit = np.array(CUT)
        groups = {k: v for k, v in groups.items() if v[1].sum() >= 100}
        if len(groups) < (8 if args.panel == "transfer" else 1):
            sys.exit("Insufficient groups")
    describe(groups)
    horizons(groups)
    benchmark(groups, args.panel, limit, False, .25)
    if not args.primary:
        for size in (.15, .35):
            benchmark(groups, args.panel, limit, False, size)
        benchmark(groups, args.panel, limit, True, .25)


if __name__ == "__main__":
    main()
