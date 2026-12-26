#!/usr/bin/env python3
"""Is the length of a whale read better without the echo, and does the echo tell how far away the whale is?

    python3 judge.py minutes.csv.gz whales.csv

Length. Each whale is read twice, from the first and from the last of its minutes. It keeps its length, its echo moves. Two readings agree if they lie within .15 ms of each other.
Sham: the way of another whale's echo is taken out, 20 times by lot.
Minutes, as a second look. The judge of a minute is what most minutes of the same whale say that are at least 5 minutes away: the densest .3 ms of their readings, if at least 40% of them lie in it and there are 4 such minutes or more. Both ways of reading have the same say in it.
Distance. From the delay of the surface echo, for a whale 430 m deep. The judge is the water: it swallows high tones, more on a longer way.
Depth. From both echoes together, without a guess. The judge is the water again: of two whales with the same delay of the surface echo the one higher up is nearer, so it sounds brighter.
Intervals: 95%, by drawing days of a recorder.
"""
import csv, gzip, pathlib, sys
import numpy as np

RIGHT, AWAY, FEW, LEAST, DEEP = .15, 5., 4, .4, 430.          # ms; minutes; minutes; share; m
DEPTH = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent / "seabed-copy" / "moorings.csv"))} | {"dep02_s7": 440., "dep04_s7": 440.}
WAYS = ("raw", "cut", "right", "mud", "sand", "rock", "early2", "early1", "late1", "late2")
NAME = dict(raw="echo left in", cut="echo taken out, no ground", right="echo taken out, right ground", mud="ground taken to be mud", sand="ground taken to be sand", rock="ground taken to be rock", early2="a place 1.2 ms before the echo", early1="a place .8 ms before the echo", late1="a place .8 ms after the echo", late2="a place 1.2 ms after the echo", sham="the echo of another whale")


def text(path): return gzip.open(path, "rt") if str(path).endswith(".gz") else open(path)


def draws(day, d, runs=10000):
    """Mean of d, its 95% interval by drawing days, and the number of days."""
    k = sorted(set(day)); at = {x: i for i, x in enumerate(k)}; q = np.array([at[x] for x in day]); n = np.bincount(q).astype(float); h = np.bincount(q, d); B = np.random.default_rng(0).integers(len(k), size=(runs, len(k))); b = h[B].sum(1) / n[B].sum(1); return d.mean(), *np.quantile(b, (.025, .975)), len(k)


def twice(R, long=0.):
    """day, and for every way whether the two readings of each whale agree; the share that agrees by chance: first reading of one whale, second one of a whale of another day"""
    R = [r for r in R if float(r["last"]) - float(r["first"]) >= long]; day = [(r["deployment"], r["file"][:8]) for r in R]; A, C = {}, {}; apart = np.array([[a != b for b in day] for a in day])
    for k in WAYS: v = np.array([[float(r[k + e].split()[0]) for e in "12"] for r in R]); A[k] = (np.abs(v[:, 0] - v[:, 1]) <= RIGHT).astype(float); C[k] = float((np.abs(v[:, :1] - v[:, 1][None]) <= RIGHT)[apart].mean())
    A["sham"] = np.array([float(r["sham"]) for r in R]); C["sham"] = float("nan"); return day, A, C


def dense(v): v = np.sort(v); n = np.searchsorted(v, v + 2 * RIGHT, "right") - np.arange(len(v)); k = int(np.argmax(n)); return np.median(v[k:k + n[k]]), n[k] / len(v)


def minutes(R, a, b):
    """Share of the minutes whose reading agrees with that of the whale's other minutes, by the way a and by the way b."""
    W = {}; [W.setdefault((r["deployment"], r["file"], r["whale"]), []).append(r) for r in R]; day, out = [], []
    for k, M in W.items():
        T = np.array([float(m["minute"]) for m in M]); Q = np.array([[float(m[w].split()[0]) for m in M] for w in (a, b)])
        for j in range(len(T)):
            far = np.abs(T - T[j]) >= AWAY
            if far.sum() < FEW: continue
            p, s = dense(Q[:, far].ravel())
            if s >= LEAST: day.append((k[0], k[1][:8])); out.append(np.abs(Q[:, j] - p) <= RIGHT)
    x = np.array(out, float); return x[:, 0].mean(), x[:, 1].mean(), len(x), *draws(day, x[:, 1] - x[:, 0])


