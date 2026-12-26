"""Reconstruct B-end opportunities directly from the pinned T-865 readers."""
from collections import Counter, defaultdict
from itertools import combinations
from math import log1p
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root
from scipy.special import expit

sys.path.insert(0, str(Path("experiments").resolve()))
import lead_placebo as L
import lead_placebo_may as M


def sources(root, may):
    if may:
        rows, dates = M.load(root), M.DATES
    else:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    groups, units = defaultdict(list), defaultdict(list)
    for r in rows:
        groups[dates[r.tag], r.n, len(r.clicks)].append(r)
        units[r.unit].append(r)
    for group in groups.values():
        for r, s in combinations(group, 2):
            if r.tag == s.tag or 1 not in (r.focal, s.focal):
                continue
            if all(500 * abs(a-b) <= L.SEC for a, b in zip(r.gaps, s.gaps)):
                r.flag = s.flag = True
    for name in sorted(units):
        events = sorted(units[name], key=lambda r: (r.start, r.line))
        if any(r.focal == 1 for r in events):
            yield dates[events[0].tag], events, L.SEC


def overlap(b, e, events, unit):
    return any(r.focal == 0 and b-unit < r.start <= b and
               any(b <= c <= e for c in r.clicks) for r in events)


def origins(events, unit):
    """Use only the prefix through E, conditional on archival labels."""
    complete = Counter(r.end for r in events if r.focal == 1 and r.complete)
    for i, w in enumerate(events):
        if w.focal != 1 or not w.complete or complete[w.end] != 1:
            continue
        e = w.end
        prefix = [r for r in events if r.start <= e]
        if any(r.focal == 1 for r in prefix[i+1:]):
            continue
        if any(r.flag and r.reach >= e-60*unit for r in prefix):
            continue
        if any(r.block is not None and r.block <= e <= r.reach+7*unit for r in prefix):
            continue
        yield w, prefix


def outcome(w, prefix, events, u):
    """Trace to the earlier of the first next B and the four-second limit."""
    e = w.end
    reach = max(r.reach for r in prefix)
    later = events[len(prefix):]
    for r in later:
        if reach >= e+4*u or r.start > reach+30*u:
            break
        reach = max(reach, r.reach)
    limit = min(reach, e+4*u)
    for r in events:
        if r.flag and e < r.start < limit:
            limit = r.start
        if r.block is not None and e < r.block < limit:
            limit = r.block
    next_b = next((r for r in later if r.focal == 1), None)
    if next_b is not None and next_b.start <= limit and not next_b.flag:
        return 1, next_b.start > w.start+4*u, True
    return (0 if limit == e+4*u else -1), False, limit > e


def inputs(w, prefix, u):
    b, e = w.start, w.end
    counts = Counter((r.focal, r.start > e-6*u) for r in prefix if e-30*u < r.start)
    previous = max([b-30*u]+[r.end for r in prefix
                            if r.focal == 1 and r.complete and r.end < b])
    recent_a = max([e-30*u]+[c for r in prefix if r.focal == 0 for c in r.clicks if c <= e])
    return [1, log1p((e-b)/u), log1p(w.n), log1p(counts[1, False]),
            log1p(counts[1, True]), log1p((b-previous)/u), prefix[0].start <= e-30*u,
            log1p(counts[0, False]), log1p(counts[0, True]), log1p((e-recent_a)/u),
            any(r.focal == 0 and b < r.start for r in prefix),
            overlap(b, e, prefix, u), overlap(2*b-e-u, b-u, prefix, u)]


def collect(directory, may):
    cases, followed = [], 0
    for day, rows, u in sources(directory, may):
        for w, prefix in origins(rows, u):
            x = inputs(w, prefix, u)
            y, shifted, positive = outcome(w, prefix, rows, u)
            followed += positive
            cases.append((day, x, y, shifted))
    assert followed == (258 if may else 1002)
    return cases


def solve(history, outcome):
    """Solve the score equations with Levenberg--Marquardt."""
    size = history.shape[1]

    def gradient(beta):
        err = expit(history @ beta) - outcome
        return history.T @ err + np.r_[0., beta[1:]]

    result = root(gradient, np.zeros(size), method="lm")
    assert result.success and max(abs(gradient(result.x))) < 1e-6
    return result.x


def bounds(pred, aug, y):
    """Natural log gain relative to fixed baseline under every unknown label."""
    d0, d1 = np.log1p(-aug)-np.log1p(-pred), np.log(aug)-np.log(pred)
    known = np.where(y == 1, d1, d0)
    return [known[y >= 0].mean() if any(y >= 0) else np.nan] + [
        np.where(y >= 0, known, fn(d0, d1)).mean() for fn in (np.minimum, np.maximum)]


def assess(train, test, label):
    x = np.asarray([v for d, v, y, s in train if y >= 0], dtype=float)
    y = np.asarray([y for d, v, y, s in train if y >= 0])
    h = solve(x[:, :-2], y)
    hx = solve(x[:, :-1], y)
    hz = solve(np.delete(x, -2, axis=1), y)
    if label:
        print(label, f"X slope {hx[-1]:+.8f}")
    return [(v[-2], y, s, expit(v[:-2] @ h), expit(v[:-1] @ hx),
             expit((v[:-2]+v[-1:]) @ hz)) for d, v, y, s in test]


def show(label, results):
    x, y, shifted, p, q, z = map(np.array, zip(*results))
    print(label, len(y), 'known/hits/switch by X=0,1',
          *(f"{sum(y[m] >= 0)}/{sum(y[m] == 1)}/{sum(shifted[m])}" for m in (~x, x)),
          'gain/lower/upper', *(f"{g:+.8f}" for g in bounds(p, q, y)),
          f"Z {bounds(p, z, y)[0]:+.8f}")


def run(directory):
    early, may = collect(directory, False), collect(directory, True)
    held = []
    for day in sorted({r[0] for r in early}):
        fold = assess([r for r in early if r[0] != day], [r for r in early if r[0] == day], "")
        show(day, fold)
        held.extend(fold)
    show("early", held)
    transfer = assess(early, may, "all early")
    for day in sorted({r[0] for r in may}):
        show(day, [pair for pair, r in zip(transfer, may) if r[0] == day])
    show("May", transfer)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
