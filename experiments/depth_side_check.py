"""Independent array recount from the same T-174 plot reader."""
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_ascent import gulf


def main(pdf):
    tags = gulf(pdf)
    times = sorted(set.intersection(*(set(z.source) for z in tags)))
    ix = [np.searchsorted(z.source, times) for z in tags]
    depth = np.column_stack([z.depth[i] for z, i in zip(tags, ix)])
    flags = np.column_stack([z.buzz[i] for z, i in zip(tags, ix)])
    assert np.all(np.diff(times) == 1)
    t = np.arange(5, len(times)-3)
    now = depth[t]
    order = np.argsort(now, axis=1)
    current = np.take_along_axis(now, order, axis=1)
    ok = (np.isfinite(sliding_window_view(depth, 6, axis=0)[t-5]).all(axis=(1, 2))
          & np.isfinite(depth[t+3]).all(axis=1) & (current[:, 0] >= 50)
          & (np.diff(current, axis=1) >= 20).all(axis=1))

    def differences(z):
        x = np.take_along_axis(z, order, axis=1)
        return x[:, 1:2] - x[:, [0, 2]]

    def classify(d):
        return (d > 0).all(axis=1)*1 - (d < 0).all(axis=1)*1

    future = classify(differences(depth[t+3]))
    twice = differences(5*now-3*depth[t-2])
    core = classify(twice)
    for shift in [0, -1, 1]:
        marked = np.max(sliding_window_view(flags, 3, axis=0)[t-4-shift], axis=2)
        by_rank = np.take_along_axis(marked, order, axis=1)
        side = by_rank[:, 2]-by_rank[:, 0]
        use = ok & (side != 0)
        update = classify(twice + 20*side[:, None])
        print("offset", shift, "minimum boundary distance (m)", np.abs(twice[use]).min()/2)
        print("changed minute, old, new, actual", [(int(times[t[i]]), int(core[i]),
              int(update[i]), int(future[i])) for i in np.flatnonzero(use & (core != update))])
        for sign in (-1, 1):
            row = use & (side == sign)
            print("side, n, motion hits, cue hits", sign, row.sum(),
                  sum(core[row] == future[row]), sum(update[row] == future[row]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
