"""How often does the search of gate.py find a faint train just beside a beginner? A second look by the reviewing agent, with the search unchanged. Run from the root of the repository

    python3 around.py run  CLICKS LIST.json BEFORE AFTER OUT JOBS    BEFORE: folder of gate.py cut, AFTER: folder of other.py cut
    python3 around.py tell OUT                                       OUT also holds beside.csv.gz

Asked are the direction of the beginner, 12, 16, 20 and 30 degrees to its left and right, and 12, 16 and 20 above and below. A direction does not count if the tables have more than 3 clicks within 6 degrees of it in the 60 s before:
the beginnings were picked by the same rule. The planted trains of gate.py are asked for 12 and 16 degrees beside them too, to see if a train leaks into its neighbourhood."""
import json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, other, train
from gate import LIMIT, SPOT, rows, unit, week, write
from tracks import angle, recordings


def beside(bearing, height):
    turn = lambda d: np.degrees(2 * np.arcsin(min(1, np.sin(np.radians(d / 2)) / np.cos(np.radians(height)))))
    return [("own", 0, bearing, height)] + [(("left", "right")[s > 0], d, bearing + s * turn(d), height) for d in (12, 16, 20, 30) for s in (-1, 1)] + [(("below", "above")[s > 0], d, bearing, height + s * d) for d in (12, 16, 20) for s in (-1, 1) if 0 <= height + s * d <= 85]


def real(a):
    b, near, few, before, after = a; n, g = b["recording"], np.random.default_rng(int(b["begin"] * 100)); y = gate.before(before, b); z = train.band(np.load(after / f"a-{n}-{b['begin']:.2f}.npy"))[:, train.FS:]
    on, out = other.chain(z, train.axes(unit(b["bearing"], b["height"]), n), b["pace"], .99, 51)[1], []
    for side, d, bearing, height in beside(b["bearing"], b["height"]):
        u = unit(bearing, height); v = train.axes(u, n); s, t, off = train.find(y, v, b["pace"]); r = dict(kind="real", recording=n, begin=b["begin"], side=side, degrees=d, table_clicks=int((angle(near, u) < 6).sum()) if len(near) else 0, clicks_all_sides=few, score=round(s, 2), off=round(off, 1), rhythm="", swapped="")
        if s >= LIMIT and off <= SPOT:
            f = other.chain(y, v, b["pace"], 1, 60.95)[0]; x = other.rhythm(f - 60, on, b["pace"]) if len(f) > 6 and len(on) > 6 and on[0] < 1.5 else None
            if x is not None: r.update(rhythm=x, swapped=other.swapped(f - 60, on, b["pace"], g))
        out.append(r)
    return out


def host(a):
    h, d, before = a; n = h["recording"]; y, P = gate.before(before, h), gate.pieces(before, d); u = train.table(train.axes(np.array(d["direction"]), d["recording"]), n); out = []
    for level in (None, 5.8, 8.8):
        q = y if level is None else gate.planted(y, P, level)
        for side, deg, bearing, height in beside(float(np.degrees(np.arctan2(u[1], u[0]))), float(np.degrees(np.arcsin(u[2])))):
            if deg > 16: continue
            s, t, off = train.find(q, train.axes(unit(bearing, height), n), d["pace"]); out.append(dict(kind=f"planted {level}", recording=n, begin=h["begin"], side=side, degrees=deg, table_clicks="", clicks_all_sides="", score=round(s, 2), off=round(off, 1), rhythm="", swapped=""))
    return out


