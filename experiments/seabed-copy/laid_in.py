#!/usr/bin/env python3
"""Do we get back what was put in? Copies of known height are laid into real clicks where the bottom cannot be, 14 to 19 ms after the click. They move, and only as many clicks get one as are the whale's own. Then they are searched and measured as the real ones.

    python3 laid_in.py laid.pkl WHALES clicks/....npz [...]          one region only
    python3 laid_in.py table laid*.pkl > laid_in.txt
"""
import pathlib, pickle, sys
import numpy as np
import region
from first_return import share
from pairs import VS, axis, shares
from way import ZERO, follow, smooth, table
from whales import F0, chains, minutes

HEIGHTS = .03, .06, .12, .25


def lay(x, c, rate, h, path, rng):
    """Adds h times the click's own likeness at the delay path[0], drift path[1] ms a minute, right way up or upside down."""
    n = len(c); m = int(.45 * rate / 1e3); own = np.concatenate([np.conj(c[:, m:0:-1]), c[:, :m + 1]], 1); y = c.copy(); q = 2j * np.pi * F0 / rate; turn = rng.choice([1, -1])
    for i in np.nonzero(rng.random(n) < x["pure"])[0]:
        o = (path[0] + path[1] * x["u"][i]) * rate / 1e3; k = int(np.floor(o)); f = o - k; s = np.zeros(2 * m + 2, "c8"); s[:-1] += (1 - f) * np.exp(-q * f) * own[i]; s[1:] += f * np.exp(q * (1 - f)) * own[i]
        if k - m > 0 and k + m + 2 < c.shape[1]: y[i, k - m:k + m + 2] += h * turn * s
    return y


if __name__ == "__main__":
    if sys.argv[1] == "table":
        R = list({r[:3]: r for f in sys.argv[2:] for r in pickle.load(open(f, "rb"))}.values()); print("way found: score 2 or more, and within .2 ms of the true one in 60% of the minutes or more\n\nrecordings     whales   way found   measured / put in, for a height of " + ", ".join(map(str, HEIGHTS)))
        for d in [*sorted({region.deployment(r[0]) for r in R}), "Gulf", "Pacific"]:
            Q = [r for r in R if d == region.deployment(r[0]) or d == ("Pacific" if region.pacific(r[0]) else "Gulf")]; print(f"{d:14s} {len({r[:2] for r in Q}):6d} {np.mean([r[3] >= 2 and r[4] >= .6 for r in Q]):11.2f}   " + "  ".join(f"{np.median([r[5] / h for r in Q if r[2] == h]):5.2f}" for h in HEIGHTS))
        sys.exit()
    out = []
    for f in sys.argv[3:]:
        rng = np.random.default_rng(1); X, rate = minutes(f); C = chains(X); rng.shuffle(C); D = axis(rate)[2]
        for n, c in enumerate(C[:int(sys.argv[2])]):
            for h in HEIGHTS:
                v = rng.uniform(.03, .2) * rng.choice([-1, 1]); T = np.array([X[j]["mid"] for j in c]); path = np.clip(rng.uniform(15.2, 17.8) + v * (T - T.mean()), 14.2, 18.8); M = []
                for j, d in zip(c, path): E, N = shares(X[j], lay(X[j], X[j]["c"], rate, h, (d, v), rng), rate); M.append(dict(E=E, N=N, mid=X[j]["mid"], ms=X[j]["ms"], way=X[j]["way"]))
                w = follow(np.where(D >= 13.7, np.maximum(table(M, region.depth(f), 99., D), -3.5), -60.), M, D); w.update(M=M, still=np.maximum(np.quantile(np.array([smooth(m["E"][ZERO]) for m in M]), .4, 0), 0)); right = np.mean(np.abs(w["D"] - path) < .2); w["v"] = np.full(len(M), int(np.argmin(np.abs(VS - v))))
                out.append((pathlib.Path(f).stem, n, h, w["score"], right, float(np.sqrt(max(np.mean([share(w, i, d, D)[0] for i, d in enumerate(path)]), 0)))))
    pickle.dump(out, open(sys.argv[1], "wb"))
