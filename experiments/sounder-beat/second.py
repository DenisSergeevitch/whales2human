"""python3 second.py sounds/ heard.csv: the same beat by another way, without groups of three and without a last ping.

Pairs of sounds 540 to 556 ms apart are laid on the sounder's own clock of 3 s (the first count: first/second.py, 2.99989 s). A beat puts them all on one hand of the clock.
"""
import csv, os, sys
from math import lgamma, log
import numpy as np

H = {r['recording']: float(r['strength']) >= 25 for r in csv.DictReader(open(sys.argv[2]))}


def rare(k, m):
    """-log10 of the chance of k or more where m are expected (Poisson)."""
    if k <= m: return 0.
    i = np.arange(k, k + 400); v = i * log(m) - m - np.array([lgamma(j + 1) for j in i])
    return -(v.max() + log(np.exp(v - v.max()).sum())) / log(10)


same, out = 0, []
for name in sorted(H):
    z = np.load(os.path.join(sys.argv[1], name + '.npz')); t = z['t'][z['s'] >= 10]; best = 0.
    a, b = np.searchsorted(t, t + .540), np.searchsorted(t, t + .556)
    p = t[b > a]          # each first sound once. The first version took doubles out after the clock, which also takes out true pings on an exact clock
    for end in (45, 90, 180, 360, 600):
        q = p[p < end] % 3.
        if len(q) < 8: continue
        n = np.bincount((q / .012).astype(int), minlength=250); n = n + np.roll(n, -1)
        best = max(best, rare(int(n.max()), max(np.mean(n), .02)) - log(250 * 5) / log(10))
    out.append((best, name, H[name]))
for limit in (4, 6, 8, 10, 15):
    print(f"limit {limit}: beat by this way in {sum(b >= limit for b, *_ in out)}, by both {sum(b >= limit and h for b, _, h in out)}, only by this way {sum(b >= limit and not h for b, _, h in out)}, only by pings.py {sum(b < limit and h for b, _, h in out)}")
print('weakest with a beat by pings.py:', *[f'{n} {b:.1f}' for b, n, h in sorted(out) if h][:4], sep='\n  ')
print('strongest without:', *[f'{n} {b:.1f}' for b, n, h in sorted(out, reverse=True) if not h][:6], sep='\n  ')
