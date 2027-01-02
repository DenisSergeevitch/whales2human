"""Does the rhythm score of other.py tell the same whale from another one when the answer is known? A look by the reviewing agent. Run from the root of the repository

    python3 known.py run  CLICKS LIST.json BEFORE AFTER OUT JOBS    BEFORE: folder of gate.py cut, AFTER: folder of other.py cut, OUT: holds beginnings.csv.gz of gate.py
    python3 known.py tell OUT

The minute after a beginning holds a whale that is surely one. Its sound is turned down until the clicks stand 5.8 or 8.8 dB above the noise, and the noise of another minute, in which nothing was found, is put over it.
The same whale: the faint part up to one of its clicks 30 s after the beginning, then the loud part. Another whale: the faint part comes from the minute of a beginner of another week, turned to within 5 degrees. A change: another whale up to 3, 6
or 12 s before that click, then the same whale, faint. By direction: how far a train 30 to 60 s away from the beginning points beside the beginner, for the same whale and for another one within 8 degrees."""
import csv, gzip, json, multiprocessing, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, other, train
from gate import LIMIT, SPOT, rows, unit, week, write
from tracks import angle, mean, recordings

FS, LEVELS, LAST = train.FS, (5.8, 8.8), (3, 6, 12)
G = {}


def chain(q, pace, a, b):
    """train.find between two seconds: score, times, degrees off, middle F of its clicks"""
    y, v, F, rest = q; F = F[:int(b * FS)].copy(); F[:int(a * FS)] = 0; k = train.peaks(F, train.LEAST, int(.02 * FS)); k = k[rest[k] < train.OTHER]
    if len(k) < 3: return 0., np.zeros(0), 99., 0.
    t = k / FS; best, back = train.link(t, np.minimum(train.SLOPE * np.log(F[k]) - train.COST, 4.), pace, train.WIDTH, train.SKIP, train.GAP); i = int(best.argmax()); s, on = best[i], []
    while i >= 0: on.append(i); i = back[i]
    on = on[::-1]; return float(s), t[on], train.points(y, t[on], v), float(np.median(F[k[on]]))


ready = lambda y, v: (y, v, *train.ratio(y, v))
found = lambda c: c[0] >= LIMIT and c[2] <= SPOT
floor = lambda y: float(np.median([np.median(e) for e in np.array_split(gate.power(y)[::8], 62)]))


def near(v, most, g):
    """a direction at random within `most` degrees of v"""
    e = np.cross(v, [0, 0, 1.] if abs(v[2]) < .9 else [1., 0, 0]); e /= np.linalg.norm(e); n = np.cross(v, e); r, p = np.radians(most * np.sqrt(g.random())), g.uniform(0, 2 * np.pi); u = v + np.tan(r) * (np.cos(p) * e + np.sin(p) * n); return u / np.linalg.norm(u)


def loudness(z, loud, a, b):
    P = gate.power(z); p = [P[max(0, int(t * FS) - 40):int(t * FS) + 80].max() for t in loud if a <= t < b]; return 10 * np.log10(np.median(p) / floor(z)) if len(p) > 5 else np.nan


def fade(z, now, want, bed):
    part = 10 ** ((want - now) / 10); return None if not np.isfinite(now) or part >= .7 else (np.sqrt(part) * z + np.sqrt((1 - part) * floor(z) / floor(bed)) * bed[:, :z.shape[1]]).astype("f4")


def joint(f, l, c, pace):
    if not found(f) or len(f[1]) < 7 or len(l[1]) < 7 or l[1][0] > c + .5: return ""
    x = other.rhythm(f[1], l[1], pace); return "" if x is None else x


def settle(known): G.update(known)


