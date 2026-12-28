"""Why is the likeness smaller when whales are told apart by the bearing? By the angle between the two whales. Made after broken.py, no vote.

    python3 angles.py          # angles.txt

At the end the pairs of "ends only" are weighted to the waits, distances and angles of "both": like is then compared with like.

Rule of the second step ("ends"), of broken.py ("bearing"), and pairs that pass the first but not the second ("ends only")."""
import numpy as np

import again as G
import more as M
from leak import get

A = G.A
g = {k: np.array([float(q[k]) for q in G.ROWS]) for k in ("x0", "y0", "from0", "till0", "x1", "y1", "from1", "till1", "range")}
t0 = np.array([A.datetime.strptime(q["file"], "%Y%m%dT%H%M%S").timestamp() for q in G.ROWS])
rng = np.random.default_rng(10)


def every(what):
    out = []
    for s in A.SEASONS:
        _, y, c = get(s, what)
        Q = G.Later(s, "ends", -1e9)
        k = np.flatnonzero(np.array([q["deployment"] in A.SEASONS[s] for q in G.ROWS]))
        i, j = k[Q.i], k[Q.j]
        one, two = g["x1"][i] + 1j * g["y1"][i], g["x0"][j] + 1j * g["y0"][j]
        turn = abs(np.angle(one / two))
        most = G.FAST * (t0[j] + g["till0"][j] - t0[i] - g["from1"][i] + 1)
        across = .7 * np.minimum(abs(one), abs(two)) * np.where(turn < np.pi / 2, np.sin(turn), 1) > most + 100
        ends = abs(one - two) > most + G.SURE[s][np.digitize(np.maximum(g["range"][i], g["range"][j]), [2000, 2500, 3000, 3500])]
        e = np.cos(np.radians(Q.W.a[Q.i] - Q.W.a[Q.j])) if what == "sideways" else np.ones(len(i))
        ok = np.isfinite(y[Q.i]) & np.isfinite(y[Q.j])
        out.append(dict(u=y[Q.i][ok], v=y[Q.j][ok], e=e[ok], j=j[ok], day=np.char.add(s, Q.names[Q.day][ok].astype(str)), turn=np.degrees(turn)[ok], ends=ends[ok], bearing=across[ok], wait=Q.wait[ok], far=np.minimum(g["range"][i], g["range"][j])[ok]))
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}


def show(d, m, say):
    if m.sum() < 60:
        return print(f"  {say}: {m.sum()} pairs")
    _, j = np.unique(d["j"][m], return_inverse=True)
    names, k = np.unique(d["day"][m], return_inverse=True)
    w, u, v, e = 1 / np.bincount(j)[j], d["u"][m], d["v"][m], d["e"][m]
    a, b = np.bincount(k, w * e * u * v), np.bincount(k, w * e * e * (u * u + v * v) / 2)
    q = rng.integers(len(a), size=(A.REPS, len(a)))
    lo, hi = np.percentile(a[q].sum(1) / b[q].sum(1), [2.5, 97.5])
    print(f"  {say}: {a.sum() / b.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {m.sum()} pairs, {len(set(j))} later whales, {len(a)} days")


def matched(d):
    """ends only less both, in the same mix of wait, nearer distance and angle. Days drawn anew for both at once"""
    cell = np.digitize(d["wait"], [5, 12]) * 12 + np.digitize(d["far"], [1500, 2200, 3000]) * 3 + np.digitize(d["turn"], [60, 120])
    both, only = d["ends"] & d["bearing"], d["ends"] & ~d["bearing"]
    names, day = np.unique(d["day"], return_inverse=True)
    good = [c for c in range(36) if min((both & (cell == c)).sum(), (only & (cell == c)).sum()) >= 5]
    m = np.isin(cell, good)
    top, low = d["e"] * d["u"] * d["v"], d["e"] ** 2 * (d["u"] ** 2 + d["v"] ** 2) / 2
    T = {k: np.stack([np.bincount(day[s & (cell == c)], x[s & (cell == c)], len(names)) for c in good]) for k, s, x in (("bt", both, top), ("bl", both, low), ("ot", only, top), ("ol", only, low), ("bn", both, np.ones(len(top))), ("on", only, np.ones(len(top))))}
    draw = np.vstack([np.ones(len(names)), rng.multinomial(len(names), np.full(len(names), 1 / len(names)), A.REPS)])
    S = {k: v @ draw.T for k, v in T.items()}
    b = S["bt"].sum(0) / S["bl"].sum(0)
    r = S["bn"] / np.maximum(S["on"], 1e-9) * (S["on"] > 0)
    o = (r * S["ot"]).sum(0) / (r * S["ol"]).sum(0)
    say = lambda v: f"{v[0]:+.2f} ({np.nanpercentile(v[1:], 2.5):+.2f} to {np.nanpercentile(v[1:], 97.5):+.2f})"
    print(f"  matched, {(both & m).sum()} and {(only & m).sum()} pairs: both {say(b)}, ends only {say(o)}, ends only less both {say(o - b)}")


if __name__ == "__main__":
    for what in ("depth", "pace", "sideways"):
        d = every(what)
        print(what)
        show(d, d["ends"], "ends"), show(d, d["bearing"], "bearing"), show(d, d["ends"] & ~d["bearing"], "ends only"), show(d, d["ends"] & d["bearing"], "both")
        for lo, hi in ((0, 30), (30, 60), (60, 120), (120, 181)):
            show(d, d["ends"] & (d["turn"] >= lo) & (d["turn"] < hi), f"ends, {lo} to {min(hi, 180)} degrees apart")
        for lo, hi in ((0, 60), (60, 120), (120, 181)):
            show(d, d["bearing"] & (d["turn"] >= lo) & (d["turn"] < hi), f"bearing, {lo} to {min(hi, 180)} degrees apart")
        for say, m in (("both", d["ends"] & d["bearing"]), ("ends only", d["ends"] & ~d["bearing"])):
            print(f"  {say}: middle wait {np.median(d['wait'][m]):.0f} min, nearer whale {np.median(d['far'][m]):.0f} m, angle {np.median(d['turn'][m]):.0f} degrees")
        matched(d)
        for lo, hi in ((1, 5), (5, 12), (12, 45)):
            show(d, d["bearing"] & (d["wait"] >= lo) & (d["wait"] < hi), f"bearing, {lo} to {hi} min apart")
