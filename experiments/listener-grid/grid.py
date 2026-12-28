"""All boundary and open-cell outcomes of the one-degree listener search."""
from dataclasses import dataclass

import numpy as np

from source import activity

NEIGHBOURS = np.arange(-12, 13)
MISSING = 99  # the signed bin change is between -12 and 12


@dataclass
class Sweep:
    key: np.ndarray       # twice the offset, in units of the angle quantization
    count: np.ndarray     # number of accepted sectors
    before: np.ndarray    # phase x eligible starts
    after: np.ndarray
    nearby: np.ndarray    # phase x published listener x eligible start

    def totals(self):
        return np.column_stack((self.count * self.before.shape[1],
                                self.before.sum(1), self.after.sum(1)))


def levels(angles, unit):
    """At equality one beam loses a mark. Just above, the opposite edge gains it."""
    degree, residual = np.divmod(angles, unit)
    key, index = np.unique(np.r_[0, residual], return_inverse=True)
    key = np.column_stack((2*key, 2*key + 1)).ravel()
    lower = 2*index[1:]
    events = np.zeros((len(key), 360), dtype=np.int32)
    # At zero, the integer centres strictly within six degrees start
    # at floor(angle)-5. The twelfth is present only off a boundary.
    events[0] = sum(np.roll(np.bincount(degree, minlength=360), d)
                    for d in range(-5, 6))
    nonzero = residual != 0
    last = (degree[nonzero] + 6) % 360
    np.add.at(events[0], last, 1)
    np.add.at(events, (lower[nonzero], last), -1)
    np.add.at(events, (lower+1, (degree-6) % 360), 1)
    np.cumsum(events, axis=0, out=events)
    return key, events


def selected(counts, reverse):
    """Select by peak counts before testing gaps. A failed centre also suppresses."""
    work = counts[:, ::-1].copy() if reverse else counts
    seen = []
    active = np.arange(len(work))
    while len(active):
        col = work[active].argmax(axis=1)
        valid = work[active, col] >= 30
        active, col = active[valid], col[valid]
        if not len(active):
            break
        seen.append((active, 359-col if reverse else col))
        work[active[:, None], (col[:, None] + NEIGHBOURS) % 360] = 0
    if not seen:
        return np.array([], dtype=int), np.array([], dtype=int)
    return tuple(np.concatenate(v) for v in zip(*seen))


def identify(clock, left, right, starts):
    """A sector is an interval on the unrolled circle. Score each interval once."""
    # Equal mark sets at different origins require just one temporal calculation.
    pairs, idx = np.unique(np.column_stack((left, right)), axis=0, return_inverse=True)
    values = np.zeros((len(pairs), len(starts), 2), dtype=np.int16)
    passed = np.zeros(len(pairs), bool)
    for k, (a, b) in enumerate(pairs):
        t = np.sort(clock[a:b])
        assert len(t) >= 30
        d = np.diff(t)
        if np.count_nonzero((d > .25) & (d < 1.6)) < 20:
            continue
        passed[k] = True
        values[k] = activity(np.bincount((t/5).astype(int),
                                         minlength=starts.max()+12), starts)
    ok = passed[idx]
    return ok, values[idx[ok]]


def sweep(file, t, az, unit, reverse=False):
    angles = np.rint(az * unit).astype(np.int64) % (360 * unit)
    angles = (angles + 180 * unit) % (360 * unit)
    key, counts = levels(angles, unit)
    row, col = selected(counts, reverse)
    # Duplicate both ends, so wrapping sectors have a single pair of limits.
    order = np.argsort(angles)
    circle = 2 * (angles[order, None] + np.array([-360, 0, 360])*unit).T.ravel()
    centres = 2*unit*col + key[row]
    start = np.searchsorted(circle, centres - 12*unit, side="right")
    stop = np.searchsorted(circle, centres + 12*unit, side="left")
    ok, values = identify(np.tile(t[order], 3), start, stop, file.starts)
    row, col = row[ok], col[ok]
    out = np.zeros((len(key), len(file.starts), 2), dtype=np.int32)
    np.add.at(out, row, values)
    matched = np.full((len(key), len(file.original), len(file.starts)), MISSING,
                      dtype=np.int8)
    for j, bearing in enumerate(file.original):
        diff = (col - bearing + 180) % 360 - 180
        # At zero both endpoints count. Above zero the upper end is open.
        hit = (diff >= -6) & ((diff < 6) | ((diff == 6) & (row == 0)))
        assert len(np.unique(row[hit])) == hit.sum()
        matched[row[hit], j] = values[hit, :, 1] - values[hit, :, 0]
    return Sweep(key, np.bincount(row, minlength=len(key)),
                 out[:, :, 0], out[:, :, 1], matched)
