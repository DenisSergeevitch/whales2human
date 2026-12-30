"""Direct enumeration on artificial graphs and an independent endpoint calculation."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
import hashlib
from itertools import permutations, product
import math
from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))
import order as core


def toy():
    seen = []
    for roles in ("AAAAAABBBABA", "AABBAABBAABB", "ABAABBAAAAB"):
        xs = [core.Mark(i, "mock", "one", role, float(i), .28 + .02*(i % 5),
                        4 + (i % 2)) for i, role in enumerate(roles)]
        t = [m.time for m in xs[1:]] + [None]
        graph = core.Day(xs, t, required=2)
        assert graph.valid
        for model in core.MODELS:
            blocks = graph.partition(model)
            analytic = core.moments(graph, blocks)
            vals = []
            for draws in product(*(permutations(part) for part in blocks)):
                source = list(range(len(xs)))
                for ids, selected in zip(blocks, draws):
                    for i, j in zip(ids, selected):
                        source[i] = j
                vals.append(graph.score(source))
            assert abs(np.mean(vals) - analytic.expected) < 1e-12
            assert abs(np.var(vals) - analytic.variance) < 1e-12
            seen.append((len(vals), analytic.variance))
    assert max(x[1] for x in seen) > 0
    print("synthetic graphs and models", len(seen), "enumerated orders", sum(x[0] for x in seen),
          "means and variances verified")


def table(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != core.SOURCE:
        raise ValueError("Check S19A source digest")
    dates = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        headers = next(reader)
        select = [headers.index(col) for col in ("Date", "Tag", "REC", "Bout",
                                                  "Whale", "TsTo", "Duration", "nClicks")]
        for line, row in enumerate(reader, 2):
            day, tag, rec, bout, role, time, length, count = [row[j].strip() for j in select]
            day = day.replace("מרץ", "03").replace("מאי", "05")
            if day and tag:
                dates[day][tag].append((rec, bout, time, line, role, length, count))
    return dates


def build(records):
    sequence = []
    for rec, bout, time, line, role, length, count in records:
        try:
            t, d = float(time), float(length)
        except ValueError:
            continue
        if not (rec and bout and role and d > 0 and math.isfinite(t+d)):
            continue
        try:
            n = round(float(count))
        except (ValueError, OverflowError):
            n = 0
        sequence.append((rec, bout, t, line, role, d, n))
    sequence.sort()
    size = len(sequence)
    rec, bout, onset, line, role, length, count = map(np.array, zip(*sequence))
    valid = np.r_[(rec[1:] == rec[:-1]) & (bout[1:] == bout[:-1]), False]
    next_time = np.where(valid, np.roll(onset, -1), np.inf)
    gap = next_time - (onset + length)
    category = np.select([~valid, gap <= 0, gap > 5], [0, 1, 3], 2)
    left = np.flatnonzero((category == 2) & (count >= 3) & (np.roll(count, -1) >= 3))
    right = left + 1
    same = role[left] == role[right]
    if min(same.sum(), (~same).sum()) < 6:
        return
    value = length / np.maximum(count - 1, 1)
    incoming, outgoing = np.full(size, -1), np.full(size, -1)
    outgoing[left], incoming[right] = same, same
    rank = np.zeros((2, size))
    scale = np.empty(len(left))
    for select, sign in ((same, 1), (~same, -1)):
        norm = 1.
        for axis, ids in enumerate((left[select], right[select])):
            z = rankdata(value[ids])
            z -= z.mean()
            if np.ptp(z) == 0:
                return
            rank[axis, ids] = z
            norm *= np.linalg.norm(z)
        scale[select] = sign / norm
    obs = np.sum(rank[0, left]*rank[1, right]*scale)

    def partition(mode):
        groups = defaultdict(list)
        for i in np.flatnonzero((incoming >= 0) | (outgoing >= 0)):
            label = (rec[i], incoming[i], outgoing[i])
            if mode != 'geometry':
                label += (bout[i],)
            if mode not in ('geometry', 'bout'):
                label += (role[i],)
            if mode == 'count':
                label += (count[i],)
            if mode != 'fixed':
                label += (category[i],)
            groups[label].append(i)
        final = []
        for v in groups.values():
            if mode == 'fixed':
                final.append(np.array(v))
                continue
            order = np.lexsort((line[v], onset[v], next_time[v] - onset[v]))
            pending = [np.array(v)[order]]
            while pending:
                block = pending.pop()
                gaps = next_time[block, None] - (onset[block, None] + length[block])
                codes = np.select([~valid[block, None], gaps <= 0, gaps > 5], [0, 1, 3], 2)
                if np.all(codes == category[block, None]):
                    final.append(block)
                else:
                    m = len(block) // 2
                    pending.extend([block[m:], block[:m]])
        final.sort(key=lambda x: min(line[x]))
        return final

    def check(mode, rng, draws):
        blocks = partition(mode)
        means = np.zeros_like(rank)
        correction = np.zeros(size)
        which = np.full(size, -1)
        for j, ids in enumerate(blocks):
            vals = rank[:, ids]
            mu = vals.mean(axis=1)
            means[:, ids] = mu[:, None]
            which[ids] = j
            if len(ids) > 1:
                correction[ids] = np.mean((vals[0] - mu[0]) * (vals[1] - mu[1])) / (len(ids)-1)
        products = means[0, left] * means[1, right]
        shared = which[left] == which[right]
        products[shared] -= correction[left[shared]]
        residual = obs - np.sum(scale * products)
        if draws:
            original = np.arange(size)
            indices = np.tile(original, (draws, 1))
            for ids in blocks:
                if len(ids) > 1:
                    indices[:, ids] = rng.permuted(indices[:, ids], axis=1)
            newgaps = next_time - (onset + length[indices])
            if mode != "fixed":
                codes = np.select([~valid, newgaps <= 0, newgaps > 5], [0, 1, 3], 2)
                assert np.all(codes == category)
            for pick in (same, ~same):
                for axis, slots in enumerate((left[pick], right[pick])):
                    actual = rankdata(value[indices[:, slots]], axis=1)
                    assert np.all(actual - (len(slots) + 1) / 2 == rank[axis, indices[:, slots]])
        return obs, residual

    return check


def verify(path):
    rng = np.random.default_rng(4170)
    dates = table(path)
    chosen = []
    alternatives = []
    for day, tags in sorted(dates.items()):
        best = min(tags, key=lambda tag: (-len(tags[tag]), tag))
        options = []
        for tag in sorted(tags):
            fn = build(tags[tag])
            if tag == best:
                chosen.append(fn)
            options.append(None if fn is None else fn("role", None, 0))
        alternatives.append(options)
    for mode in core.MODELS:
        vals = [run(mode, rng, 0 if mode == 'fixed' else 100) for run in chosen if run]
        obs, rest = np.mean(vals, axis=0)
        print(mode, "D", f"{obs:.7f}", "E", f"{obs-rest:.7f}", "residual", f"{rest:.7f}")
    print("eligibility and rank tests", len(chosen) * 400)
    same_days, fewer = [], []
    for scenario in product(*alternatives):
        panel = [x for x in scenario if x is not None]
        if len(panel) == len(dates):
            same_days.append(np.mean(panel, axis=0))
        if len(panel) >= 6:
            fewer.append(np.mean(panel, axis=0)[1])
    print("complete-view assignments", len(same_days))
    print("D range", *(f"{v:.7f}" for v in np.percentile(np.array(same_days)[:, 0], [0, 100])))
    print("residual range", *(f"{v:.7f}" for v in np.percentile(np.array(same_days)[:, 1], [0, 100])))
    print("including lost days", len(fewer), f"{min(fewer):.7f}", f"{max(fewer):.7f}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, nargs="?")
    args = cli.parse_args()
    toy()
    if args.input:
        verify(args.input)
