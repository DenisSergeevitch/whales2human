"""A separate scorer. Input columns: block, onset, duration, O indicator.
A block maps to one date. A date may contain many blocks.
"""
import numpy as np


def order(rows):
    return rows[np.lexsort((rows[:, 1], rows[:, 0]))]


def close(rows):
    """Nearest W by onset on either side in the same block."""
    block, time, _, other = rows.T
    idx = np.arange(len(rows))
    left = np.maximum.accumulate(np.where(other == 0, idx, -1))
    right = np.minimum.accumulate(np.where(other == 0, idx, len(idx))[::-1])[::-1]
    right = right.clip(max=len(idx)-1)
    return (other == 1) & (((left >= 0) & (block[left] == block) & (time-time[left] <= .5))
                           | ((other[right] == 0) & (block[right] == block) & (time[right]-time <= .5)))


def tally(t, dur, other, group, day, nday):
    gap = t[1:] - (t[:-1] + dur[:-1])
    take = (other[1:] != other[:-1]) & (group[1:] == group[:-1]) & (gap <= 10)
    dest = 2*day[1:][take] + other[1:][take]
    turns = (gap[take] >= 0) & (gap[take] <= 2)
    return np.stack([np.bincount(choices, minlength=2*nday).reshape(nday, 2)
                     for choices in (dest, dest[turns])])


def score(rows, days, nday, rng, draws):
    """Return date totals (pairs, turns, expected turns) in W, N order."""
    block, t, dur, role = rows.T
    day = days[block.astype(int)]
    other = role.astype(int)
    pairs, turns = tally(t, dur, other, block, day, nday)
    split = (np.diff(block) != 0) | (np.diff(t) > 30)
    bout = np.cumsum(np.r_[True, split])-1

    # Sort by bout, then role. Each run starts with a fixed coda.
    # A permutation of intervals is independent of that of durations.
    channel = bout * 2 + other
    orig = np.argsort(channel, kind='stable')
    ch = channel[orig]
    first = np.r_[True, np.diff(ch) != 0]
    gaps = np.diff(t[orig], prepend=0.)
    gaps[first] = 0
    bases = t[orig][first]
    owner = np.cumsum(first)-1
    group = ch//2
    key = (ch - first*.5).astype(float)
    # Keys must place the fixed first coda of channel k after ALL
    # random keys of channel k-1. The random part is always below 0.5.
    def permute():
        return np.argsort(key + .49*rng.random(len(ch)), kind='stable')

    expected = np.zeros_like(turns)
    for _ in range(draws):
        x = np.cumsum(gaps[permute()])
        simulated = bases[owner] + (x - x[first][owner])
        d = dur[orig[permute()]]
        idx = np.lexsort((simulated, group))
        expected += tally(simulated[idx], d[idx], other[orig[idx]], group[idx],
                          day[orig[idx]], nday)[1]
    return np.stack((pairs, turns, expected/draws), axis=1)


def ratios(counts):
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(counts[..., 2, :] > 0, counts[..., 1, :]/counts[..., 2, :], np.nan)


def bounds(x):
    vals = np.sort(x[np.isfinite(x)])
    if len(vals) == 0:
        return np.nan, np.nan
    return vals[int(.025*len(vals))], vals[max(0, int(.975*len(vals))-1)]


def verdict(table, rng):
    data = table[(table[:, 0] >= 10).all(axis=1)]
    sums = data.sum(axis=0)
    r = ratios(sums)
    defined = np.isfinite(r).all() and r.min() > 0
    if not defined or r.max() >= .8:
        return sums, defined, False
    n = len(data)
    boot = ratios(data[rng.integers(n, size=(2000, n))].sum(axis=1))
    valid = boot[np.isfinite(boot).all(axis=1) & (boot > 0).all(axis=1)]
    if len(valid) == 0:
        return sums, defined, False
    lo, hi = bounds(np.log(valid[:, 0]/valid[:, 1]))
    passed = lo <= 0 <= hi and all(bounds(col)[1] < 1 for col in valid.T)
    return sums, defined, passed
