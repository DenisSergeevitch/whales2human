"""Exact interval sweeps and coverage bounds on integer time ticks."""
import numpy as np


def exposure(n, k, heard):
    """Sharp number of audible triggers among k of n distinct active marks."""
    if not 0 <= heard <= n or not 0 <= k <= n:
        raise ValueError("bad subset sizes")
    return max(0, heard + k - n), min(k, heard)


def intervals(arrivals, anchors, half, low, high):
    """Per arrival index, half-open delay intervals passing a strict distance gate."""
    if half < 1 or low > high or np.any(np.diff(anchors) < 0):
        raise ValueError("invalid gate or unsorted anchors")
    if not len(anchors):
        return (np.array([], dtype=np.int64),) * 3
    # Union B windows first, so no A arrival contributes twice.
    split = np.diff(anchors) >= 2 * half
    starts = anchors[np.r_[True, split]] - half + 1
    ends = anchors[np.r_[split, True]] + half
    first = np.searchsorted(ends, arrivals + low, "right")
    last = np.searchsorted(starts, arrivals + high, "right")
    size = last - first
    idx = np.repeat(np.arange(len(arrivals)), size)
    runs = np.arange(len(idx)) + (first + size - size.cumsum())[idx]
    left = np.maximum(low, starts[runs] - arrivals[idx])
    right = np.minimum(high + 1, ends[runs] - arrivals[idx])
    if not np.all(left < right):
        raise ArithmeticError("empty interval")
    return idx, left, right


def sweep(blocks, windows, low, high):
    """All distinct breakpoints. A count is constant until its next breakpoint."""
    span = high - low + 2
    # Encode block and tick. Insert a zero event at each block's left end
    # and keep the right sentinel until its counts have been subtracted.
    columns = [np.unique(blocks) * span]
    for owner, left, right in windows:
        base = blocks[owner] * span - low
        columns.extend((base + left, base + right))
    keys, reverse = np.unique(np.concatenate(columns), return_inverse=True)
    reverse = np.split(reverse, np.cumsum(list(map(len, columns)))[:-1])
    real = keys % span < span - 1
    counts = []
    for entry, exit_ in zip(reverse[1::2], reverse[2::2]):
        delta = np.bincount(entry, minlength=len(keys)) - np.bincount(exit_, minlength=len(keys))
        total = np.cumsum(delta)
        if np.any(total < 0) or np.any(total[~real] != 0):
            raise ArithmeticError("invalid event balance")
        counts.append(total[real])
    return keys[real] // span, keys[real] % span + low, counts


def widest(blocks, num, den):
    """Max ratio of sums with one independently chosen delay per block.

    Maintain an attaining integer pair a,b. A larger ratio exists iff
    max sum(b*num - a*den) > 0. This maximum separates across blocks.
    """
    if np.any((num < 0) | (num > den)):
        raise ValueError("invalid counts")
    offsets = np.r_[0, np.flatnonzero(np.diff(blocks)) + 1, len(blocks)]
    pieces = [slice(i, j) for i, j in zip(offsets, offsets[1:])]
    empty = sum(int(den[s].min()) for s in pieces) == 0
    positions = np.array([s.start + den[s].argmax() for s in pieces])
    cap = int(den[positions].sum())
    if cap == 0:
        raise ValueError("no positive support")
    if cap ** 2 > np.iinfo(np.int64).max:
        raise OverflowError("cross product too large")
    while True:
        a, b = int(num[positions].sum()), int(den[positions].sum())
        gain = b * num - a * den
        best = np.array([s.start + gain[s].argmax() for s in pieces])
        improvement = int(gain[best].sum())
        if improvement == 0:
            return a, b, empty
        if improvement < 0 or den[best].sum() == 0:
            raise ArithmeticError("failed monotonicity")
        positions = best
