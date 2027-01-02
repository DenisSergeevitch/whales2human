"""What gate.md tells beside the gate since the amendment of 27 December 2026. gate.py and its verdict stay as they are. Run from the root of the repository

    python3 beside.py run  CLICKS LIST.json FOLDER RESULTS JOBS     for each beginning: a noise in the minute before? would a faint train be heard in that very minute and direction?
    python3 beside.py tell RESULTS                                  condition C in other readings, and the share of beginnings with a faint train before"""
import json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, train
from gate import GUARD, LEVELS, LIMIT, NAME, SPOT, rows, unit, week, write
from tracks import recordings

FS, LOUDER, LONG = train.FS, 6.0, 10                  # a noise: this many dB above the second of the beginning, for this many of the 59 s before it
HERE = pathlib.Path(__file__).parent


def one(a):
    b, d, folder, clicks = a; y = train.band(np.load(folder / f"b-{b['recording']}-{b['begin']:.2f}.npy")); v, w = train.axes(unit(b["bearing"], b["height"]), b["recording"]), train.axes(np.array(d["direction"]), d["recording"])
    q = 10 * np.log10(np.median((y[:, :63 * FS].reshape(4, 63, FS)[:, :, ::8].astype("f8") ** 2).mean(0), 1) + 1e-20)          # by second, the last one begins with the first loud click
    P = [(t, train.shifted(p, train.delays(w) - train.delays(v))) for t, p in gate.pieces(folder, d)]                               # a whale of another day, turned to the direction of this beginner
    s, t, off = train.find(gate.planted(y[:, FS:], P, 5.8), v, d["pace"])
    return dict(recording=b["recording"], begin=b["begin"], noisy_s=int((q[2:61] > q[-1] + LOUDER).sum()), clicks_all_sides=clicks, donor=f"{d['recording']}-{d['whale']}", planted_score=round(s, 2), planted_off=round(off, 1))


def run(clicks, list_, folder, out, jobs):
    L, g, J, T = json.load(open(list_)), np.random.default_rng(3830), [], {}; want = {b["recording"] for b in L["beginnings"]}
    for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), NAME):
        if n in want: T[n] = t
    for b in L["beginnings"]:
        ok = [d for d in L["donors"] if d["recording"][:8] != b["recording"][:8]]; t = T[b["recording"]]; J.append((b, ok[g.integers(len(ok))], pathlib.Path(folder), int(((t >= b["begin"] - 60) & (t < b["begin"] - 10)).sum())))
    with multiprocessing.Pool(int(jobs)) as pool: write(pathlib.Path(out) / "beside.csv.gz", pool.map(one, J, chunksize=4))


def condition(loud, got, weight, A, B, every, falls):
    """C of gate.py for its deepest level, 5.8 dB. Each beginning counts `weight` times. Gives N and the share d that is still none"""
    ol, ln = every; N = still = 0
    for a, z in ((5.8 + GUARD, 16), (16, 18), (18, 22), (22, 99)):
        k, o = (loud >= a) & (loud < z), (ol >= a) & (ol < z); f = np.average(got[k], weights=weight[k]); p = np.clip((f - B) / (A - B), 0, 1); mid = np.median(ol[o]); r = np.mean(falls >= mid - 5.8) / np.mean(falls >= mid - 11.8)
        N += ln[o].sum() * (1 - f); still += ln[o].sum() * min(1 - f, p * (1 - A) + p * r / (1 - r))
    return N, still / N