def distance(ms, depth, mic=10.):
    """km from microphone to whale: the way by the surface is ms x 1.5 m longer."""
    t = ms * 1.5; z = min(DEEP, .8 * (depth - mic)); u = depth - mic; return max((4 * u * z - t * t) / (2 * t), u - z) / 1e3


def tones(R, hi, lo, few=3):
    """For each whale with 3 minutes or more: day, km, tones of the band hi less those of the band lo in dB."""
    W = {}; [W.setdefault((r["deployment"], r["file"], r["whale"]), []).append(r) for r in R if r["bands"]]
    return [((k[0], k[1][:8]), np.mean([distance(float(m["surface"]), DEPTH[k[0]]) for m in M]), np.subtract(*np.mean([[float(v) for v in m["bands"].split()] for m in M], 0)[[hi, lo]])) for k, M in W.items() if len(M) >= few]


def rank(x): o = np.argsort(np.argsort(x)); return o - o.mean()


def both(ms, copy, depth, mic=10.):
    """m from microphone to whale and depth of the whale in m, from the delays of its two echoes in ms. The copy off the ground tells the angle, sine = delay / (2 mic / 1.5)."""
    u = depth - mic; s = np.clip(copy / (2 * mic / 1.5), .02, 1.); t = 1.5 * ms; r = (4 * u * u - t * t) / (2 * t + 4 * u * s); return r, u - r * s


def middle(y, d, wide=20):
    """For each whale the median of y over the 41 whales nearest to it in d."""
    o = np.argsort(d); m = np.empty(len(y))
    for i, j in enumerate(o): m[j] = np.median(y[o[max(0, i - wide):i + wide + 1]])
    return m


def deep(R, few=3, shams=200, runs=10000):
    """Whales with 3 minutes or more and a way of the ground's copy: does the depth from both echoes go with the tones that are left when the distance by the surface echo and the depth of the place are taken off? Sham: the copy of another whale of the same recorder."""
    W = {}; [W.setdefault((r["deployment"], r["file"], r["whale"]), []).append(r) for r in R if r["bands"]]; W = {k: M for k, M in W.items() if len(M) >= few and M[0]["way_right"] != ""}; K = list(W); day = [(k[0], k[1][:8]) for k in K]; H = np.array([DEPTH[k[0]] for k in K]); T = [np.array([float(m["surface"]) for m in W[k]]) for k in K]; G = [np.array([float(m["way_right"]) for m in W[k]]) for k in K]
    d = np.array([np.mean([distance(v, h) for v in t]) for t, h in zip(T, H)]); y = np.array([np.subtract(*np.mean([[float(v) for v in m["bands"].split()] for m in W[k]], 0)[[4, 2]]) for k in K]); off = y - middle(y, d); z = np.array([np.median(both(t, g, h)[1]) for t, g, h in zip(T, G, H)]); near = np.array([np.median(both(t, g, h)[0]) for t, g, h in zip(T, G, H)]) / 1e3

    def f(z, i):
        B = np.c_[np.ones(len(i)), rank(d[i]), rank(H[i])]; a, b = ((lambda x: x - B @ np.linalg.lstsq(B, x, rcond=None)[0])(rank(v[i])) for v in (z, off)); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
    k = sorted(set(day)); L = [np.flatnonzero([x == q for x in day]) for q in k]; g = np.random.default_rng(0); every = np.arange(len(K)); B = [f(z, np.concatenate([L[i] for i in g.integers(len(k), size=len(k))])) for _ in range(runs)]; place = np.array([q[0] for q in K]); S = []
    for _ in range(shams):
        p = every.copy()
        for q in sorted(set(place)): i = np.flatnonzero(place == q); p[i] = g.permutation(i)
        S.append(f(np.array([np.median(both(T[i], np.median(G[j]), H[i])[1]) for i, j in zip(every, p)]), every))
    return dict(keys=K, km=d, depth=z, km_both=near, tones=y, off=off, own=f(z, every), low=float(np.quantile(B, .025)), high=float(np.quantile(B, .975)), sham=np.array(S), days=len(k))


