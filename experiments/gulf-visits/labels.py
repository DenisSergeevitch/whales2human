"""2010-2013 only: does the answer depend on what counts as the end of a visit?"""
import sys
import numpy as np
from gulf_visits import *

rng = np.random.default_rng(397)
G = {s: (N[:CUT], C[:CUT]) for s, (N, C) in read(sys.argv[1]).items()}
RULES = {"3 h": {}, "1 h": dict(gap=12), "6 h": dict(gap=72), "3 h, unlabelled dropped": dict(drop0=True)}
ratios = lambda grids: [compare(table(grids, False, **k))[0] for k in RULES.values()]
real = np.array(ratios(G))
print("real ratios", {k: round(float(np.exp(x)), 2) for k, x in zip(RULES, real)})
v = table(G, False)
for c, name in ((SMALL, "small"), (LARGE, "large")):
    share, span = [], []
    for s, L, site in v[v[:, 1] == c][:, [0, 2, 6]]:
        N, C = (x[s:s + L] for x in G[SITES[site]])
        on = N > 0
        share.append((C[on] == 0).mean())
        lab = np.flatnonzero(C)
        span.append((lab[-1] - lab[0] + 1) / L)
    print(name, "visits: slots with clicks but no label %.0f%% (mean), labelled part of the visit %.0f%% (mean)" % (100 * np.mean(share), 100 * np.mean(span)))
# Small visits renamed large, same number per site. Real large labels get a code of their own: visits that
# begin with one leave the comparison, and one inside another visit still ends it.
fake, left = [], []
for _ in range(200):
    H = {}
    for s, site in enumerate(SITES):
        N, C = G[site][0], G[site][1].copy()
        C[C == LARGE] = 8
        w = v[(v[:, 6] == s)]
        i = rng.choice(np.flatnonzero(w[:, 1] == SMALL), (w[:, 1] == LARGE).sum(), replace=False)
        for a, L in w[i][:, [0, 2]]:
            part = C[a:a + L]
            part[part == SMALL] = LARGE
        H[site] = N, C
    fake.append(ratios(H))
    t = table(H, False)
    left.append([(t[:, 1] == SMALL).sum(), (t[:, 1] == LARGE).sum()])
fake = np.array(fake)
print("in every draw, small and renamed visits:", np.unique(left, axis=0).tolist())
for j, k in enumerate(RULES):
    print(f"{k}: renamed small visits give {np.exp(np.nanmedian(fake[:, j])):.2f}, middle 95% {np.exp(np.nanpercentile(fake[:, j], 2.5)):.2f} to {np.exp(np.nanpercentile(fake[:, j], 97.5)):.2f}")
swing = lambda x: x[..., 3] - x[..., 0]
f = swing(fake)
print("change from dropping unlabelled clicks: real x%.2f, renamed median x%.2f, highest x%.2f, as large in %d of %d" % (np.exp(swing(real)), np.exp(np.nanmedian(f)), np.exp(np.nanmax(f)), (f >= swing(real)).sum(), np.isfinite(f).sum()))