def run(clicks, list_, before, after, out, jobs):
    L, before, after = json.load(open(list_)), pathlib.Path(before), pathlib.Path(after); want = {b["recording"] for b in L["beginnings"]}; T = {n: (t, u) for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), gate.NAME) if n in want}; todo = []
    for b in L["beginnings"]: t, u = T[b["recording"]]; k = (t >= b["begin"] - 60) & (t < b["begin"]); todo.append((b, u[k], int((k & (t < b["begin"] - 10)).sum()), before, after))
    with multiprocessing.get_context("spawn").Pool(int(jobs)) as p: R = [r for v in p.map(real, todo, chunksize=4) for r in v] + [r for v in p.map(host, [(h, L["donors"][h["donor"]], before) for h in L["hosts"]], chunksize=4) for r in v]
    write(pathlib.Path(out) / "around.csv.gz", R)


def tell(out):
    A = rows(pathlib.Path(out) / "around.csv.gz"); K, P = [r for r in A if r["kind"] == "real"], [r for r in A if r["kind"] != "real"]; key = lambda r: (r["recording"], round(float(r["begin"]), 2)); noisy_ = {key(r): int(r["noisy_s"]) >= 10 for r in rows(pathlib.Path(out) / "beside.csv.gz")}; g = np.random.default_rng(0)
    num = lambda k: np.array([float(r[k] or "nan") for r in K]); d, tab, few, x, m = (num(k) for k in ("degrees", "table_clicks", "clicks_all_sides", "rhythm", "swapped")); ok = lambda r: float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT; hit, side, noisy = np.array([ok(r) for r in K]), np.array([r["side"] for r in K]), np.array([noisy_[key(r)] for r in K])
    W = np.array([week(r["recording"]) for r in K]); by = [np.flatnonzero(W == w) for w in np.unique(W)]; draws = [np.concatenate([by[i] for i in g.integers(len(by), size=len(by))]) for _ in range(3000)]; level, free = np.isin(side, ("left", "right")), tab <= 3; own, near = d == 0, np.isin(d, (12, 16)) & level & free
    def share(name, k):
        def f(i):
            a, b = hit[i[(own & k)[i]]], hit[i[(near & k)[i]]]; return (a.mean(), b.mean(), (a.mean() - b.mean()) / (1 - b.mean())) if len(a) and len(b) else (np.nan,) * 3
        q = f(np.arange(len(K))); lo, hi = np.nanpercentile([f(i) for i in draws], (2.5, 97.5), 0); say = lambda j: f"{q[j]:.1%} ({lo[j]:.0%} to {hi[j]:.0%})"; print(f"   {name}, {(own & k).sum()} beginnings, {(near & k).sum()} directions: found {say(0)}, beside {say(1)}, not explained by it {say(2)}")
    print("A faint train by the rule of the gate, asked in the direction of the beginner and 12 and 16 degrees to its left and right (95% over weeks):"); every = own | ~own; share("all", every); share("not after a noise", ~noisy); share("at most 5 clicks from all sides, not after a noise", (few <= 5) & ~noisy); share("more than 5, not after a noise", (few > 5) & ~noisy)
    print("By distance, left and right:", ", ".join(f"{q} degrees {hit[(d == q) & level & free].mean():.1%} of {((d == q) & level & free).sum()}" for q in (12, 16, 20, 30))); print("By distance, above and below:", ", ".join(f"{q} degrees {hit[(d == q) & ~level & free].mean():.1%} of {((d == q) & ~level & free).sum()}" for q in (12, 16, 20)))
    for q in ("None", "5.8", "8.8"): print("nothing planted:" if q == "None" else f"planted at {q} dB:", ", ".join(f"asked {e} degrees beside {np.mean([ok(r) for r in P if r['kind'] == 'planted ' + q and r['degrees'] == e and r['side'] in ('own', 'left', 'right', 'above', 'below')]):.0%}" for e in ("0", "12", "16")))
    for name, k in (("own direction", own), ("12 to 20 degrees beside, all four sides", ~own & (d < 30) & free)): k = k & ~np.isnan(x) & ~np.isnan(m); print(f"rhythm with the loud train of the beginner, {name}: mean {x[k].mean():+.2f} of {k.sum()}, loud clicks moved {m[k].mean():+.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
