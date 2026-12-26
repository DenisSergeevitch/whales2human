"""After the score. Why do the two programs differ? The planned score by its own chance, but with other parts. near.py GOC"""
import sys
import numpy as np
import depth_minutes as d
Z, G = d.load(sys.argv[1]), d.tracks.load(sys.argv[1] + "/gps.csv"); Z = {k: v for k, v in Z.items() if k in G}
rng = np.random.default_rng(5)
f = np.load
N, D = d.news(Z)
def bend(Z):
    """second difference in place of the forecast"""
    N = {}
    for k, (t, z) in Z.items():
        N[k] = []
        for _, i, j, a in D[k]:
            s = np.arange(int(np.ceil((i + 120) / 60)) * 60, j - 120, 60)
            N[k].append({int(q): float(z[a + q + 120] - 2 * z[a + q] + z[a + q - 120]) for q in s})
    return N
B = bend(Z)
for name, X in (("news", N), ("second difference", B)):
    for near in ((0, 5), (0, 300)):
        r, p, m, hi, n = d.test(d.tables(d.meets(D, N, G, near), X), rng, 1999)
        print(f"{name}, {near[0]} to {near[1]} km: {r:+.3f}, other dives {m:+.3f} (to {hi:+.3f}), p {p:.4f}, {n} minutes")