def tell(folder):
    folder = pathlib.Path(folder); found = lambda s, o, spot=SPOT: (s >= LIMIT) & (o <= spot); num = lambda X, k: np.array([float(r[k]) for r in X]); R = rows(folder / "beginnings.csv.gz"); real, side = [r for r in R if r["turned"] == "0"], [r for r in R if r["turned"] != "0"]
    E, P, key = rows(folder / "beside.csv.gz"), rows(folder / "planted.csv.gz"), lambda r: (r["recording"], round(float(r["begin"]), 2)); assert [key(r) for r in E] == [key(r) for r in real]
    known = {key(r): r for r in rows(HERE / "begin.csv.gz") if r["recorder"] == NAME}; hit = lambda level: np.mean([found(float(r["score"]), float(r["off"])) for r in P if r["level"] == level]); A, B = hit("5.8"), hit("")
    s, o, loud, li = (num(real, k) for k in ("score", "off", "loud", "listeners")); got, noisy, heard, few = found(s, o), num(E, "noisy_s") >= LONG, found(num(E, "planted_score"), num(E, "planted_off")), num(E, "clicks_all_sides") <= 5; quiet = np.array([known[key(r)]["before60"] == "0" for r in real])
    every = [r for r in rows(HERE / "begin.csv.gz") if r["recorder"] != NAME]; every = num(every, "loud"), num(every, "listeners"); falls = gate.falls(); one = np.ones(len(real))
    print(f"Condition C: N, share still none d, N (1 - d)2, N (1 - d). Needed 1,000 and 910. A {A:.0%}, B {B:.0%}")
    for name, k, w in (("as written: each beginning one vote (the verdict)", one > 0, one), ("each listener one vote", li > 0, li), ("each beginning, without those after a noise", ~noisy, one), ("each listener, without those after a noise", (li > 0) & ~noisy, li)):
        N, d = condition(loud[k], got[k], w[k], A, B, every, falls); a = np.average(heard[k & ~got & (loud >= 13.8)], weights=w[k & ~got & (loud >= 13.8)])
        print(f"   {name}, {k.sum()}: {N:.0f}, {d:.2f}, {N * (1 - d) ** 2:.0f}, {N * (1 - d):.0f}. If a train planted in that minute and direction must be found, as in {a:.0%} of the clean: {N * a:.0f}, {d:.2f}, {N * a * (1 - d) ** 2:.0f}, {N * a * (1 - d):.0f}")
    top = np.array([float(r["loudest"]) for r in P if r["level"] == "5.8"]); print("   planted in that minute and direction, all beginnings:", f"{heard.mean():.0%} found, after a noise {heard[noisy].mean():.0%}, others {heard[~noisy].mean():.0%}")
    W, sk, so, ss = np.array([week(r["recording"]) for r in real]), [key(r) for r in side], num(side, "off"), num(side, "score"); at = {key(r): i for i, r in enumerate(real)}; si = np.array([at[k] for k in sk]); weeks = np.unique(W); g = np.random.default_rng(0); by, sb = [np.flatnonzero(W == w) for w in weeks], [np.flatnonzero(W[si] == w) for w in weeks]
    print("\nA faint train before (95% over weeks), in turned directions, and without the false finds:")
    def show(name, k, spot=SPOT):
        x, y = found(s, o, spot), found(ss, so, spot); f = lambda i, j: (x[i[k[i]]].mean(), y[j[k[si[j]]]].mean()); c = lambda q: 100 * (q[0] - q[1]) / (1 - q[1]); q = f(np.arange(len(x)), np.arange(len(y))); d = []
        for _ in range(2000):
            t = g.integers(len(by), size=len(by)); i, j = np.concatenate([by[a] for a in t]), np.concatenate([sb[a] for a in t])
            if k[i].any() and k[si[j]].any(): d.append(f(i, j))
        d = np.array(d); lo, hi = np.percentile(d[:, 0] * 100, (2.5, 97.5)); cl, ch = np.percentile(c(d.T), (2.5, 97.5)); print(f"   {name}, {k.sum()}: {100 * q[0]:.0f}% ({lo:.0f} to {hi:.0f}), turned {100 * q[1]:.0f}%, without false {c(q):.0f}% ({cl:.0f} to {ch:.0f})")
    full = one > 0; show("all", full); show("within 3 degrees", full, 3.0); show("within 8 degrees", full, 8.0); show("after a noise", noisy); show("not after a noise", ~noisy)
    for spot in (3.0, 5.0, 8.0): show(f"at most 5 clicks from all sides in these 50 s, within {spot:.0f} degrees", few & ~noisy, spot)
    show("with a listener", (li > 0) & ~noisy); show("without one", (li == 0) & ~noisy); rule = (loud >= 18) & quiet; show("rule of use", rule); show("rule of use, not after a noise", rule & ~noisy); show("not by the rule, not after a noise", ~rule & ~noisy)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
