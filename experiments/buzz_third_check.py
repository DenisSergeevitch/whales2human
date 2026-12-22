"""Rebuild the three comparisons from pyreadr times and solve score equations."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import buzz_level_check as check
from . import buzz_third


def independent(m):
    # Move each cue START forward 120 to <180 s to find possible decisions.
    cues = {}
    for tag, g in m.groupby("tag", observed=True):
        minutes = {round(r.time.timestamp()*10): r for r in g.itertuples()}
        cues[tag] = [(u+1200, r.Index+1, r.starts) for u, r in minutes.items()
                     if u+600 in minutes and r.starts in (0, 1)]
    rows = []
    for b, a in [("sw19_255b", "sw19_255c"), ("sw19_255c", "sw19_255b")]:
        for t, i, depth, x, own, after in check.histories(m[m.tag == b]):
            if after is None or not np.isfinite(after.depth_first) or depth < 100:
                continue
            if not (min(x[1], x[3]) >= .2 or max(x[1], x[3]) <= -.2):
                continue
            peer, d = [[(j, f) for u, j, f in cues[k] if u <= t < u+600]
                       for k in (a, "sw19_255d")]
            if peer and d:
                assert len(peer) == len(d) == 1
                delta = after.depth_first-depth
                event = delta >= 10 if x[1] < 0 else delta <= -10
                rows.append((b[-4:], i, *peer[0], *d[0], int(event), [1, *x, own[0], own.mean()]))
    return pd.DataFrame(rows, columns="B b_row cue_row peer d_row third y features".split())


def verify(folder):
    train = check.training(folder, True)
    data = check.read(folder/"Supplementary_data.Rdata", buzz_third.level.LATE)
    m = data["mtab"].rename(columns=dict(datetime="time", ind="tag", fluken="strokes", BUZZ_pres="starts"))
    m = m[data["fitBool_baseline"].iloc[:, 0] & m.tag.str.startswith("sw19_255")]
    both = independent(m)
    for name, reported in buzz_third.run(folder):
        keys = ["B", "b_row", "cue_row", "z", "y"]
        if isinstance(name, tuple):
            pair = tuple("sw19_"+k for k in name)
            table = check.score(train, check.rebuild(m, [pair], True))
        else:
            keys.extend(["d_row", "peer", "third"])
            z = (both.peer+both.third)/2 if name == "mean" else both[name]
            table = check.score(train, both.assign(z=z), own_only=True)
        left, right = [df.sort_values("b_row") for df in (table, reported)]
        assert left.b_row.is_unique
        for k in keys:
            np.testing.assert_array_equal(left[k], right[k])
        for k in ("B_only", "history", "q", "cue", "B_only_loss", "history_loss", "cue_loss"):
            np.testing.assert_allclose(left[k], right[k], rtol=0, atol=1e-8)
        print("verified", name, len(table), table.y.sum(),
              table.groupby("B").cue_loss.mean().mean().round(8))


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
