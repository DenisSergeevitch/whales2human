#!/usr/bin/env python3
"""How long and how far away is each whale, with its echoes left in and taken out.

    python3 lengths.py HOURS [PROCESSES]        reads the first 43.75 minutes of the recordings of hours.csv, in its order; can be stopped and started again
    python3 lengths.py HOURS join               HOURS/* -> minutes.csv.gz and whales.csv

Per whale: its minutes by the line of its surface echo (whales.py of ../seabed-copy), the way of the bottom's copy through them (way.py there), and the delay at which its clicks repeat themselves, which tells the length of the whale.
raw      nothing taken out
right, mud, sand, rock   the place of the bottom's copy taken out, its way found with the height that this ground gives a copy at each angle
cut      the same, the way found without a ground
early2, early1, late1, late2     controls: a place 1.2 and .8 ms before and after that of right taken out
sham     control: the way of another whale taken out, 20 times by lot; the share of times that the two readings agree
minutes.csv.gz has a reading for every minute. whales.csv has two for each whale: one from the first and one from the last of its minutes, with 2 minutes left out between them.
"""
import csv, gzip, io, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(1, str(HERE.parent / "seabed-copy"))
import equation, region
region.use(False)
import after as af, leaving as l, whale as w
from likeness import turn
from pairs import axis, shares
from way import ZERO, fast, follow, noise, own_pulse, smooth, whale
from whales import GULF, OWN, PURE, WRONG, Minute, chains, echo_of, lines

CLICK, PIECE, PIECES = 28., 375., 7                     # dB; s
NEAR, HALF, SPREAD, KEPT, GAP = 25., .25, .5, .85, 2.   # ms: least delay of the surface echo; ms: half of the place taken out; spread of the copy's height (log) and its share that a rough bottom leaves; minutes between the two readings of a whale
ALONG, TRIES, SAME, SHAMS = .35, 4, .15, 20             # ms: a way this near to the whale's own line in more than half of the minutes is the whale's own; searches; ms: two readings agree; shams for each whale
GROUND = {"S3": (1.14, .985), "S6": (1.16, .9825), "S1": (1.10, .9875), "S3 moved": (1.30, .9725), "S9": (1.42, .98), "S1 moved": (1.12, .9975), "S9 moved": (1.10, .9925), "S7": (1.15, .985)}      # density and speed of sound over those of the water. S1 to S9 moved: as #2959 found them. S7: mud
KNOWN = ("right", "mud", "sand", "rock"); SHIFT = dict(early2=-1.2, early1=-.8, late1=.8, late2=1.2)
PLACE = {**{d: (r["place"], float(r["depth_m"])) for d, r in region.PLACES.items()}, "dep02_s7": ("S7", 440.), "dep04_s7": ("S7", 440.)}


def piece(name, size, i):
    """375 s of sound: energy, clicks, and the likeness of every click of 28 dB or more with the 20 ms after it, as pack() of ../seabed-copy/keep_clicks.py, with the energy of these clicks in six bands besides."""
    a = i * PIECE; b = min(a + PIECE, w.length(name))
    if b - a < 60: return None
    x, t0 = w.sound(name, size, a, b); z = w.clicks(x); k = z["s"] >= CLICK; p = np.rint(z["t"][k] * w.FS).astype(int); ok = (p > 800) & (p < len(x) - 9000); p = p[ok]
    if len(p) < OWN: return None
    q, C = turn(x, p, w.FS); small = lambda v: np.clip(np.rint(v * 125), -127, 127).astype("i1"); return dict(t=q / w.FS, s=z["s"][k][ok].astype("f4"), k=z["k"][k][ok].astype("f4"), re=small(C.real), im=small(C.imag), L=z["L"], lt=z["t"], ls=z["s"].astype("f4"), t0=t0)


