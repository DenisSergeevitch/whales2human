"""After the score of 2024: the likeness comes from whales on one side of the recorder. Is it one whale heard twice, or bent sound? No vote.

    python3 sides.py WORK [WORK ...]        WORK of together.py track, with its clicks

1. One whale and its echo from a wall click at the same moments but for one delay. together.py leaves out pairs with 40% of such clicks. Here the share is given for every pair that is left,
   beside the share by chance: the same two tracks with one moved by 20 to 60 s, where no echo comes from.
2. Water that bends the sound moves the bearing of a far whale more than that of a near one, swimming the other way round. A whale that is heard steeply is near. So the pairs are
   split by how steep the flatter one of the two is. Many whales hunt about as deep as the array stands, so a flat click can come from a near whale too, a steep one hardly from a far one."""
import pickle
import sys
from pathlib import Path

import numpy as np

import archive as A
import box
import runs_needed as R
import together as T
from together import L, far


def share(a, b, shift=0.0, most=8.0, width=0.02):
    """largest share of the clicks of the poorer track that match the other one at a single delay, middle of the minutes. echo() of together.py asks whether it is 40%"""
    b, out = b + shift, []
    for s in np.arange(max(a[0], b[0]) if len(a) and len(b) else 0, min(a[-1], b[-1]) if len(a) and len(b) else 0, 60.0):
        p, q = a[(a >= s) & (a < s + 60)], b[(b >= s - most) & (b < s + 60 + most)]
        inside = ((b >= s) & (b < s + 60)).sum()
        if min(len(p), inside) < 12:
            continue
        d = q[None] - p[:, None]
        near, late, hits = abs(d) < most, np.broadcast_to(p[:, None] - s, d.shape), 0
        for slope in np.arange(-5, 6) * 3e-4:
            e = np.sort((d - slope * late)[near])
            hits = max(hits, (np.searchsorted(e, e + width) - np.arange(len(e))).max(initial=0))
        out.append(hits / min(len(p), inside))
    return np.median(out) if out else np.nan


def look(work):
    r = pickle.load(open(work / "together.pkl", "rb"))
    box.use(A.PLACES[r["place"]])
    cal, out = r["cal"], []
    parts = dict(T.blocks(work))
    for stamp, whales in r["files"].items():
        if len(whales) < 2:
            continue
        rec = T.name(r["place"], stamp)
        d, u = L.directions(T.rows(parts[stamp]), cal, box.SNR)
        keep = d[:, 8] < far.KHZ
        d, u = d[keep], u[keep]
        t, az, el = d[:, 0], far.turn(box.bearing(u, cal["up"])), np.degrees(np.arcsin(np.clip(u @ cal["up"], -1, 1)))
        own = [T.clicks(t, az, w) for w in whales]
        high = []
        for w in whales:
            m = (t > w[0, 0] - 30) & (t < w[-1, 0] + 30)
            m[m] = abs(far.turn(az[m] - np.interp(t[m], w[:, 0], w[:, 1]))) < T.HALF
            high.append(np.median(el[m]) if m.any() else np.nan)
        for i in range(len(whales)):
            for j in range(i):
                _, x = far.pairs({rec: [whales[i], whales[j]]})
                if len(x):
                    chance = np.nanmedian([share(own[i], own[j], s) for s in (-60, -40, -20, 20, 40, 60)])
                    out.append((rec, i, j, abs(float(far.turn(x[0, 3] - x[0, 4]))), x[0, 0] * x[0, 1] * x[0, 2], share(own[i], own[j]), chance, high[i], high[j]))
    return out, {T.name(r["place"], k): v for k, v in r["files"].items()}


def judged(rows, name, reps=10000):
    """score of these pairs, and how often turned whales reach it"""
    y = np.array([r[4] for r in rows])
    who = [(name[r[0][0], r[1]], name[r[0][0], r[2]]) for r in rows]
    n = {w: k for k, w in enumerate(sorted({w for p in who for w in p}))}
    a, b = np.array([[n[p], n[q]] for p, q in who]).T
    s = np.random.default_rng(4).choice(np.array([-1, 1], np.int8), (reps, len(n)))
    return f"{y.sum() / abs(y).sum():+.2f}, reached by turned whales in {((s[:, a] * s[:, b]) @ y >= y.sum() - 1e-9).mean():.2%}, {len(rows)} pairs"


def main(works):
    rows, files = [], {}
    for w in works:
        a, b = look(Path(w))
        rows += a
        files.update(b)
    name = R.chains(files)
    print("all pairs:", judged(rows, name))
    gap, y, sh, by = (np.array([r[k] for r in rows]) for k in (3, 4, 5, 6))
    print("\nShare of clicks that match at one delay, middle of the pairs, beside chance")
    for lo, hi in ((12, 20), (20, 30), (30, 60), (60, 181)):
        k = (gap >= lo) & (gap < hi) & np.isfinite(sh) & np.isfinite(by)
        print(f"  {lo:3d} to {min(hi, 180):3d} degrees: {np.median(sh[k]):.0%} and {np.median(by[k]):.0%}, highest tenth from {np.percentile(sh[k], 90):.0%} and {np.percentile(by[k], 90):.0%}, {k.sum()} of {((gap >= lo) & (gap < hi)).sum()} pairs")
    limit = np.nanpercentile(by, 90)
    print(f"  only pairs with a share below {limit:.0%}, which nine of ten have by chance:", judged([r for r in rows if r[5] < limit], name))
    low = np.array([min(abs(r[7]), abs(r[8])) for r in rows])
    print("\nBy how steeply the click of the flatter one of the two comes in, from above or below")
    q = np.array([0, 2, 5, 90])
    for lo, hi in zip(q[:-1], q[1:]):
        print(f"  {lo:.0f} to {hi:.0f} degrees:", judged([r for r, h in zip(rows, low) if lo <= h <= hi], name))
    print("\nThe same, whales less than 60 degrees apart")
    for lo, hi in zip(q[:-1], q[1:]):
        print(f"  {lo:.0f} to {hi:.0f} degrees:", judged([r for r, h in zip(rows, low) if lo <= h <= hi and r[3] < 60], name))
    b = [abs(far.drift(w)[1]) for v in files.values() for w in v]
    print(f"\nA whale moves by {np.median(b):.3f} degrees a minute in the middle, one of ten by more than {np.percentile(b, 90):.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
