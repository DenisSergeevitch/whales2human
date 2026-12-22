"""Selection and timing checks planned after the original scores."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient_clock import Call, DEV, END, Q, S, TEST, compare, counts, read_data
from recipient_forecast import bins, cue, fit, matrix


def random_phase(times, s, stop):
    """Expected delayed count over a uniform placement within [s,stop]."""
    if stop == s:
        return counts(times, s)[0]
    # For B start x the point must land in [x-3.5, x-2.5).
    return sum(max(0, min(stop, x-10*Q)-max(s, x-END))
               for x in times)/(stop-s)


def controls(calls):
    last = max(c.end for c in calls)
    ends = {c.row: c.end for c in calls}
    assert len(ends) == len(calls)
    by_role = {}
    for b in {c.b for c in calls}:
        times = [c.start for c in calls if c.b == b]
        intervals = []
        for s, nxt in zip(times, times[1:]):
            stop = min(nxt, last-END)
            if s < nxt and s <= stop:
                intervals.append((s, nxt, stop-s, random_phase(times, s, stop)))
        by_role[b] = times, intervals
    for row, b, _, why, n, y, r, preds in compare(calls):
        e = ends[row]
        times, intervals = by_role[b]
        j = bisect_right(times, e)-1
        if j < 0 or e+END > last:
            continue
        u = e-times[j]
        past, phase, weights = [], [], []
        for s, nxt, length, expected in intervals:
            t = s+u
            if s == times[j] or t >= nxt or u > length:
                continue
            phase.append(expected)
            weights.append(length)
            if nxt <= e and t+END <= e:
                past.append(counts(times, t)[0])
        if not why:
            assert len(phase) == n
            weighted = np.average(phase, weights=weights) if sum(weights) else np.mean(phase)
            yield "same", (1, y[0], r[0], np.mean(phase), weighted, preds["age"][0])
        if past:
            yield "past", (1, y[0], r[0], np.mean(past))
            if not why:
                yield "both", (1, y[0], r[0], np.mean(past), preds["age"][0])


def report(groups):
    dev = tuple(DEV.values())
    blocks = defaultdict(list)
    for (d, _), calls in groups.items():
        for key, values in controls(calls):
            blocks[d, key].append(values)
    print("same: n obs rot uniform-interval uniform-time age")
    print("past: n obs rot past-age; both adds primary age on the intersection")
    for name, dates in (("dev", dev), ("transfer", TEST)):
        for key in ("same", "past", "both"):
            for d in dates:
                print(key, d, np.sum(blocks[d, key], axis=0).round(5))
            print(key, name, np.sum([v for d in dates for v in blocks[d, key]], axis=0).round(5))

    day, _, _, _, _, age, y, x = matrix(groups, S, False)
    # Hold history fixed, swap the timing cue, then enter both.
    designs = [x[:, :-1], np.delete(x, -2, axis=1), x]
    print("loss per interval: fixed only, actual only, both")
    for name, dates in (("dev", dev), ("transfer", TEST)):
        losses = []
        for d in dates:
            if d in dev or d == TEST[0]:
                mask = np.isin(day, [a for a in dev if a != d])
                beta = [fit(z[mask], y[mask]) for z in designs]
            idx = day == d
            z = np.column_stack([v[idx] @ b for v, b in zip(designs, beta)])
            loss = np.logaddexp(0, (1-2*y[idx, None])*z).sum(axis=0)/sum(age[idx] == 0)
            losses.append(loss)
            print("loss", d, loss.round(8))
            if d in TEST:
                for fixed in (0, 1):
                    m = (x[idx, -2] == fixed) & (x[idx, -1] != fixed)
                    print("discordant", d, "fixed", fixed, "actual", 1-fixed,
                          m.sum(), y[idx][m].sum(), expit(z[m]).sum(axis=0).round(4))
        print("loss", name, np.mean(losses, axis=0).round(8))


def synthetic():
    assert list(counts([0, Q, 8*Q, 10*Q, 14*Q], 0)) == [1, 0, 1, 0]
    assert cue([0], 10*Q, 0, False) and cue([0], 13*Q, 0, False)
    assert not cue([0], 14*Q, 0, False) and not cue([0], 13*Q, 1, True)
    assert random_phase([0, 4*S], 0, 4*S) == .25

    # Two uncoupled metronomes with a common period and fixed initial phase.
    def ticks(extra):
        return sorted([Call(4*i*S, (4*i+1)*S+extra, 0, 2*i+1) for i in range(10)]
                      + [Call(4*i*S+Q, (4*i+1)*S+Q, 1, 2*i+2) for i in range(10)])

    def early(extra):
        return [v for a, _, _, k, _, v in bins(ticks(extra), S, False, Counter())
                if a == 2 and k < 12]

    assert early(0) == early(S)
    rows = [r for r in compare(ticks(0)) if r[1] == 1]
    assert len(rows) == 10 and sum(r[5][0] for r in rows) == 9
    assert abs(sum(r[6][0] for r in rows)-2.13) < 1e-12
    assert sum(r[7]["age"][0] for r in rows if r[4]) == 9
    print("Shared period, no response: 9 delayed pairs, 2.13 rotated, 9 age-matched")

    # The same marks are also compatible with a true response to A.
    # Change A's pace, and the two mechanisms begin to disagree.
    def following(steps):
        starts = [0]
        for delta in steps:
            starts.append(starts[-1]+delta*S)
        a = [Call(t, t+S, 0, 2*i+1) for i, t in enumerate(starts)]
        reply = [Q]+[c.end+13*Q for c in a[:-1]]
        return sorted(a+[Call(t, t+S, 1, 2*i+2) for i, t in enumerate(reply)])

    assert following([4]*9) == ticks(0)
    rows = [r for r in compare(following(range(4, 21, 2))) if r[1] == 1 and r[4]]
    observed = sum(r[5][0] for r in rows)
    clock = sum(r[7]["age"][0] for r in rows)
    assert len(rows) == observed == 9 and clock == .25
    print("Variable period, imposed response:", observed, "delayed pairs,", clock, "age-matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    args = parser.parse_args()
    synthetic()
    if args.root:
        report(read_data(args.root))