def minutes(R):
    """The minutes of the lines of surface echoes in one recording, as minutes() of ../seabed-copy/whales.py."""
    out = []
    for r in R:
        t0, t, s, re, im, k, q = r["t0"], r["t"], r["s"], r["re"], r["im"], r["k"], dict(L=r["L"], t=r["lt"], s=r["ls"])
        o = np.argsort(t); t = t[o]; A, N = l.table(q, len(q["L"]) / l.FB); E = 10 ** (q["L"].astype("f8") / 40)
        for mid, ms, way, score in sorted(lines(l, af, A, N)):
            if ms < NEAR: continue
            a, b = np.searchsorted(t, [mid - 30, mid + 30]); y = np.nonzero(echo_of(E, l.FB, t[a:b], mid, ms, way) >= 2.)[0] + a
            if len(y) < OWN: continue
            chance = np.mean([np.mean(echo_of(E, l.FB, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); true = (len(y) - chance * (b - a)) / max(1 - chance, .1)
            out.append(Minute(mid=(mid + t0) / 60, ms=ms, way=way, score=score, n=len(y), pure=max(true, 0) / len(y), u=(t[y] - mid) / 60, at=t[y] + t0, raw=(re, im, o[y]), loud=float(np.median(s[o[y]])), k=np.median(k[o[y]], 0)))
    return [x for x in out if x["pure"] >= PURE and x["n"] * x["pure"] >= OWN]


def height(kind, place, angle):
    if kind == "rock": return np.abs(equation.solid(angle, 2.4, 3300, 1700))
    return np.abs(equation.loose(angle, *(GROUND[place] + (.1,) if kind == "right" else (1.15, .985, .1) if kind == "mud" else equation.handbook(2.5))))


def table(M, depth, mic, D, kind, place, off=()):
    """For each minute, drift and delay: how much better the energy found there fits a copy of the height that the ground gives than no copy."""
    E = np.array([np.array([smooth(v) for v in m["E"]]) for m in M]); N = np.array([noise(m) for m in M]) / np.sqrt(3) * 1.2; still = np.maximum(np.quantile(E[:, ZERO], .4, 0), 0)
    angle = np.degrees(np.arcsin(np.clip(D / (2e3 * mic / 1500), 0, 1))); h = np.clip(height(kind, place, np.maximum(angle, 1.)), .03, 1.) * KEPT; s = np.sqrt(N ** 2 + (.6 * still[None]) ** 2 + 1e-6)[:, None]
    none = np.maximum(np.where(E > still[None, None], -.5 * ((E - still[None, None]) / s) ** 2, 0.), -12.); there = -.5 * (np.log(np.maximum(np.sqrt(np.maximum(E, 0)), np.sqrt(N)[:, None] * .7) / h[None, None]) / SPREAD) ** 2; L = np.clip(there - none - 2.5, -6., 9.)
    for i, m in enumerate(M): L[i][fast(m["ms"], m["way"], depth, mic, D)] = -8.
    for g in off:
        for i in range(len(M)): L[i][:, np.abs(D - g[i]) < ALONG] = -3.5
    return L


def curve(H, rate):
    """Both halves of the minute's clicks: the mean likeness after the click less its smooth course, in units of its scatter. What counts is what both halves show."""
    a, b = int(1.2 * rate / 1e3), int(9 * rate / 1e3); out = []; k = np.hanning(7)[1:-1]; k /= k.sum()
    for m in H: z = np.convolve(np.pad(m, 2, "edge"), k, "valid")[a:b]; r = z - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(z, 75, "edge"), 151), 1); out.append(r / (1.4826 * np.median(np.abs(r)) + 1e-12))
    i, j = int(1.7 * rate / 1e3) - a, int(8.4 * rate / 1e3) - a; return (np.arange(i, j) + a) / rate * 1e3, np.minimum(*out)[i:j]


def reading(x, C, off=None):
    """The highest peak of one curve or of the mean of several, each with its own place taken out: delay in ms, height, and height of the next peak more than .2 ms away."""
    ok = np.ones(C.shape, bool) if off is None else np.abs(x[None] - np.asarray(off)[:, None]) >= HALF; n = ok.sum(0); c = np.where(n >= .5 * len(C), np.where(ok, np.clip(C, -3, 12) if len(C) > 1 else C, 0).sum(0) / np.maximum(n, 1), -9.)
    k = int(np.argmax(c)); o = c.copy(); o[np.abs(x - x[k]) < .2] = 0; return x[k], c[k], o.max()


def along(g, own): return np.mean(np.abs(g - own) < ALONG) > .5


def ways(M, own, depth, mic, place):
    """The way of the bottom's copy, for each ground. A way that runs along the line that the whale shows over all its minutes is the whale's own pulse: it is closed and the search repeated. None: nothing is taken out."""
    D = axis(GULF)[2]; G = dict(raw=None, cut=whale(M, depth, mic, D)["D"])
    for k in KNOWN:
        off = []; G[k] = None
        for _ in range(TRIES):
            y = follow(table(M, depth, mic, D, k, place, off), M, D); seen = y["each"] > 0
            if not (own_pulse(y) or (seen.any() and along(y["D"][seen], own))): G[k] = y["D"]; break
            off.append(y["D"])
    G.update({k: None if G["right"] is None else G["right"] + s for k, s in SHIFT.items()}); return {k: None if g is None or along(g, own) else g for k, g in G.items()}


def halves(T): mid = (T[0] + T[-1]) / 2; return np.flatnonzero(T < mid - GAP / 2), np.flatnonzero(T > mid + GAP / 2)
def say(v): return f"{v[0]:.3f} {v[1]:.1f} {v[2]:.1f}"


def rows(head, x, C, M, G):
    """The lines of one whale for minutes.csv.gz, and its line for whales.csv if it can be read twice."""
    T = np.array([m["mid"] for m in M]); O = [dict(head, minute=round(m["mid"], 3), clicks=m["n"], surface=round(m["ms"], 2), loud=round(m["loud"], 1), bands=" ".join(f"{v:.1f}" for v in m["k"]) if "k" in m else "", **{k: say(reading(x, C[q:q + 1], None if g is None else g[q:q + 1])) for k, g in G.items()}, **{"way_" + k: "" if G[k] is None else round(float(G[k][q]), 2) for k in ("cut", *KNOWN)}) for q, m in enumerate(M)]
    a, b = halves(T)
    if min(len(a), len(b)) < 2: return O, []
    return O, [dict(head, first=round(T[0], 2), last=round(T[-1], 2), minutes=len(T), clicks=sum(m["n"] for m in M), loud=round(float(np.median([m["loud"] for m in M])), 1), own=round(float(reading(x, C)[0]), 3), **{f"{k}{e}": say(reading(x, C[u], None if g is None else g[u])) for k, g in G.items() for e, u in ((1, a), (2, b))}, **{f"echo{e}": "" if G["right"] is None else round(float(np.median(G["right"][u])), 2) for e, u in ((1, a), (2, b))})]


def one(j):
    dep, start, name, size, out = j; t = time.time(); place, depth = PLACE[dep]; mic = region.mic(place); X = minutes([r for r in (piece(name, size, i) for i in range(PIECES)) if r]); O, V, keep = [], [], {}
    for i, c in enumerate(chains(X) if X else []):
        M, C = [], []
        for q in c: y = X[q]["c"]; E, N = shares(X[q], y, GULF); M.append(dict(E=E.astype("f4"), N=N.astype("f4"), **{k: X[q][k] for k in ("pure", "n", "mid", "ms", "way", "loud", "k")})); a = np.abs(y[np.argsort(X[q]["at"])]); h = len(a) // 2; x, v = curve([a[:h].mean(0), a[h:].mean(0)], GULF); C.append(v)
        C = np.array(C); a, b = rows(dict(deployment=dep, place=place, file=start, whale=i), x, C, M, ways(M, reading(x, C)[0], depth, mic, place)); O += a; V += b; keep[f"c{i}"] = C.astype("f4")
    np.savez_compressed(out / f"{dep}_{start}.curves.npz", x=axis(GULF)[2] if not keep else x, **keep)
    for f, Q in (("minutes", O), ("whales", V)):
        with open(out / f"{dep}_{start}.{f}.csv", "w", newline="") as g:
            if Q: o = csv.DictWriter(g, list(Q[0])); o.writeheader(); o.writerows(Q)
    return f"{dep} {start} {len(keep)} whales {len(O)} minutes, {len(V)} read twice, {time.time() - t:.0f} s"


def sham(O, V, curves):
    """For each whale that is read twice: the ways of 20 other whales, of other days, drawn by lot, taken out of its curves. How often do its two readings agree then?"""
    rng = np.random.default_rng(0); key = lambda r: (r["deployment"], r["file"], str(r["whale"])); W = {}; [W.setdefault(key(r), []).append(r) for r in O]; T = {k: np.array([float(r["minute"]) for r in W[k]]) for k in map(key, V)}; G = {k: np.array([float(r["way_right"]) for r in W[k]]) for k in T if W[k][0]["way_right"] != ""}; day = lambda k: (k[0], k[1][:8])
    for r in V:
        k = key(r); x, C = curves(k); own = float(r["own"]); u = halves(T[k]); P = [p for p in G if day(p) != day(k)]; n = 0
        for i in rng.choice(len(P), SHAMS): p = P[i]; g = np.interp(T[k] - T[k][0], T[p] - T[p][0], G[p]); g = None if along(g, own) else g; v = [reading(x, C[a], None if g is None else g[a])[0] for a in u]; n += abs(v[0] - v[1]) <= SAME
        r["sham"] = round(n / SHAMS, 2)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); H = list(csv.DictReader(open(HERE / "hours.csv")))
    if sys.argv[2:] == ["join"]:
        load = lambda f: [r for h in H if (out / f"{h['deployment']}_{h['start']}.whales.csv").exists() for r in csv.DictReader(open(out / f"{h['deployment']}_{h['start']}.{f}.csv"))]; order = lambda r: (r["deployment"], r["file"], int(r["whale"]), float(r.get("minute", 0))); O, V = sorted(load("minutes"), key=order), sorted(load("whales"), key=order)
        def curves(k): z = np.load(out / f"{k[0]}_{k[1]}.curves.npz"); return z["x"], z["c" + k[2]]
        sham(O, V, curves)
        for f, Q in (("minutes", O), ("whales", V)):
            g = io.StringIO(); o = csv.DictWriter(g, list(Q[0]), lineterminator="\n"); o.writeheader(); o.writerows(Q)
            if f == "whales": (HERE / "whales.csv").write_text(g.getvalue())
            else: (HERE / "minutes.csv.gz").write_bytes(gzip.compress(g.getvalue().encode(), 9, mtime=0))
        print(sum((out / f"{h['deployment']}_{h['start']}.whales.csv").exists() for h in H), "hours read,", len(O), "minutes,", len(V), "whales read twice")
    else:
        names = {}; [names.update({(d, w.stamp(n)): (n, s) for n, s, _ in w.recordings(d)}) for d in sorted({h["deployment"] for h in H})]; J = [(h["deployment"], h["start"], *names[h["deployment"], h["start"]], out) for h in H if not (out / f"{h['deployment']}_{h['start']}.whales.csv").exists()]; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); t = time.time()
        with get_context("fork").Pool(int(sys.argv[2]) if sys.argv[2:] else 3) as pool:
            for i, s in enumerate(pool.imap_unordered(one, J, 1)): print(i + 1, "of", len(J), s, "|", round(time.time() - t), "s", flush=True)