def one(i):
    L, T, HAD, before, after = (G[k] for k in ("L", "T", "HAD", "before", "after")); b, loud = L[i], T[i]; g = np.random.default_rng(i); pace, v = b["pace"], train.axes(unit(b["bearing"], b["height"]), b["recording"]); minute = lambda r: train.band(np.load(after / f"a-{r['recording']}-{r['begin']:.2f}.npy"))[:, FS:]
    y, z = gate.before(before, b), minute(b); Y, Z = ready(y, v), ready(z, v); r = dict(recording=b["recording"], begin=b["begin"], found_before=int(HAD[i])); faint, on = chain(Y, pace, 1, 60.95), chain(Z, pace, .99, 51); r |= dict(real=joint((faint[0], faint[1] - 60, *faint[2:]), on, 1, pace), real_F=round(faint[3], 2))
    e = chain(Y, pace, 1, 31); r |= dict(early_real=round(e[2], 1) if found(e) else "", after30="" if np.isnan(G["M"][i][0]) else round(G["M"][i][0], 2), after60="" if np.isnan(G["M"][i][1]) else round(G["M"][i][1], 2))
    j = [k for k in g.permutation(len(L)) if abs(week(L[k]["recording"]) - week(b["recording"])) > 1]; bed = gate.before(before, L[next(k for k in j if not HAD[k])]); o = next(k for k in j if sum(x < 61 for x in T[k]) > 25); zo = minute(L[o]); vo = train.axes(unit(L[o]["bearing"], L[o]["height"]), L[o]["recording"]); turned = lambda most: train.shifted(zo, train.delays(vo) - train.delays(near(v, most, g))); five, eight = turned(5), turned(8)
    keys = ["cut_loud"] + [f"{k}_{w}" for w in LEVELS for k in ("same", "same_F", "other", *(f"last{X}" for X in LAST), "early_same", "early_other")]; r |= dict.fromkeys(keys, ""); c = [x for x in loud if x >= 31][:1]
    if c:
        c = c[0]; l = chain(Z, pace, c - .01, 61); r["cut_loud"] = joint(chain(Z, pace, .99, c - .05), l, c, pace)
        for w in LEVELS:
            s, q = fade(z, loudness(z, loud, 1, 61), w, bed), fade(five, loudness(zo, T[o], 1, 61), w, bed)
            if s is None or q is None: continue
            f = chain(ready(s, v), pace, 1, c - .05); r |= {f"same_{w}": joint(f, l, c, pace), f"same_F_{w}": round(f[3], 2), f"other_{w}": joint(chain(ready(q, v), pace, 1, c - .05), l, c, pace)}
            for X in LAST: m = q.copy(); k = int((c - X) * FS); m[:, k:] = s[:, k:]; r[f"last{X}_{w}"] = joint(chain(ready(m, v), pace, 1, c - .05), l, c, pace)
    for w in LEVELS:
        for tag, m in (("same", fade(z, loudness(z, loud, 31, 61), w, bed)), ("other", fade(eight, loudness(zo, T[o], 31, 61), w, bed))):
            if m is not None: e = chain(ready(m, v), pace, 31, 61); r[f"early_{tag}_{w}"] = round(e[2], 1) if found(e) else ""
    return r


def run(clicks, list_, before, after, out, jobs):
    L = json.load(open(list_))["beginnings"]; out = pathlib.Path(out); want = {b["recording"] for b in L}; C = {n: (t, u) for n, t, u, w, l, slow, kind in recordings(pathlib.Path(clicks), gate.NAME) if n in want}; T, M = [], []
    for b in L:
        t, u = C[b["recording"]]; t, v = t - b["begin"], unit(b["bearing"], b["height"]); a = angle(u, v); T.append((t[(t >= -.001) & (t < 61) & (a < 6)] + 1).tolist()); part = lambda p, q: u[(a < 9) & (t >= p) & (t < q)]; x, y, z = part(30, 60), part(60, 90), part(0, 60)
        M.append((float(angle(mean(x)[None], v)[0]) if len(x) >= 10 else np.nan, float(angle(mean(y)[None], v)[0]) if len(z) >= 20 and len(y) >= 10 else np.nan))
    H = {(r["recording"], round(float(r["begin"]), 2)): float(r["score"]) >= LIMIT and float(r["off"]) <= SPOT for r in rows(out / "beginnings.csv.gz") if r["turned"] == "0"}
    with multiprocessing.get_context("spawn").Pool(int(jobs), settle, (dict(L=L, T=T, M=M, HAD=[H[(b["recording"], round(b["begin"], 2))] for b in L], before=pathlib.Path(before), after=pathlib.Path(after)),)) as p: write(out / "known.csv.gz", p.map(one, range(len(L)), chunksize=4))