def corr(X, runs=10000):
    k = sorted({x[0] for x in X}); at = {v: i for i, v in enumerate(k)}; q = np.array([at[x[0]] for x in X]); d, y = np.array([x[1] for x in X]), np.array([x[2] for x in X]); f = lambda i: float(np.corrcoef(rank(d[i]), rank(y[i]))[0, 1]); L = [np.flatnonzero(q == i) for i in range(len(k))]; g = np.random.default_rng(0)
    B = [f(np.concatenate([L[i] for i in g.integers(len(k), size=len(k))])) for _ in range(runs)]; i, j = np.triu_indices(len(d), 1); s = np.abs(d[j] - d[i]) > 1e-6; return f(np.arange(len(d))), *np.quantile(B, (.025, .975)), float(np.median((y[j] - y[i])[s] / (d[j] - d[i])[s])), len(d), len(k)


if __name__ == "__main__":
    M, V = [list(csv.DictReader(text(f))) for f in sys.argv[1:3]]; print(len({(r["deployment"], r["file"], r["whale"]) for r in M}), "whales,", len(M), "minutes,", len({(r["deployment"], r["file"]) for r in M}), "recordings with whales;", len(V), "whales read twice")
    pct = lambda x: f"{100 * x[0]:+.1f} ({100 * x[1]:+.1f} to {100 * x[2]:+.1f})"
    for long in (0., 10.):
        day, A, C = twice(V, long); print(f"\nLENGTH, whales{' followed for 10 minutes or more' if long else ''}: {len(day)}, {len(set(day))} days. The two readings agree for so many of 100 (by chance)")
        for k in WAYS + ("sham",): print(f"   {NAME[k]:32s} {100 * A[k].mean():5.1f} ({100 * C[k]:4.1f})   less echo left in: {pct(draws(day, A[k] - A['raw']))}")
        wrong = (A["sand"] + A["rock"]) / 2; print(f"   RULE 1  right ground less echo left in:              {pct(draws(day, A['right'] - A['raw']))}\n           right ground less the echo of another whale: {pct(draws(day, A['right'] - A['sham']))}\n   RULE 2  right ground less wrong ground (sand, rock): {pct(draws(day, A['right'] - wrong))}\n           right ground less plain mud everywhere:      {pct(draws(day, A['right'] - A['mud']))}\n           right ground less no ground:                 {pct(draws(day, A['right'] - A['cut']))}")
    print("\nMINUTES that agree with the other minutes of the whale, of 100")
    for a, b in (("raw", "right"), ("raw", "cut"), ("sand", "right"), ("rock", "right"), ("raw", "early2"), ("raw", "early1"), ("raw", "late1"), ("raw", "late2")): x = minutes(M, a, b); print(f"   {NAME[a]} {100 * x[0]:.1f}, {NAME[b]} {100 * x[1]:.1f}: {pct(x[3:])}; {x[2]} minutes, {x[6]} days")
    print("\nDISTANCE by the echo against the tones that the water swallows")
    for t, h, o in (("RULE 3  25 to 40 kHz less 10 to 16 kHz", 4, 2), ("16 to 25 less 10 to 16 kHz", 3, 2), ("10 to 16 less 6 to 10 kHz", 2, 1)): c = corr(tones(M, h, o)); print(f"   {t}: rank {c[0]:+.2f} ({c[1]:+.2f} to {c[2]:+.2f}), {c[3]:+.2f} dB a km; {c[4]} whales, {c[5]} days")
    q = deep(M); z, o = q["depth"], q["off"]; print(f"\nDEPTH from both echoes, {len(z)} whales, {q['days']} days: {np.percentile(z, 25):.0f} to {np.percentile(z, 75):.0f} m for half of the whales, {np.median(z):.0f} m in the middle\n   RULE 4  depth against the tones beyond the distance: rank {q['own']:+.2f} ({q['low']:+.2f} to {q['high']:+.2f}); with the ground's copy of another whale {np.median(q['sham']):+.2f}, {np.mean(q['sham'] <= q['own']):.3f} of {len(q['sham'])} shams are as low")
    for a, b in ((0, 200), (200, 300), (300, 400), (400, 500), (500, 600), (600, 1200)): k = (z >= a) & (z < b); print(f"   {a} to {b} m: {k.sum()} whales, {np.median(o[k]) if k.any() else 0:+.1f} dB")
