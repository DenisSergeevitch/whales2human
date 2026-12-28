"""Re-estimate positions on an existing ADEON track, using a chosen echo horizon."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
try:
    from lander import locate, runmed
finally:
    sys.path.pop(0)


def estimate(w, depth, cutoff=None, fixed=False):
    """Apply echo_check.one's smoothing to all or a prefix of direct times.

    Direct times are sorted as in lander.whales. The strict cutoff applies
    to both arrivals. A direct click whose echo is late remains in the
    time grid without that pair. With fixed=True only the acceptance
    decision uses the whole track. This is a retrospective comparison.
    Track membership itself is inherited from the supplied track.
    """
    times = w["t"]
    delay = w["delay"]
    stop = len(times) if cutoff is None else np.searchsorted(times, cutoff, side="left")
    t = times[:stop].copy()
    if stop < 15:
        return None

    pairs = np.flatnonzero(w["paired"] if fixed else w["paired"][:stop])
    if cutoff is not None and not fixed:
        pairs = pairs[times[pairs] + delay[pairs] < cutoff]
    good = pairs[np.abs(runmed(w["off"][pairs], 15)) <= 5.0]
    if cutoff is not None and fixed:
        good = good[good < stop]
        good = good[times[good] + delay[good] < cutoff]
    if len(good) < 15:
        return None

    anchors = t[good]
    raw = np.degrees(np.unwrap(np.radians(w["raw_az"][good])))
    az = np.interp(t, anchors, runmed(raw, 15))
    el = np.interp(t, anchors, runmed(w["raw_el"][good], 15))
    lag = np.interp(t, anchors, runmed(delay[good], 5))
    r, dep = locate(el, lag, depth)
    paired = np.zeros(t.shape, dtype=bool)
    paired[good] = True
    return dict(t=t, az=az, el=el, r=r, dep=dep, lag=lag, paired=paired)


def _test():
    """Synthetic checks only. Run this file directly."""
    t = np.arange(40.0)
    w = dict(t=t, paired=np.ones(40, bool), delay=np.full(40, .5),
             raw_az=(t+350) % 360, raw_el=t+10, off=np.full(40, -5.0))
    assert estimate(w, 1200, 14.5) is None  # 15 direct, 14 echoes
    assert estimate(w, 1200, 14.5, fixed=True) is None
    assert estimate(w, 1200, 15)["paired"].sum() == 15
    for fixed in (False, True):
        d = estimate(w, 1200, 15.5, fixed=fixed)
        assert np.array_equal(d["t"], t[:16]) and not d["paired"][15]
        assert d["paired"][:15].all() and d["az"][15] == d["az"][14]
        np.testing.assert_allclose(d["az"][[0, 7, 14]], [353.5, 357, 360.5])
        np.testing.assert_allclose(d["el"][[0, 7, 14]], [13.5, 17, 20.5])
    w["off"][:] = 0
    w["off"][16:20] = 12
    prefix = estimate(w, 1200, 20)
    assert len(prefix["t"]) == 20 and prefix["paired"].sum() == 19
    assert estimate(w, 1200, 20, fixed=True)["paired"].all()
    assert estimate(w, 1200)["paired"].all()
    for key in ("raw_az", "raw_el", "delay", "off"):
        w[key][20:] += 30
    for key, value in estimate(w, 1200, 20).items():
        np.testing.assert_array_equal(value, prefix[key])
    w["paired"][[0, 8]] = False
    w["off"][[0, 8]] = w["delay"][[0, 8]] = np.nan
    d = estimate(w, 1200, 20)
    assert d["el"][0] == d["el"][1]
    assert d["el"][8] == (d["el"][7] + d["el"][9])/2
    assert all(np.isfinite(x).all() for x in d.values())
    print("Synthetic position checks passed.")


if __name__ == "__main__":
    _test()
