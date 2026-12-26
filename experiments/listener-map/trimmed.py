"""Chosen after the first map failed its check. trimmed.py S06 clall.txt retag.csv

1. The map again without rests and dives that the whale's own forecast cannot describe: forecast events adding up to more than 5,
   which a sound forecast reaches in fewer than 1 in 100.
2. How many dates like these six would show a twofold or threefold rise in departures and turns, cell by cell (both versions).
3. The 10 m bounds again without each date.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import data as d
import listener_map as m
import power

DAYS, N = sorted({t[:8] for t in d.ADD}), 400


def trim():
    out = []
    for q in (0, 1):
        for t, L in m.G["L"][q].items():
            bad = [n for n in set(L["n"]) if L["p"][L["n"] == n].sum() > 5]
            keep = ~np.isin(L["n"], bad)
            out += [f"{t} {m.MOVES[q]}: 1 of {len(set(L['n']))}, forecast {L['p'][L['n'] == n].sum():.0f}, happened {int(L['y'][L['n'] == n].sum())}" for n in bad]
            for k in list(L):
                L[k] = L[k][keep]
    return out


def start(a, cut):
    m.load(*a)
    if cut:
        trim()


def dates_needed(null, R, q, c, rng):
    """smallest of 6, 12, 24 ... 384 dates at which sums of independent slid copies pass |z| 1.96 in 80%"""
    u0, u1 = null[:, q, 0, c], R[:, q, 0, c]
    for k in (1, 2, 4, 8, 16, 32, 64):
        z0 = u0[rng.integers(0, len(u0), (4000, k))].sum(1)
        z1 = u1[rng.integers(0, len(u1), (4000, k))].sum(1)
        if np.mean(np.abs(z1 - z0.mean()) > np.quantile(np.abs(z0 - z0.mean()), .95)) >= .8:
            return 6 * k
    return 999


def main():
    a = tuple(sys.argv[1:])
    m.load(*a)
    rng = np.random.default_rng(6)
    for cut in (False, True):
        if cut:
            print("\nWITHOUT rests and dives that the own forecast cannot describe:", "; ".join(trim()))
        real = np.array([m.cells(q, None)[:2] for q in range(5)])
        with ProcessPoolExecutor(8, initializer=start, initargs=(a, cut)) as ex:
            null = m.table(ex)
            J = [(q, c, v) for q in (0, 1) for c in range(9) for v in (np.log(2), np.log(3))]
            R = np.array(list(ex.map(power.world, [(n, *j) for j in J for n in range(N)], chunksize=50))).reshape(18, 2, N, 5, 2, 9)
            if cut:
                worst = np.zeros((3, 9))
                for day in DAYS:
                    keep = [x for x in DAYS if x != day]
                    b, se, *_ = m.summary(np.array([m.cells(q, None, days=keep)[:2] for q in range(5)]), m.table(ex, 299, days=keep))
                    worst = np.maximum(worst, (np.abs(b) + 1.96 * se)[2:])
        b, se, z, p, top, crit = m.summary(real, null)
        z0 = null[:, :, 0] / np.sqrt(null[:, :, 1] + 1e-9)
        k = np.unravel_index(np.abs(z).argmax(), z.shape)
        print(f"{'trimmed' if cut else 'as planned'}: largest {d.CUES[k[1]]} / {m.MOVES[k[0]]}, |z| {abs(z[k]):.2f}, needed {crit:.2f}, p of the whole map {top:.4f}")
        print("   cell: z, p; share of threefold rises found; dates needed for a twofold / a threefold rise")
        for i in range(18):
            q, c = i // 9, i % 9
            s = power.scaled(R[i, 1], z0.mean(0), z0.std(0))[:, q, c]
            print(f"   {m.MOVES[q][:18]:18s} {d.CUES[c]:27s} {z[q, c]:+.2f} {p[q, c]:.3f}   {np.mean(np.abs(s) > 1.96):4.0%}   {dates_needed(null, R[i, 0], q, c, rng):3d} / {dates_needed(null, R[i, 1], q, c, rng):3d}")
    print("\n10 m bounds, widest edge of the 95% interval when any one date is left out")
    for q in range(3):
        print("   " + m.MOVES[q + 2] + ": " + ", ".join(f"{d.CUES[c]} {worst[q, c]:.0f} m" for c in range(9)))


if __name__ == "__main__":
    main()