def tell(out):
    R = rows(pathlib.Path(out) / "known.csv.gz"); n = len(R); num = lambda k: np.array([float(r[k] or "nan") for r in R]); W = np.array([week(r["recording"]) for r in R]); by = [np.flatnonzero(W == w) for w in np.unique(W)]; g = np.random.default_rng(0); draws = [np.concatenate([by[i] for i in g.integers(len(by), size=len(by))]) for _ in range(3000)]; every = np.arange(n)
    ci = lambda f: "{:.0%} ({:.0%} to {:.0%})".format(f(every), *np.nanpercentile([f(d) for d in draws], (2.5, 97.5))); say = lambda x: f"mean {np.nanmean(x):+.2f} of {np.sum(~np.isnan(x))}, {np.nanmean(np.where(np.isnan(x), np.nan, x == 1)):.0%} in one row"; had = num("found_before") == 1; x = np.where(had, num("real"), np.nan); F = np.where(np.isnan(x), np.nan, num("real_F"))
    print("The rhythm score of other.py\n   real beginnings with a faint train by the gate:", say(x)); print("   the loud train cut at a click 30 s after the beginning:", say(num("cut_loud")))
    for w in LEVELS:
        s, o = num(f"same_{w}"), num(f"other_{w}"); print(f"   made faint, {w} dB. The same whale: {say(s)}. Another whale: {say(o)}")
        for X in LAST: q = num(f"last{X}_{w}"); print(f"      another whale, and the same one only for the last {X} s: {say(q)}. Read as the same whale: {(np.nanmean(q) - np.nanmean(o)) / (np.nanmean(s) - np.nanmean(o)):.0%}")
    S, SF, O = np.r_[num("same_5.8"), num("same_8.8")], np.r_[num("same_F_5.8"), num("same_F_8.8")], np.r_[num("other_5.8"), num("other_8.8")]; edge = np.nanquantile(F, (0, .33, .67, 1))
    def alike(i):
        j, sum_, count = np.r_[i, i + n], 0, 0
        for a, z in zip(edge[:-1], edge[1:]): k = (SF[j] >= a) & (SF[j] <= z) & ~np.isnan(S[j]); m = np.sum((F[i] >= a) & (F[i] <= z)); sum_ += m * (S[j][k].mean() if k.any() else np.nan); count += m
        return sum_ / count
    zero = lambda i: np.nanmean(O[np.r_[i, i + n]]); print(f"   the same whale as loud as the real trains {alike(every):+.2f}, another {zero(every):+.2f}. So the same whale: {ci(lambda i: (np.nanmean(x[i]) - zero(i)) / (alike(i) - zero(i)))} of the trains whose rhythm can be read")
    a, b = num("after30"), num("after60"); a, b = a[~np.isnan(a)], b[~np.isnan(b)]; print(f"By direction, trains 60 to 30 s before the beginning, share of them 3 to 5 degrees off. In the tables a beginner lies {np.median(a):.1f} degrees off its direction 30 to 60 s after the beginning and {np.median(b):.1f} degrees 60 to 90 s after")
    more, turn = np.sqrt(np.maximum(0, g.choice(b, n) ** 2 - g.choice(a, n) ** 2)), g.uniform(0, 2 * np.pi, n); far = lambda v, i: np.nanmean(np.where(np.isnan(v[i]), np.nan, v[i] > 3)); e = np.where(had, num("early_real"), np.nan)
    for w in LEVELS:
        s, o = num(f"early_same_{w}"), num(f"early_other_{w}"); q = np.hypot(s + more * np.cos(turn), more * np.sin(turn)); q = np.where(q <= SPOT, q, np.nan)
        print(f"   {w} dB: real {far(e, every):.0%}, another whale {far(o, every):.0%}, the same {far(s, every):.0%}, the same moved on as far as beginners move {far(q, every):.0%}. The same whale: {ci(lambda i: (far(e, i) - far(o, i)) / (far(s, i) - far(o, i)))}, with that move {ci(lambda i: (far(e, i) - far(o, i)) / (far(q, i) - far(o, i)))}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]: run(*a[1:])
    elif a[:1] == ["tell"]: tell(a[1])
    else: sys.exit(__doc__)
