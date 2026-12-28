"""After the score, no vote. The rule asks 180 and 360 s. What lies between, where most new whales are?

    python3 between.py"""
from multiprocessing import Pool

import numpy as np

import breaks as B
import new_ships as N
import recount as C

E = C.E
LAGS = range(180, 390, 30)


def lags_of_whales(paths=E.INSIDE):
    """seconds from the middle of the hunters' windows to the middle of the new whale's, one for each case of elsewhere.py, in its order"""
    out = []
    for site, hour, W in E.load([E.HERE.parent / f"{x}.csv.gz" for x in paths]):
        one = E.cases([(site, hour, W)])
        k = 0
        for i, w in enumerate(W):
            s, b = w[0]
            new = w[w[:, 0] <= s + 600]
            if s < E.QUIET or len(new) < E.LEAST:
                continue
            middles, again = [], False
            for j, v in enumerate(W):
                if j == i or v[0, 0] >= s:
                    continue
                if v[-1, 0] < s + E.STAYS:
                    again |= abs(E.turn(v[-1, 1] - b)) < E.LOST
                    continue
                old = v[(v[:, 0] >= s - E.BACK) & (v[:, 0] <= s - E.BEFORE)]
                if len(old) >= E.LEAST and abs(E.turn(v[np.argmin(abs(v[:, 0] - s)), 1] - b)) >= E.APART:
                    middles.append(old[:, 0].mean())
            if middles and not again:
                assert len(middles) == len(one[k][3])
                out.append(new[:, 0].mean() - np.mean(middles))
                k += 1
        assert k == len(one)
    return np.array(out)


def matched(rows, lag, n, rng):
    """each recording gets two stretches as far apart as its hunters and its new whale, to the nearest half minute"""
    W = C.WHALES
    near = np.clip(np.round(np.bincount(W.rec, lag) / np.bincount(W.rec) / 30) * 30, 180, 360).astype(int)
    j = np.stack([o[rng.integers(len(o), size=n)] for o in W.other], 1)
    before, after = np.zeros((n, len(near))), np.zeros((n, len(near)))
    for g in np.unique(near):
        V = C.pairs(rows, g)[0]
        k = rng.integers(len(V), size=(n, (near == g).sum()))
        before[:, near == g], after[:, near == g] = V[k, 0], V[k, 1]
    return (W.like(j, before[:, W.rec], after[:, W.rec]) >= W.real).mean()


def drawn_again(rows, rng):
    """the same number of passages, drawn with repeats"""
    by = {}
    for r in rows:
        by.setdefault((r["recorder"], r["recording"], r["ship"]), []).append(r)
    by = list(by.values())
    return [r | {"ship": f"{r['ship']}.{i}"} for i, k in enumerate(rng.integers(len(by), size=len(by))) for r in by[k]]


def noise(n=3000):
    """likeness of two stretches of one passage when the heard direction has errors only, a new one every five seconds"""
    rng, t, starts = np.random.default_rng(0), np.arange(2.5, 600, 5), np.arange(0, 600, 30)
    both = {g: [] for g in (180, 210, 240)}
    for _ in range(n):
        m = B.D.medians(t, rng.normal(size=len(t)), starts)
        slope = lambda s: B.D.drift(starts[(starts >= s) & (starts < s + 180)], m[(starts >= s) & (starts < s + 180)])
        for g in both:
            both[g].append((slope(0), slope(g)))
    return ", ".join(f"{g} s {np.corrcoef(np.array(v).T)[0, 1]:+.2f}" for g, v in both.items())


if __name__ == "__main__":
    print("errors of hearing alone, likeness of two stretches:", noise())
    lag = lags_of_whales()
    print(f"{len(lag)} new whales: from the middle of the hunters' windows to the middle of its own {np.median(lag):.0f} s, half of them {np.percentile(lag, 25):.0f} to {np.percentile(lag, 75):.0f}, 95% below {np.percentile(lag, 95):.0f}")
    jobs = [(f, n) for f in ("ours", "all") for n in sorted(B.D.passages(N.GULF / f))]
    with Pool(5) as pool:
        got = dict(zip(jobs, pool.map(B.fitted, jobs, chunksize=1)))
    used = N.recordings(N.GULF / "all")
    new = B.cut([p for (f, _), P in got.items() if f == "ours" for p in P if p[:2] not in used], every=30)
    old = B.cut([p for (f, _), P in got.items() if f == "all" for p in P], every=30)
    for title, rows in (("new ships", new), ("old ships", old), ("new and old", new + old)):
        print(title)
        for g in LAGS:
            V, who = C.pairs(rows, g)
            rng = np.random.default_rng(g)
            print(f"  {g} s: {len(V):3d} pairs in {who.max() + 1:2d} passages, alike {B.alike(V):+.2f}, whales reached in {C.WHALES.share(V, 20000, rng):5.1%}, drawn again {C.WHALES.redrawn(V, who, 200, 1000, rng):5.1%}", flush=True)
        rng = np.random.default_rng(7)
        x = [matched(drawn_again(rows, rng), lag, 1000, rng) for _ in range(200)]
        print(f"  each new whale by its own time: reached in {matched(rows, lag, 20000, rng):.1%}, drawn again {np.percentile(x, 95):.1%}", flush=True)
