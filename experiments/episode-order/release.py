"""Recompute both pairs of rank distributions after releasing the endpoint codes."""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import product, permutations
import math
import os
from pathlib import Path
import statistics
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
from scipy.stats import rankdata
import order as core

DRAWS = 32768


def partition(day, by_count):
    bins = defaultdict(list)
    for i, x in enumerate(day.slots):
        if all(y is None for y in day.signatures[i]):
            continue
        key = (x.rec, x.bout, x.role, day.categories[i])
        if by_count:
            key += (x.clicks,)
        bins[key].append(i)
    parts = []

    def criterion(i):
        t = day.slots[i].time
        next_t = day.after[i]
        return math.inf if next_t is None else next_t-t, t, day.slots[i].line

    for members in bins.values():
        parts.extend(day.divide(sorted(members, key=criterion)))
    return sorted(parts, key=lambda group: min(day.slots[i].line for i in group))


def direct(day, arrangement):
    """Reconstruct the contacts after the move. Use the standard library tie scorer."""
    edges, pairs = [], [[], []]
    for i, next_t in enumerate(day.after):
        if next_t is None:
            continue
        src = day.slots[arrangement[i]]
        dest = day.slots[arrangement[i + 1]]
        clock_gap = next_t - (day.slots[i].time + src.length)
        if 0 < clock_gap <= 5 and min(src.clicks, dest.clicks) >= 3:
            label = int(day.slots[i].role != day.slots[i + 1].role)
            edges.append((i, i + 1, label))
            pairs[label].append((src.value, dest.value))
    assert edges == day.edges
    try:
        same, cross = [statistics.correlation(*zip(*v), method="ranked") for v in pairs]
    except statistics.StatisticsError:
        return math.nan
    return same - cross


def differences(day, assignments):
    """Carry one moved value across both endpoint lists. Rebuild all midranks."""
    values = np.array([s.value if s.value is not None else np.nan for s in day.slots])
    out = np.zeros(len(assignments))
    for k in (0, 1):
        ids = np.array([(i, j) for i, j, group in day.edges if group == k]).T
        for start in range(0, len(out), 256):
            section = slice(start, start + 256)
            source = assignments[section]
            a, b = [rankdata(values[source[:, slots]], axis=1) for slots in ids]
            a -= (a.shape[1] + 1.) / 2
            b -= (b.shape[1] + 1.) / 2
            norm = np.sqrt(np.sum(a*a, axis=1) * np.sum(b*b, axis=1))
            with np.errstate(divide='ignore', invalid='ignore'):
                out[section] += (1-2*k) * np.sum(a*b, axis=1) / norm
    return out


def draw(day, subsets, rng):
    n = len(day.slots)
    assert n < 65536
    assignment = np.tile(np.arange(n, dtype=np.uint16), (DRAWS, 1))
    for ids in subsets:
        if len(ids) > 1:
            block = np.tile(np.array(ids, dtype=np.uint16), (DRAWS, 1))
            assignment[:, ids] = rng.permuted(block, axis=1)
    simulated = differences(day, assignment)
    check = direct(day, assignment[0])
    assert np.isclose(check, simulated[0], rtol=0., atol=1e-12, equal_nan=True)
    return simulated


def toy():
    roles = "AAABBAAB"
    slots = [core.Mark(i, "mock", "one", role, float(i), .16 + .02*i, 4)
             for i, role in enumerate(roles)]
    day = core.Day(slots, [x.time for x in slots[1:]] + [None], required=2)
    parts = partition(day, False)
    values = []
    for orders in product(*(permutations(ids) for ids in parts)):
        perm = list(range(len(slots)))
        for src, dest in zip(parts, orders):
            for i, j in zip(src, dest):
                perm[i] = j
        values.append(direct(day, perm))
    exact = statistics.mean(values)
    fixed = core.moments(day, day.partition("role")).expected
    mc = draw(day, parts, np.random.default_rng(2026)).mean()
    width = math.sqrt(8 * math.log(40) / DRAWS)
    assert abs(exact - fixed) > 1e-6 and abs(exact - mc) <= width
    print("toy orders", len(values), f"fixed {fixed:.7f} exact {exact:.7f} simulated {mc:.7f}")


def run(days, by_count):
    rng = np.random.default_rng(4233 + int(by_count))
    touched, total, series, observed = 0, 0, [], []
    for day in days:
        parts = partition(day, by_count)
        movable = {i for ids in parts if len({day.slots[j].value for j in ids}) > 1 for i in ids}
        touched += sum(i in movable or j in movable for i, j, _ in day.edges)
        total += len(day.edges)
        observed.append(day.observed)
        series.append(draw(day, parts, rng))
    values = np.array(series)
    use = np.isfinite(values).all(axis=0)
    n = int(use.sum())
    print("with counts" if by_count else "within role", f"touched {touched}/{total} complete {n}/{DRAWS}")
    print("per-day finite draws and conditional mean, sorted by mean")
    day_means = [(np.isfinite(row).sum(), np.nanmean(row)) for row in values]
    print(" ".join(f"{size}/{mean:.5f}" for size, mean in sorted(day_means, key=lambda x:x[1])))
    if n < 2:
        print("unresolved")
        return
    statistic = values[:, use].mean(axis=0)
    mean, sd = statistic.mean(), statistic.std(ddof=1)
    tail = int(np.sum(statistic >= np.mean(observed) - 1e-12))
    delta = np.array(observed) - values[:, use].mean(axis=1)
    loo = (delta.sum() - delta)/(len(delta) - 1)
    width = math.sqrt(8 * math.log(40) / n)
    print(f"E {mean:.7f} residual {delta.mean():.7f} SD {sd:.7f} MCSE {sd/math.sqrt(n):.7f}")
    print(f"at or above {tail}/{n} = {tail/n:.7f} deletion range {loo.min():.7f} {loo.max():.7f}")
    print(f"half-width {width:.7f} residual bounds {delta.mean()-width:.7f} {delta.mean()+width:.7f}")
    support = n >= .90*DRAWS and 5*touched >= total
    if not by_count:
        print("retains", support and delta.mean() + width <= .10,
              "counters", support and delta.mean() - width > .10)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, nargs="?")
    args = cli.parse_args()
    toy()
    if args.input:
        selection = core.all_views(core.read(args.input, core.SOURCE))
        choose = core.preferred(selection)
        days = [core.Day(*core.list_slots(selection[d][choose[d]])) for d in sorted(choose)]
        assert len(days) == 14 and all(d.valid for d in days)
        run(days, False)
        run(days, True)
