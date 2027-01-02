"""Construct full direction traces before counting. Compare with the physical onset."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import ACT, replay, interval

N, L = 1000, 500


def detector(parent, u, h):
    time = np.arange(N)
    yaw = 1.5*np.clip(time-99, 0, 100)
    if u is not None:
        yaw += 10*np.clip(time-u+1, 0, 3)
        assert np.flatnonzero(np.diff(yaw[300:]))[0]+301 == u
    direction = np.c_[np.cos(np.deg2rad(yaw)), np.sin(np.deg2rad(yaw)), np.zeros(N)]
    risk, event, _ = parent.L.acts(np.full(N, 5.), direction, np.zeros(N), 0)[ACT]
    here = np.flatnonzero((time >= L-45) & (time < h+30) & risk & event)
    if u is None:
        assert not len(here)
        return -1
    assert len(here) == 1
    # Exact planar check, independent of the published axis and threshold code.
    diff = abs(yaw[10:]-yaw[:-10])
    cutoff = np.quantile(diff[10:N-40], .95)
    assert abs(cutoff-15.) < 1.e-10
    assert np.flatnonzero(diff > cutoff)[0] == here[0]
    assert here[0] == u-9  # only the second changed sample exceeds 15 degrees
    if u == h+2:
        assert here[0] < L and np.ptp(yaw[300:h+2]) == 0
    return int(here[0])


def lookup(parent, widths):
    lut = np.full((max(widths)+1, N+1), -1)
    for w in sorted(set(widths)):
        h = L+w
        assert detector(parent, None, h) == -1
        for u in [*range(L-30, L-2), *range(h, h+28)]:
            lut[w, u] = detector(parent, u, h)
        print("H-L", w, "prompt onset H+2 marked at L%+d" % (lut[w, h+2]-L),
              "last sample H%+d" % (lut[w, h+2]+10-h))
    return lut


def count(days, widths, ts):
    h = L+widths
    by_day = np.eye(max(days)+1, dtype=int)[days]
    after = ((ts >= h) & (ts < h+30)) @ by_day
    before = ((ts >= L-30) & (ts < L)) @ by_day
    return np.stack([after, before], axis=2)


def totals(events):
    _, low, high, _ = interval(events)
    return np.array([(high < 2).sum(), ((low <= 2) & (2 <= high)).sum(), (low > 1).sum()])


def simulate(days, widths, parent):
    lut = lookup(parent, widths)
    rng = np.random.default_rng(264201)
    u, v = rng.random((2, 10000, len(days)))
    offsets = np.floor(28*v).astype(int)
    print("schedule measure mean-after mean-before upper<2 covers-2 lower>1 / 10000")
    for name, lag in (("prompt", 2), ("diffuse", offsets)):
        real = np.where(u < .25, L-30+offsets, np.where(u < .75, L+widths+lag, -1))
        marked = lut[widths, real]
        assert np.array_equal(marked >= 0, real >= 0)
        for measure, ts in (("onset", real), ("detector", marked)):
            events = count(days, widths, ts)
            print(name, measure, "%.4f %.4f" % tuple(events.sum(1).mean(0)), *totals(events))
        if name == "prompt":
            turns = (u >= .25) & (u < .75)
            assert np.all(marked[turns] < L)
            print("prompt turns beginning after the coda, counted before", turns.sum(),
                  np.sum(turns & (marked >= L-30) & (marked < L)))


if __name__ == "__main__":
    simulate(*replay(*sys.argv[1:], verbose=False))
