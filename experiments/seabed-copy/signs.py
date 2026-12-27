#!/usr/bin/env python3
"""Does noise turn a sign over? Copies of a known sign are laid into real clicks where the bottom cannot be, 14 to 19 ms after them, and read back with the rule of first_return.py.

    python3 signs.py signs.pkl SEED clicks/g_....npz [...]
    python3 signs.py table signs*.pkl > signs.txt
"""
import pathlib, pickle, sys
import numpy as np
from first_return import tone
from pairs import VS
from whales import F0, chains, minutes

HEIGHTS = .06, .12, .2


def lay(x, c, rate, h, path, turn, rng):
    """As in laid_in.py, but with the same sign in all minutes of a whale."""
    n = len(c); m = int(.45 * rate / 1e3); own = np.concatenate([np.conj(c[:, m:0:-1]), c[:, :m + 1]], 1); y = c.copy(); q = 2j * np.pi * F0 / rate
    for i in np.nonzero(rng.random(n) < x["pure"])[0]:
        o = (path[0] + path[1] * x["u"][i]) * rate / 1e3; k = int(np.floor(o)); f = o - k; s = np.zeros(2 * m + 2, "c8"); s[:-1] += (1 - f) * np.exp(-q * f) * own[i]; s[1:] += f * np.exp(q * (1 - f)) * own[i]
        if k - m > 0 and k + m + 2 < c.shape[1]: y[i, k - m:k + m + 2] += h * turn * s
    return y


if __name__ == "__main__":
    if sys.argv[1] == "table":
        O = [o for f in sys.argv[2:] for o in pickle.load(open(f, "rb"))]; print(f"{len({o[0] for o in O})} recordings of the Gulf. Sure: |up| of .6 or more\n\nheight laid in   minutes   readings   sure   right   wrong")
        for h in HEIGHTS:
            for n in (3, 5, 8): Q = [o for o in O if o[1] == h and o[2] == n]; S = [o for o in Q if abs(o[4]) >= .6]; r = sum(o[4] * o[3] > 0 for o in S); print(f"{h:14.2f} {n:9d} {len(Q):10d} {len(S):6d} {r:7d} {len(S) - r:7d}")
        print("all", sum(o[1] > 0 for o in O), "readings, wrong", sum(o[1] > 0 and o[4] * o[3] < 0 for o in O)); sys.exit()
    out = []; rng = np.random.default_rng(int(sys.argv[2]))
    for f in sys.argv[3:]:
        X, rate = minutes(f); C = [c for c in chains(X) if len(c) >= 3]; rng.shuffle(C)
        for c in C[:4]:
            for h in (0, *HEIGHTS):
                turn = int(rng.choice([1, -1])); v = rng.uniform(.03, .3) * rng.choice([-1, 1]); T = np.array([X[j]["mid"] for j in c]); path = np.clip(rng.uniform(15.2, 17.8) + v * (T - T.mean()), 14.2, 18.8); Z, G = [], []
                for j, d in zip(c, path):
                    x = X[j]; y = lay(x, x["c"], rate, h, (d, v), turn, rng) if h else x["c"]; z, p, _ = tone(y, x["u"], VS[np.argmin(np.abs(VS - v))], d + rng.normal(0, .04), rate); Z.append(z); G.append(np.sqrt((np.abs(y[:, int((p - .3) * rate / 1e3):int((p + .3) * rate / 1e3)]) ** 2).mean() / len(y)))
                Z, G = np.array(Z), np.array(G)
                for n in (3, 5, 8):
                    for a in range(0, len(c) - n + 1, n):
                        z, g = Z[a:a + n], G[a:a + n]; o = np.abs(z) > 2.5 * g
                        if o.sum() >= 3: out.append((pathlib.Path(f).stem, h, n, turn, float(np.real((z[o] / g[o]).sum() / (np.abs(z[o]) / g[o]).sum())), int(o.sum())))
    pickle.dump(out, open(sys.argv[1], "wb"))
