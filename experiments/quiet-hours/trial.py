"""Gate G3: 20 cases of the trial year drawn by lot, as click plots, with the evenness of the listener's clicks and gaps that repeat exactly.

    python3 trial.py WORK NAME OUT.png [N SEED]"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import table as T


def uneven(x):
    """Middle relative change from one usual interval to the next"""
    d = np.diff(x)
    ok = (d > 0.25) & (d < 1.6)
    k = ok[1:] & ok[:-1]
    return np.median(abs(np.diff(d))[k] / d[1:][k]) if k.sum() > 4 else np.nan


def main(work, name, out, n=20, seed=4):
    R, B, L = T.load(Path(work), name.split(","))
    C = [(r, v, c, bt) for (k, r), b in sorted(B.items()) if k == 0 for v in T.beginnings(b, R[r]) for w, c, bt, *_ in L[k, r] if w == "listener"]
    print(len(C), "cases")
    pick = np.sort(np.random.default_rng(seed).permutation(len(C))[:n])
    fig, ax = plt.subplots(len(pick), 2, figsize=(22, 2.1 * len(pick)), gridspec_kw=dict(width_ratios=[3, 1]))
    even = []
    for a, i in zip(ax, pick):
        r, v, c, bt = C[i]
        path = next(p for m in name.split(",") for p in [Path(work) / m / "clicks" / f"{r}.npz"] if p.exists())
        t, az, snr, low, _ = T.located(path)
        m = (t > v["begin"] - 75) & (t < v["begin"] + 75)
        a[0].scatter(t[m] - v["begin"], az[m], s=2 + np.clip(snr[m] - 8, 0, 30) / 2, c=low[m], cmap="coolwarm", vmin=0, vmax=1)
        for y, q in ((v["bearing"], "r"), (c, "g")):
            a[0].axhspan(y - 6, y + 6, color=q, alpha=.12)
        a[0].axvline(0, color="k", lw=.5)
        a[0].set_ylim(-180, 180), a[0].set_xlim(-75, 75)
        x = np.sort(t[abs(T.turn(az - c)) < 6])
        d, u = np.diff(x), uneven(x)
        rng = np.random.default_rng(0)
        rand = np.median([uneven(np.sort(rng.uniform(x[0], x[-1], len(x)))) for _ in range(20)])
        even.append(u)
        a[1].plot(x[1:] - v["begin"], d, "g.", ms=3)
        s = np.sort(t[(abs(T.turn(az - v["bearing"])) < 6) & (low > .55)])
        a[1].plot(s[1:] - v["begin"], np.diff(s), "r.", ms=3)
        a[1].set_ylim(0, 9), a[1].set_xlim(-250, 250)
        a[0].set_ylabel(f"{i}", rotation=0)
        print(f"{i:5d} {r} begin {v['begin']:.1f} row {v['clicks']:.0f} clicks gap {v['gap']:.2f} scatter {v['scatter']:.3f} at {v['bearing']:.0f}; listener at {c:.0f}, {len(x)} clicks, beat {bt:.2f}, uneven {u:.3f} (random {rand:.2f})")
    print("listeners with a change from interval to interval under 0.10:", sum(e < .1 for e in even), "of", len(even))
    fig.tight_layout()
    fig.savefig(out, dpi=55)


if __name__ == "__main__":
    main(*sys.argv[1:4], *map(int, sys.argv[4:]))
