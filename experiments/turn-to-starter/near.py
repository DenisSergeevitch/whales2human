"""How often does a faint train of another whale lie right beside the direction of a beginning? The rule is the reviewer's, made on the odd weeks after both halves had been scored. Run from the root of the repository

    python3 near.py run  CLICKS LIST.json BEFORE OUT.csv.gz JOBS     the search of gate.py at the same height, so many degrees to the left and to the right of each beginning
    python3 near.py tell RESULTS                                     RESULTS holds near.csv.gz and the tables of gate.py, beside.py and other.py"""
import json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, train
from gate import LIMIT, NAME, SPOT, rows, unit, week, write
from tracks import angle, recordings

COUNT, TOLD = (12, 16), (20, 30)                      # degrees along the arc: these give the background, those are told only


def one(a):
    b, folder, u = a; y, n, out = gate.before(folder, b), b["recording"], []
    for far in COUNT + TOLD:
        q = np.sin(np.radians(far / 2)) / np.cos(np.radians(b["height"])); turn = np.degrees(2 * np.arcsin(q)) if q < 1 else np.nan          # near the zenith there is no such place
        for side in (-1, 1):
            v = unit(b["bearing"] + side * turn, b["height"])
            if np.isfinite(turn) and (angle(u, v) < 6).sum() <= 3: s, t, off = train.find(y, train.axes(v, n), b["pace"]); out.append(dict(recording=n, begin=b["begin"], degrees=side * far, score=round(s, 2), off=round(off, 1)))
    return out


def run(clicks, list_, folder, out, jobs):
    B, T = json.load(open(list_))["beginnings"], {}; want = {b["recording"] for b in B}
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), NAME):
        if n in want: T[n] = t, u
    def u(b): t, v = T[b["recording"]]; return v[(t >= b["begin"] - 60) & (t < b["begin"])]
    with multiprocessing.Pool(int(jobs)) as pool: write(pathlib.Path(out), [r for x in pool.map(one, [(b, pathlib.Path(folder), u(b)) for b in B], chunksize=4) for r in x])


def tell(folder):
    folder = pathlib.Path(folder); key = lambda r: (r["recording"], round(float(r["begin"]), 2)); hit = lambda X: np.array([float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT for r in X], float); R = [r for r in rows(folder / "beginnings.csv.gz") if r["turned"] == "0"]; at = {key(r): i for i, r in enumerate(R)}
    N = rows(folder / "near.csv.gz"); H, E = rows(folder / "rhythm.csv.gz"), rows(folder / "beside.csv.gz"); num = lambda X, k: np.array([float(r[k] or "nan") for r in X]); f = hit(R); x, s, l = num(H, "rhythm"), num(H, "swapped"), num(H, "later"); x[np.isnan(s)] = np.nan; s[np.isnan(x)] = np.nan
    W = np.array([week(r["recording"]) for r in R]); by = [np.flatnonzero(W == w) for w in np.unique(W)]; g = np.random.default_rng(0); draws = [np.concatenate([by[i] for i in g.integers(len(by), size=len(by))]) for _ in range(4000)]; few, noisy, every = num(E, "clicks_all_sides") <= 5, num(E, "noisy_s") >= 10, np.arange(len(R))
    ci = lambda q: "{:.0f} to {:.0f}".format(*(100 * np.nanpercentile([q(d) for d in draws], (2.5, 97.5))))
    other = num(R, "listeners") > 0; kept = {}
    for name, k in (("all", f >= 0), ("not after a noise", ~noisy), ("at most 5 clicks from all sides", few), ("the same, not after a noise", few & ~noisy), ("with another followed whale", other), ("without one", ~other)):
        print(f"{name}, {k.sum()}: a faint train before {100 * f[k].mean():.0f}%")
        for what, some in (("12 and 16", COUNT), *((str(q), (q,)) for q in COUNT + TOLD)):
            c, n = np.zeros(len(R)), np.zeros(len(R)); X = [r for r in N if abs(int(r["degrees"])) in some]; i = np.array([at[key(r)] for r in X]); np.add.at(c, i, hit(X)); np.add.at(n, i, 1); back = lambda d: c[d[k[d]]].sum() / n[d[k[d]]].sum()
            def rest(d): b = back(d); return (f[d[k[d]]].mean() - b) / (1 - b)
            print(f"   {what} degrees to the side {100 * back(every):.1f}% ({ci(back)}) of {n[k].sum():.0f}" + (f". Without as many others {100 * rest(every):.0f}% ({ci(rest)})" if some is COUNT else ""))
        def same(d): d = d[k[d]]; h = d[f[d] > 0]; return f[d].mean() * (np.nanmean(x[h]) - np.nanmean(s[h])) / (np.nanmean(l[d]) - np.nanmean(s[h]))
        print(f"   by rhythm, all finds times the share that is the same whale: {100 * same(every):.0f}% ({ci(same)})")
        h = np.flatnonzero(k & (f > 0)); only = lambda d: same(d) / f[d[k[d]]].mean()
        print(f"   of these finds alone, the same whale by rhythm: {100 * only(every):.0f}% ({ci(only)}), read in {np.sum(~np.isnan(x[h]))} of {len(h)}. Score {np.nanmean(x[h]):+.2f}, loud train moved {np.nanmean(s[h]):+.2f}, cut {np.nanmean(l[k]):+.2f}")
        c, n = np.zeros(len(R)), np.zeros(len(R)); X = [r for r in N if abs(int(r["degrees"])) in COUNT]; i = np.array([at[key(r)] for r in X]); np.add.at(c, i, hit(X)); np.add.at(n, i, 1)
        kept[name] = [(100 * rest(d), 100 * same(d)) for d in (every, *draws)]
    d = np.array(kept["with another followed whale"]) - np.array(kept["all"]); lo, hi = np.nanpercentile(d[1:], (2.5, 97.5), axis=0)
    print(f"With another followed whale less all, points: without as many others {d[0, 0]:+.0f} ({lo[0]:+.0f} to {hi[0]:+.0f}), by rhythm {d[0, 1]:+.0f} ({lo[1]:+.0f} to {hi[1]:+.0f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
