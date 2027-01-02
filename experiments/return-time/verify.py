"""Reconstruct the primary sample and forecasts, sharing only the loaded series."""
from bisect import bisect_right
from collections import defaultdict
from itertools import permutations
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

M = 1000000


def spells(z):
    boundaries = np.diff(np.r_[False, z >= 100, False].astype(int))
    previous = None
    values = {}
    for lo, hi in zip(np.flatnonzero(boundaries == 1), np.flatnonzero(boundaries == -1)):
        if not lo or not z[lo-1] < 100 or hi-lo < 300:
            continue
        for t in range(lo+299, hi):
            if z[t] >= 200:
                values[t] = (lo, hi, previous)
        if hi < len(z) and z[hi] < 100:
            previous = min(hi-lo, 3600)
    return values


def inputs(tag, t, span):
    lo, hi, previous = span
    z = tag.z
    age = (t-lo+1)/60
    peak = max(z[lo:t+1])
    pressure = [z[t]] + [z[t-k]-z[t] for k in (10, 20, 60, 120, 299)]
    pressure += [peak, z[t]/peak, age, *[max(0, age-k) for k in (20, 30, 40)]]
    clock = previous or 2400
    return pressure, [clock, int(previous is None), clock-(t-lo+1)]


def recount(days):
    checked = {}
    for date, _, _, group in days:
        if date.endswith('091'):
            continue
        for a, b in permutations(group[:2]):
            ax, by = spells(a.z), spells(b.z)
            for t, span in by.items():
                u = (t*M+b.offset-a.offset-15*M)//M
                if t%60 or u not in ax:
                    continue
                if b.name.endswith('119b') or a.name.endswith('119b'):
                    clock = t if b.name.endswith('119b') else u
                    if 9653 < clock < 13386 or 13650 < clock < 17600:
                        continue
                z = b.z
                if z[t-60]-z[t] > 5 or z[t-120]-z[t] > 5:
                    continue
                if min(z[t-20]-z[t-10], z[t-10]-z[t]) >= 3:
                    continue
                window = z[t+1:t+901]
                if len(window) != 900 or not np.isfinite(window).all():
                    continue
                left, right, latest = [bisect_right(a.t, (u-k)*M) for k in (120, 30, 0)]
                if not any(all(300000 <= v <= 2000000 for v in np.diff(a.t[j-7:j+1]))
                           for j in range(max(left, 7), right)):
                    continue
                xa, ha = inputs(a, u, ax[u])
                xb, hb = inputs(b, t, span)
                past = b.t[(b.t <= t*M) & (b.t > (t-120)*M)]
                recent = sum(past > (t-60)*M)
                xb.extend([recent, len(past)-recent, (t*M-past[-1])/M if len(past) else 120])
                y = next((i+1 for i, p in enumerate(window) if p < 100), 900)
                checked[a.name, t] = (xa+xb+ha+hb+[right-left], y, span[0],
                                      (u*M-a.t[latest-1])/M, ((u-30)*M-a.t[right-1])/M)
    return checked


def balance(rows):
    tree = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i, r in enumerate(rows):
        tree[r.day][r.direction][r.start].append(i)
    w = np.zeros(len(rows))
    for day in tree.values():
        for direction in day.values():
            for picks in direction.values():
                w[picks] = 1/len(tree)/len(day)/len(direction)/len(picks)
    return w



def last_rise(z, anchor):
    # Work backwards from the first boundary, independent of T-5012 terminal().
    end = anchor
    while end < len(z) and z[end] >= 100:
        end += 1
    if end == len(z) or not np.isfinite(z[end]):
        return None
    start = end-9
    while start > 0 and z[start-1] >= 100 and z[start-1]-z[start+9] >= 5:
        start -= 1
    return start if end-start >= 60 else None


def audit_rises(days, rows):
    pairs = {a.name: (a, b) for _, _, _, animals in days for a, b in permutations(animals[:2])}
    earlier, later, checked = set(), set(), set()
    for r in rows:
        if r.gap < 30:
            continue
        a, b = pairs[r.direction]
        t = (r.tick*M+b.offset-a.offset)//M - 15
        last = max(a.t[a.t <= t*M])
        key = (a.name, last)
        checked.add(key)
        onset = last_rise(a.z, last//M)
        assert onset is not None
        if onset*M <= last:
            earlier.add(key)
        follow = last_rise(b.z, r.tick)
        if follow is not None:
            later.add(key)
            assert follow > r.tick+120
    print("distinct long gaps, A already on final rise, B later than 120s",
          len(checked), len(earlier), len(later))


def audit(days, rows):
    raw = recount(days)
    assert len(raw) == len(rows)
    for r in rows:
        x, y, start, gap, old = raw.pop((r.direction, r.tick))
        assert np.allclose(x, r.x, rtol=0, atol=1e-10)
        assert (y, start, gap, old) == (r.wait, r.start, r.gap, r.old)
    assert not raw
    print("verified features and targets", len(rows))
    fits = 0
    for d in sorted(set(r.day for r in rows)):
        train = [r for r in rows if r.day != d]
        test = [r for r in rows if r.day == d]
        w = balance(train)
        assert np.allclose(w, s.weights(train)) and np.allclose(balance(test), s.weights(test))
        for extra in [None, 'old', 'gap']:
            def design(samples):
                return np.array([list(r.x)+([math.log1p(getattr(r, extra))] if extra else [])
                                 for r in samples])
            x, z = design(train), design(test)
            mu = np.average(x, axis=0, weights=w)
            dev = np.sqrt(np.average((x-mu)**2, axis=0, weights=w))
            dev[np.ptp(x, axis=0) == 0] = np.inf
            # Explicit intercept, pseudo-observations instead of normal equations.
            a = np.column_stack((np.ones(len(x)), (x-mu)/dev))
            p = a.shape[1]-1
            aug = np.vstack((a*np.sqrt(w[:, None]), np.column_stack((np.zeros(p), .1*np.eye(p)))))
            target = np.r_[np.sqrt(w)*[r.wait for r in train], np.zeros(p)]
            beta = np.linalg.lstsq(aug, target, rcond=None)[0]
            y = np.clip(beta[0]+((z-mu)/dev)@beta[1:], 0, 900)
            pred, _ = s.predict(train, test, extra)
            assert max(abs(y-pred)) < 1e-7
            fits += 1
    print("verified ridge fits", fits, "tolerance 1e-7 s")
    audit_rises(days, rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    loaded = s.load(sys.argv[1])
    audit(loaded, s.panel(loaded)[0])
