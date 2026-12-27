"""Assign the latest and fraction forecasts' savings to B turn events."""
import argparse
from pathlib import Path

import numpy as np

from .buzz_turn_recency import compare, ffi, level, plots, variants


def audit(data, tracks, curves, starts, offset):
    out, scores = compare(data, tracks, f"filled-black{offset}", False)
    savings = scores[:, [0]] - scores[:, [1, 3]]
    hits = np.zeros((len(out), 60), bool)
    missing = np.zeros(len(out), bool)
    for r in out[out.y == 1].itertuples():
        t = ffi.timing(tracks, r.B, r.b_row) - offset
        page, = [n for n, vs in curves[r.B]
                 if vs[1][0][0] <= t-240 and t+60 <= vs[1][0][-1]]
        center = t + r.peak
        buzz, left, right = starts[page]
        if left > center-30 or right < center+30:
            missing[r.Index] = True
            print("uncovered", r.B, r.b_row)
            continue
        lag = buzz-center
        local = lag[(lag >= -30) & (lag < 30)]
        rotated = (local[:, None] + np.arange(60) + 30) % 60 - 30
        hits[r.Index] = ((rotated >= -15) & (rotated < 15)).any(axis=0)
        print("turn", r.B, r.b_row, int(r.z), round(r.peak, 3), len(local),
              round(local[abs(local).argmin()], 3) if len(local) else "none",
              int(hits[r.Index, 0]), *savings[r.Index])
    broad = hits.any(axis=1)
    for key, g in [*out.groupby("pair"), ("all", out)]:
        h = hits[g.index]
        counts = h.sum(axis=0)
        weights = level.weights(g).to_numpy()[:, None]
        remain = (~h).T @ (weights*savings[g.index])
        print("audit", offset, key, len(g), g.y.sum(), missing[g.index].sum(),
              counts[0], int(g.z[h[:, 0]].sum()), counts.mean(), (counts >= counts[0]).sum(),
              *(weights*savings[g.index]).sum(axis=0), *remain[0], *remain.mean(axis=0),
              *(remain <= remain[0]+1e-12).sum(axis=0))
        other = g[(g.y == 1) & ~broad[g.index] & ~missing[g.index]]
        print("wide", offset, key, len(other), int(other.z.sum()),
              *(weights[~broad[g.index]]*savings[g.index[~broad[g.index]]]).sum(axis=0))
        if key != "all":
            keep = out[out.pair != key]
            print("without", key, *(
                level.weights(keep).to_numpy() @
                (savings[keep.index]*(~hits[keep.index, :1]))))


def run(path, pdf):
    original = level.load(path, True, level.TEST+[("255d",)])
    curves = ffi.load(pdf, original)
    tracks = variants(path, pdf, original)["filled"]
    frames = level.cases(tracks, level.TEST)
    starts = {}
    for group in curves.values():
        for n, _ in group:
            _, buzz, _, info = plots.page((pdf, n))
            starts[n] = buzz[:, 0], *info[-2:]
    for offset in (0, -3, 3):
        data = ffi.analyze(tracks, frames, curves, 6.1, True, offset, False)
        audit(data, tracks, curves, starts, offset)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    run(args.path, args.pdf)
