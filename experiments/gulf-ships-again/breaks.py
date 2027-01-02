"""Tries to break the result of plan.md, no vote. The passages are fitted once, then cut into stretches in other ways.

    python3 breaks.py"""
import datetime
import sys
from multiprocessing import Pool

import numpy as np

import new_ships as N
import recount as C

D, INSIDE = N.D, ("AE22023-705", "AEON4JOB-929", "AEON5WIB-696")


def fitted(job):
    """for each passage: name, recording, ship, starts of the minutes, medians of heard minus true and of three misplaced ships"""
    folder, name = job
    P = D.passages(N.GULF.parent if folder == "south" else N.GULF / folder)[name]
    v, off, back = D.settle(P)
    good = [p for p, r in zip(P, off) if np.median(abs(r)) < D.MISS]
    if 0 < len(good) < len(P):
        v, off, back = D.settle(good)
    out = []
    for p, r, b in zip(good, off, back):
        t = p[2]
        starts = np.arange(t[0] // 30 * 30, t[-1], 30)
        true = D.ship_at(p, *v[1:4], b)
        moved = [D.turned(D.ship_at(p, v[1] + e, v[2] + n, v[3] + c, b) - true) for e, n, c in ((D.OFF_PLACE, 0, 0), (0, D.OFF_PLACE, 0), (0, 0, D.OFF_CLOCK))]
        heard = np.degrees(np.unwrap(np.radians(r)))
        out.append((name, p[1], p[0], starts, [D.medians(t, y, starts) for y in (heard, *moved)]))
    return out


def cut(F, jump=3.0, every=180):
    """rows as in stretches.csv"""
    rows = []
    for name, recording, ship, starts, M in F:
        ok = np.flatnonzero(~np.isnan(M[0]))
        if len(ok) < D.MEDIANS:
            continue
        for s in np.arange(starts[ok[0]], starts[ok[-1]], every):
            k = ok[(starts[ok] >= s) & (starts[ok] < s + D.LONG)]
            if len(k) >= D.MEDIANS and abs(np.diff(M[0][k])).max() < jump:
                d = [D.drift(starts[k], m[k]) for m in M]
                rows.append(dict(recorder=name, recording=recording, ship=str(ship), from_s=int(s) + 30, left_over=d[0], by_wrong_place=float(np.linalg.norm(d[1:]))))
    return rows


def alike(V):
    return (V[:, 0] * V[:, 1]).sum() / np.sqrt((V[:, 0] ** 2).sum() * (V[:, 1] ** 2).sum())


def alike_range(V, who, rng):
    by = [np.flatnonzero(who == p) for p in np.unique(who)]
    return np.percentile([alike(V[np.concatenate([by[i] for i in rng.integers(len(by), size=len(by))])]) for _ in range(4000)], [2.5, 97.5])


def show(name, rows, lags=C.LAGS):
    line = []
    for lag in lags:
        V, who = C.pairs(rows, lag)
        rng = np.random.default_rng(lag)
        lo, hi = alike_range(V, who, rng)
        line.append(f"{lag} s: {len(V):3d} pairs in {who.max() + 1:2d}, alike {alike(V):+.2f} ({lo:+.2f} to {hi:+.2f}), whales reached in {C.WHALES.share(V, 20000, rng):5.1%}, drawn again {C.WHALES.redrawn(V, who, 200, 1000, rng):5.1%}")
    print(f"  {name:42s} " + " | ".join(line), flush=True)


def once(rows):
    """of each ship and day the recording with most stretches, the earlier one if there are two"""
    n = {}
    for r in rows:
        n.setdefault((r["recorder"], r["ship"], r["recording"][:8]), {}).setdefault(r["recording"], []).append(r)
    return [r for v in n.values() for r in v[min(v, key=lambda k: (-len(v[k]), k))]]


if __name__ == "__main__":
    jobs = [(f, n) for f in ("ours", "all") for n in sorted(D.passages(N.GULF / f))]
    with Pool(5) as pool:
        got = dict(zip(jobs, pool.map(fitted, jobs, chunksize=1)))
    used = N.recordings(N.GULF / "all")
    new = [p for (f, _), P in got.items() if f == "ours" for p in P if p[:2] not in used]
    old = [p for (f, _), P in got.items() if f == "all" for p in P]
    for title, F in (("new ships alone", new), ("new and old together", new + old)):
        print(title)
        show("as planned", rows := cut(F))
        show("one passage a ship and day", once(rows))
        for jump in (2.0, 5.0):
            show(f"jumps of less than {jump:.0f} degrees", cut(F, jump))
        for name in sorted({r["recorder"] for r in rows}):
            show(f"without {name}", [r for r in rows if r["recorder"] != name])
    print("only inside the Gulf")
    show("new ships", [r for r in cut(new) if r["recorder"] in INSIDE])
    show("new and old", [r for r in cut(new) if r["recorder"] in INSIDE] + cut(old))
    print("stretches that begin at every half minute, by the time between them")
    for title, F in (("old ships", old), ("new ships", new)):
        rows, rng = cut(F, every=30), np.random.default_rng(0)
        for lag in range(180, 390, 30):
            V, who = C.pairs(rows, lag)
            lo, hi = alike_range(V, who, rng)
            print(f"  {title} {lag} s: {alike(V):+.2f} ({lo:+.2f} to {hi:+.2f}), {len(V)} pairs in {who.max() + 1} passages", flush=True)
