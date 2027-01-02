"""Audit T-368 placement on each T-2964 reading. Inputs stay outside the tree."""
import argparse
import sys
from copy import deepcopy
from dataclasses import replace
from itertools import groupby
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "buzz-direction"), str(ROOT / "buzz-marks")]
import check
import plots
import score


def readings(folder):
    tags = score.read(folder, False)  # checks both original hashes
    other = check.records(folder)
    yield "original", tags, other
    table = plots.tables(folder / score.FILES[1][0], folder / score.FILES[0][0])
    pages = plots.Plots(folder / "pages.npz", table)
    for mode in ("filled", "dropped"):
        changed, repeat = deepcopy(tags), deepcopy(other)
        for tag, count in (("244a", 140), ("255b", 117)):
            key = "sw19_" + tag
            t = table[key][0]
            np.testing.assert_array_equal(np.rint(t * 10), changed[tag].t)
            np.testing.assert_array_equal(t, repeat[tag].t)
            mask = pages.lost(key)
            assert mask.sum() == count
            if mode == "filled":
                changed[tag].mark[mask] = repeat[tag].x[mask] = 1
            else:
                omit = plots.hit_dives(pages, key)
                changed[tag].base[omit] = repeat[tag].u[omit] = False
        yield mode, changed, repeat


def cutoff(tags, row):
    b, a = tags[row.b], tags[row.a]
    i = np.searchsorted(b.t, row.t)
    j = a.before(row.t, 300) + 1

    def flipped(tag, edge):
        flags = tag.mark.copy()
        future = flags[edge:]
        np.subtract(1, future, out=future, where=np.isfinite(future))
        return score.history(replace(tag, mark=flags), edge)

    own, past = flipped(b, i)
    motion, flags = flipped(a, j)
    lag = (row.t - a.t[j]) / 10
    assert row.own == (*own, *past[:2]) and not past[-3:].any()
    assert row.both == (*row.own, *motion, *flags[:-1], abs(own[0] - motion[0]), lag)
    assert flags[-3:-1].any() and row.x == flags[-1]


def recount(cases, records):
    """Separate A-first enumeration and ridge fit, no circular shifts."""
    train = [r for r in records.values() if r.group < 3]
    rows = [records[d.rb] for d in cases]
    assert len(rows) == sum(r.b in score.LATE[cases[0].group] for r in records.values())
    for r, d in zip(rows, cases):
        assert (r.a, r.b, r.x, r.y, r.rank[0]) == (d.a, d.b, d.x, d.y, d.lag)
    p = check.fit(train, rows, "both", "y")
    q = check.fit(train, rows, "both", "x")
    y = np.array([r.y for r in rows])
    g0, g1 = [check.gains(p, y, (v-q)*np.log(1.5))[1] for v in (0, 1)]
    # Connected components by recipient minute index, regardless of record order.
    lookup = {(r.b, r.i): k for k, r in enumerate(rows)}
    expected = np.empty(len(rows))
    for (b, i) in lookup:
        if (b, i-1) in lookup:
            continue
        idx = []
        while (b, i) in lookup:
            idx.append(lookup[b, i])
            i += 1
        fraction = sum(rows[k].x for k in idx) / len(idx)
        expected[idx] = fraction*g1[idx] + (1-fraction)*g0[idx]
    return np.where([r.x for r in rows], g1, g0), expected


def placement(train, cases, tags, records):
    for d in cases:
        cutoff(tags, d)
    l = score.forecast(train, cases, "both", "y")
    q = score.logistic(score.forecast(train, cases, "both", "x"))
    x = np.array([d.x for d in cases])
    y = np.array([d.y for d in cases])
    gain = score.loss(y, l) - score.loss(y, l + score.BETA*(x-q))
    moved, residual = np.empty_like(l), np.empty_like(l)
    runs, mixed, returns = 0, 0, 0
    examples = []

    # Within each ordered pair, t minus row number is constant for adjacent minutes.
    def key(k):
        return cases[k].b, cases[k].t - score.MIN*k

    for _, indices in groupby(range(len(cases)), key):
        ix = list(indices)
        runs += 1
        assert not y[ix[:-1]].any()
        if np.ptp(x[ix]):
            mixed += 1
            returns += y[ix[-1]]
        orders = np.array([np.roll(ix, offset) for offset in range(len(ix))])
        for dest, delta in ((moved, x[orders] - q[ix]), (residual, (x-q)[orders])):
            dest[ix] = score.loss(y[ix], l[ix]) - score.loss(y[ix], l[ix] + score.BETA*delta).mean(0)
        if np.ptp(x[ix]):
            examples.append(((gain[ix]-moved[ix]).sum()/len(cases), cases[ix[0]].b,
                             [int(cases[k].rb) for k in ix], x[ix].tolist(), y[ix].tolist()))
    actual, expected = recount(cases, records)
    diff = np.max(np.abs(np.array([actual, expected]) - [gain, moved]))
    assert diff < 1e-9
    print("runs/mixed/returns", runs, mixed, returns, "max recount error", diff)
    if examples:
        print("extremes (pair contribution, B, rows, x, y)", min(examples), max(examples))
    values = np.array([gain, moved, gain-moved, gain-residual]).mean(1)
    print("pair", cases[0].group, "G R placement residual-placement", values)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true", help="print T-368 rows including misses")
    args = parser.parse_args()
    for mode, tags, other in readings(args.folder):
        print("reading", mode)
        records = check.build(other)
        train = [r for g, names in score.EARLY.items() for r in score.trials(tags, g, names)]
        assert len(train) == sum(r.group < 3 for r in records.values()) == 494
        rng = np.random.default_rng(20261220)
        replay, values = [], []
        for g, names in score.LATE.items():
            cases = score.trials(tags, g, names)
            replay.append(score.evaluate(train, cases, rng, args.details))
            values.append(placement(train, cases, tags, records))
        score.summarize(replay)
        gain, retained, timing, residual = np.mean(values, axis=0)
        omissions = (np.sum(values, axis=0) - values)[:, 2]/3
        print("mean G R placement residual-placement", gain, retained, timing, residual)
        print("placement omitting each pair", omissions)
        if mode == "filled":
            print("retained fraction", retained/gain)
            print("majority, three positive, all omissions positive",
                  timing > gain/2, sum(v[2] > 0 for v in values) >= 3, min(omissions) > 0)


if __name__ == "__main__":
    main()
