"""Exploratory paired replay of the two T-1930 depth outcomes only."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "strangers")]
import strangers as s
from runs import load


def pair(x, d, y, e):
    """Vectorise strangers.scores' last two outputs for identical matches."""
    overlap = (np.minimum(x[None, :, 1, None], y[:, None, :, 1])
               - np.maximum(x[None, :, 0, None], y[:, None, :, 0]))
    overlap /= np.minimum((x[:, 1]-x[:, 0])[None, :, None], (y[:, :, 1]-y[:, :, 0])[:, None, :])
    a, b = overlap.argmax(2), overlap.argmax(1)
    keep = (overlap.max(2) >= .5) & (np.take_along_axis(b, a, axis=1) == np.arange(len(x)))
    count = keep.sum(1)
    w, i = np.where(keep)
    j = a[w, i]
    z = (d[i]-d.mean(0))*(e[w, j]-e.mean(1)[w]) / (d.std(0)*e.std(1)[w]+1e-9)
    dif = abs(d[i]-e[w, j])
    far, n = np.zeros_like(dif), np.zeros(len(w))
    for p, q in ((i, j-1), (i, j+1), (i-1, j), (i+1, j)):
        ok = (p >= 0) & (p < len(d)) & (q >= 0) & (q < e.shape[1])
        far[ok] += abs(d[p[ok]]-e[w[ok], q[ok]])
        n += ok
    sums = np.zeros((len(y), 2, 2))
    np.add.at(sums, w, np.stack([z, far/n[:, None]-dif], axis=-1))
    return sums / np.where(count >= 2, count, np.nan)[:, None, None]


def cases(tags, apart, rng, limit=s.POOL):
    out = []
    while len(out) < limit:
        t, u = rng.choice(sorted(tags), 2, replace=False)
        x, d, left = tags[t]
        y, e, right = tags[u]
        offset = rng.uniform(-apart, apart)
        if min(left, right+offset) < s.SHARED:
            continue
        # Pass indices to altered so even its roll of depths is shared.
        idx = np.arange(len(y))
        draws = [(y, idx)] + [s.altered(y, idx, right, mode, rng)
                              for mode in s.NULLS for _ in range(s.DRAWS)]
        spans, orders = map(np.array, zip(*draws))
        out.append(pair(x, d, spans+offset, e[orders]))
    return np.array(out)


def cohort(runs, singles):
    tags = {}
    for t in singles:
        g = [h for h in runs[t] if h.gate]
        if len(g) < s.LEAST:
            continue
        x = np.array([(h.start, h.end) for h in g])/60
        length = g[0].last_mark/60-x[0, 0]
        if length >= s.SHARED:
            tags[t] = x-x[0, 0], np.log([(h.all, h.linear) for h in g]), length
    return tags


def compare(runs, singles):
    tags = cohort(runs, singles)
    print("T-1930 fixed tags, hunts", len(tags), sum(len(x) for x, _, _ in tags.values()))
    for apart in (10, 180):
        rng = np.random.default_rng(20261223)
        full = cases(tags, apart, rng)
        hits = []
        for _ in range(s.WORLDS):
            sample = full[rng.choice(len(full), s.PAIRS, replace=False)]
            mean = np.nanmean(sample, 0)
            null = mean[1:].reshape(len(s.NULLS), s.DRAWS, 2, 2)
            p = (1+(null >= mean[0]-1e-12).sum(1))/(s.DRAWS+1)
            hits.append(p <= .05)
        for mode, panel in zip(s.NULLS, np.swapaxes(hits, 0, 1)):
            old, new = panel[:, 0], panel[:, 1]
            print(apart, mode, "same/nearer, of 2000", old.sum(0), "to", new.sum(0),
                  "changed", (old != new).sum(0))


if __name__ == "__main__":
    compare(*load(Path(sys.argv[1])))
