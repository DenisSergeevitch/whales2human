"""Availability check for common rapid pulse patterns near the plotted turns."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from . import buzz_click_table as clicks
from . import buzz_ffi as ffi

# Seconds on date of attachment, 2017 times rounded to the minute.
START = {"182a": 17*3600, "182b": 17*3600+17*60,
         "186a": 17*3600+180, "186b": 23*3600+480,
         "241a": 8*3600+32*60+44, "241b": 9*3600+43*60+14,
         "255b": 7*3600+11*60+41, "255c": 8*3600+3*60+13,
         "259a": 9*3600+25*60+21, "259b": 10*3600+28*60+45}


def origin(name, tracks, panels, data, fixed=None):
    t, depth = tracks[name][:2]
    start = t[0]//86_400_000*86400 + START[name]
    ct, cz = data.sss.to_numpy()+start, data.z.to_numpy()
    if name in panels:
        x, y = panels[name][0][1][0]
        x = x + (ffi.zero(name) if name in ffi.EARLY else t[0]//86_400_000*86400)
        tolerance, minimum = 3, 500
    else:
        ok = np.isfinite(depth)
        x, y = t[ok]/1000, depth[ok]
        tolerance, minimum = 1, 30

    possible = (ct >= x[0]-125) & (ct <= x[-1]+125)
    ct, cz = ct[possible], cz[possible]

    def errors(s, early):
        u = ct+s
        ix = np.searchsorted(x, u).clip(1, len(x)-1)
        ix -= u-x[ix-1] < x[ix]-u
        keep = (abs(u-x[ix]) <= tolerance) & ((u <= (x[0]+x[-1])/2) == early)
        return abs(cz[keep]-y[ix[keep]])

    offsets = range(-120, 121) if fixed is None else [fixed]
    fits = [(np.median(e), s) for s in offsets if len(e := errors(s, True)) >= minimum]
    if not fits:
        print("no early support", name)
        if fixed is not None:
            a, b = errors(fixed, True), errors(fixed, False)
            print("failed fixed", fixed, len(a), len(b), np.median(a), np.percentile(b, [50, 90]))
        return start, None
    loss, s = min(fits)
    early, late = errors(s, True), errors(s, False)
    valid = len(late) >= minimum and loss <= 5 and np.percentile(late, 90) <= 15 and np.median(late) <= 5
    print("alignment", name, s, len(early), len(late), round(loss, 2),
          np.percentile(late, [50, 90]).round(2) if len(late) else None, valid)
    return start, start+s if valid else None


def bursts(t):
    blocks = [sliding_window_view(r, 20) for r in clicks.trains(t, .1) if len(r) >= 20]
    return np.vstack(blocks) if blocks else np.empty((0, 20))


def search(rows, tracks, runs, origins, fit):
    found = []
    for a, group in rows.groupby("A"):
        b = group.B.iloc[0]
        if a not in origins or b not in origins or None in (origins[a][fit], origins[b][fit]):
            print("skip", a, b, len(group), group.y.sum(), (group.z*group.y).sum())
            continue
        x = runs[a]+origins[a][fit]
        y = runs[b]+origins[b][fit]
        at, _, _, _, ar, _ = tracks[a]
        for row in group.itertuples():
            u = at[row.cue_row-ar[0]]/1000
            candidates = x[slice(*np.searchsorted(x[:, 0], [u-5, u+65]))]
            scores = []
            for rev in (False, True):
                for width in (5, 60):
                    for pad in (0, 5):
                        hit = False
                        for train in candidates:
                            if not u-pad <= train[0] < u+60+pad:
                                continue
                            v = y[slice(*np.searchsorted(y[:, 0], train[0]+np.array([-1, 1])*(width+.002001)))]
                            if not len(v):
                                continue
                            if rev:
                                v = v[:, :1]+v[:, -1:]-v[:, ::-1]
                            diff = v-train
                            ok = ((np.max(abs(np.diff(diff)), axis=1) <= .002001)
                                  & (np.ptp(diff, axis=1) <= .004001)
                                  & (np.max(abs(diff), axis=1) <= width+.002001))
                            if ok.any():
                                hit = True
                                print("hit", fit, a, b, row.b_row, row.cue_row, row.z, row.y,
                                      rev, width, pad, train[0]-u, diff[ok][0].mean())
                                break
                        scores.append(int(hit))
            present = ((candidates[:, 0] >= u) & (candidates[:, 0] < u+60)).any()
            found.append([a, row.z, row.y, int(present), *scores])
    d = pd.DataFrame(found, columns="A z y runs f5 f5p f60 f60p r5 r5p r60 r60p".split())
    print("fit", fit, d.groupby(["z", "y"]).size())
    print(d.groupby(["z", "y"]).sum(numeric_only=True).to_string())


if __name__ == "__main__":
    plots, folder, table = map(Path, sys.argv[1:])
    _, data = clicks.read(table)
    for tracks, frames, panels in ffi.inputs(plots, folder):
        rows = ffi.analyze(tracks, frames, panels, 3, False, 0, False)
        runs, origins = {}, {}
        overrides = {"182a": -247, "182b": 16, "186a": 51, "186b": 58, "241b": 2.11}
        for name in sorted(set(tracks) & set(START)):
            tag = ("sw17_" if name in ffi.EARLY else "sw19_")+name
            g = data[(data.tag == tag) & np.isfinite(data.z) & np.isfinite(data.sss)]
            origins[name] = origin(name, tracks, panels, g)
            base, best = origins[name]
            other = (origin(name, tracks, panels, g, overrides[name])[1]
                     if name in overrides else best)
            origins[name] = (base, best, other, base+overrides[name] if name in overrides else best)
            runs[name] = bursts(np.unique(g.sss))
        # Raw tag-on, fitted, alternative and alternative including failed clocks.
        for fit in [0, 1, 2, 3]:
            search(rows, tracks, runs, origins, fit)
