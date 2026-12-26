#!/usr/bin/env python3
"""When a whale begins to call, do the others that hunt below change what they do? (plan.md)

    KEEP=folder python3 listeners.py moments listeners.csv     every listener at every moment, its past and what its line does next
    KEEP=folder python3 listeners.py planted planted.csv       the same for made-up answers, on the training encounters only
    python3 listeners.py weights                               what a listener's own past foretells, from the quiet moments of the training encounters
    KEEP=folder python3 listeners.py who bouts.csv             the bouts of the test encounters that have a listener, from the sound before them only
    KEEP=folder python3 listeners.py draw bouts.csv FOLDER     pictures of the calls that begin them, for the blind look
    python3 listeners.py join FOLDER words.txt                 writes the words into looks.csv
    python3 listeners.py power                                 how often the count notices the made-up answers
    python3 listeners.py                                       the count

KEEP: levels and clicks of every four minutes, as scan.py of gulf-fast-start keeps them. What is missing is read from the archive.
"""
import csv, os, pathlib, sys, warnings
import numpy as np
from collections import Counter
from multiprocessing import Pool
import follow as f
import leaving as l, scan, second as q, whale as w
from score import PLACES, delay, heard, key, readable

warnings.simplefilter("ignore")
HERE, KEEP = pathlib.Path(__file__).resolve().parent, os.environ.get("KEEP", "keep")
SIDE, AROUND = 1200., 3600.                       # s of sound to each side of a moment; read before the first call and after the last
QUIET, LONG_QUIET, FAR, STRIDE = 120., 600., 900., 180.     # s: silence before a bout, before a long one, from any call to a quiet moment, between quiet moments
SAME = 6.                                         # ms: a line at the delay of the call's own echo is the caller
NAMES = {"hush": "falls silent: strength of the line in the first 30 s", "turn": "turns up or down: change of way in 2 minutes, ms/s", "rise": "comes up: way less the way before, ms/s", "over": "ends its hunt: line over within 10 minutes"}
WEIGHTS = {                                       # one, strength, strength at the end, log of the age, way without its sign: from `weights`
    "hush": (-.407, .350, .441, .050, -.335), "turn": (.194, -.042, .006, .004, .377), "rise": (-.072, .050, .002, -.015, -.094), "over": (1.477, -.225, -.103, -.101, .209)}
FULL = {"hush": -.86, "turn": .1, "rise": -.19, "over": .31}      # what each measure does if every listener is silent for 30 s, turns by .4 ms/s, comes up by .4 ms/s more, ends its hunt within 5 minutes: from `power`


def encounters():
    """Calls of both rounds that the eye has not struck out, by encounter. Training: the encounters in which the way of a deep caller was counted."""
    R = q.calls(); eye, _ = q.words(); E = {}
    for r in R:
        if eye.get(key(r), "call") == "call": E.setdefault(r["encounter"], []).append(r)
    taught = {r["encounter"] for r in R if readable(r) and r["way"] in q.KNOWN and eye.get(key(r), "call") == "call"}
    return [(e, e in taught, sorted(C, key=lambda r: r["clock"])) for e, C in sorted(E.items())]


def moments(C):
    """Beginnings of bouts, with the silence before them, and quiet moments, in s of the clock."""
    T = np.array([r["clock"] for r in C]); a = T[0]; on = [(r["clock"], r["clock"] - T[i - 1] if i else np.inf, r) for i, r in enumerate(C) if i == 0 or r["clock"] - T[i - 1] >= QUIET]
    return on, [s for s in np.arange(a - AROUND + SIDE, T[-1] + AROUND - SIDE + 1, STRIDE) if np.abs(T - s).min() >= FAR]


def sound(dep, a0, long):
    """Levels and clicks from the clock a0 on, put together from pieces of four minutes."""
    F = w.recordings(dep); C = np.array([w.clock(n) for n, _, _ in F]); n = int(long * l.FB) + 1; L = np.zeros(n, np.uint8); T, S = [np.zeros(0)], [np.zeros(0)]; size = int(round(scan.STEP * l.FB))
    for i in range(max(0, int(np.searchsorted(C, a0)) - 1), min(len(F), int(np.searchsorted(C, a0 + long)) + 1)):
        name, big, _ = F[i]
        for tile in range(int(np.ceil(w.length(name) / scan.STEP))):
            b = tile * scan.STEP; at = C[i] + b - a0
            if at > long or at + scan.STEP < 0: continue
            p = pathlib.Path(KEEP) / dep / f"{w.stamp(name)}_{tile:02d}.npz"
            if not p.exists(): scan.KEEP = KEEP; scan.read((dep, name, big, tile))
            if not p.exists(): continue
            y = np.load(p); t0 = float(y["t0"]); t = y["t"] + t0; k = (t >= b) & (t < b + scan.STEP); T.append(t[k] + C[i] - a0); S.append(y["s"][k].astype("f8")); j = int(round((b - t0) * l.FB)); P = y["L"][max(0, j):j + size]; o = int(round(at * l.FB)) + max(0, -j)
            P = P[max(0, -o):]; o = max(0, o); P = P[:max(0, n - o)]; L[o:o + len(P)] = P
    t = np.concatenate(T); k = np.argsort(t); return dict(L=L, t=t[k], s=np.concatenate(S)[k])


def clicks(C, a0):
    """Times of the clicks of the calls themselves, in s from a0."""
    return np.sort(np.concatenate([r["clock"] - a0 + np.r_[0, np.cumsum([float(x) for x in r["gaps"].split()])] / 1e3 for r in C]))


def table(z, long, calls):
    """Rule 9 without its scale: for every 5 s and delay the sum and number of the values, and for every 5 s their squares, so that each moment can be scaled by itself. The clicks of the calls do not count."""
    t, s = z["t"], z["s"]; i = np.searchsorted(calls, t); own = np.minimum(np.abs(t - calls[np.maximum(i - 1, 0)]), np.abs(calls[np.minimum(i, len(calls) - 1)] - t)) < .003; nt, nd = int(long / l.COLUMN), int(l.FAR / l.BIN) + 3; A, N = np.zeros((nt, nd), np.float32), np.zeros((nt, nd), np.float32); Q = np.zeros((nt, 3))      # squares, their number, clicks
    for a in np.arange(0, long, 300.):
        k = np.flatnonzero((t >= a) & (t < a + 300) & ~own); g = (t > a - 1.2) & (t < a + 301.2)
        if len(k) == 0: continue
        R = l.rows(z["L"], t[k], s[k], t[g], s[g], nd, 1); B, M = l.columns(R, t[k], nt); A += B; N += M; c = np.minimum((t[k] / l.COLUMN).astype(int), nt - 1); y = R[:, 22:]; np.add.at(Q, (c, 0), np.nansum(y ** 2, 1)); np.add.at(Q, (c, 1), np.isfinite(y).sum(1)); np.add.at(Q, (c, 2), 1)
    return A, N, Q


def kept(C, a0, long):
    """Table of an encounter and its holes."""
    z = sound(C[0]["deployment"], a0, long); T = table(z, long, clicks(C, a0)); return T, np.array([(z["L"][int(k * l.COLUMN * l.FB):int((k + 1) * l.COLUMN * l.FB)] == 0).mean() > .95 for k in range(len(T[0]))])


def around(T, holes, k, before=False):
    """Values of 20 minutes to each side of step k, every five minutes over their own root mean square, and the listeners. None if a hole lies near."""
    A, N, Q = T; n = int(SIDE / l.COLUMN)
    if before: return f.listeners(*scaled(A, N, Q, k - n, n), n) if k >= n and not holes[k - 36:k].any() else None
    if k < n or k + n > len(A) or holes[k - 36:k + 180].any(): return None
    A, N = scaled(A, N, Q, k - n, 2 * n); return f.values(A, N), f.listeners(A, N, n), n


def scaled(A, N, Q, first, steps):
    """Every five minutes from step `first` on over their own root mean square."""
    A, N = A[first:first + steps].copy(), N[first:first + steps].copy()
    for a in range(0, steps, 60):
        x = Q[first + a:first + a + 60].sum(0)
        if x[2] >= 8: A[a:a + 60] /= np.sqrt(x[0] / x[1])
        else: A[a:a + 60] = 0; N[a:a + 60] = 0
    return A, N


COLUMNS = "encounter training deployment moment what quiet call kind caller own_ms delay age strength last before next way goes".split()


def job(a):
    """All listeners of one encounter."""
    e, taught, C, test = a; on, free = moments(C); a0 = C[0]["clock"] - AROUND; long = C[-1]["clock"] + AROUND - a0; T, holes = kept(C, a0, long); o = []
    for what, s, quiet, r in [*(("bout", *x) for x in on), *((f"{b:.0f} s before", s - b, quiet, r) for s, quiet, r in on for b in (QUIET, LONG_QUIET) if quiet >= b), *(("quiet", s, 0, None) for s in free)]:
        x = around(T, holes, int((s - a0) / l.COLUMN)); own = [delay(c) for c in C if 0 <= c["clock"] - s < 60 and readable(c) and heard(c)]; base = dict(encounter=e, training=int(taught), deployment=C[0]["deployment"], moment=round(s, 3), what=what, quiet=round(min(quiet, 1e5), 1) if r else "", call=key(r) if r else "", kind=r["kind"] if r else "", caller=" ".join(f"{d:.1f}" for d in own))
        if x is None: o.append(dict(base, what="hole")); continue
        V, H, k = x
        for h in H: m = f.after(V, h, k); near = [d for d in own if abs(d - m["delay"]) < SAME]; o.append(dict(base, own_ms=near[0] if near else "", **{n: round(float(v), 4) for n, v in m.items()}))
        if not H: o.append(base)
    return o


def write(name, R, columns):
    with open(name, "w", newline="") as h: W = csv.DictWriter(h, columns, restval="", lineterminator="\n"); W.writeheader(); W.writerows(R)


def make(out, *only):
    """only: training or test"""
    E = [x for x in encounters() if not only or x[1] == (only[0] == "training")]; E.sort(key=lambda x: x[2][0]["clock"] - x[2][-1]["clock"])
    with Pool(4) as p: R = sorted((r for o in p.imap_unordered(job, [(*x, 0) for x in E], chunksize=1) for r in o), key=lambda r: (r["encounter"], r["moment"], r.get("delay", 0)))
    write(out, R, COLUMNS); print(len(E), "encounters,", len({(r["encounter"], r["what"], r["moment"]) for r in R}), "moments")


# the blind look at the calls that begin the bouts
def bouts(a):
    e, _, C = a; on, _ = moments(C); a0 = C[0]["clock"] - AROUND; long = C[-1]["clock"] + SIDE - a0; T, holes = kept(C, a0, long); o = []
    for s, quiet, r in on:
        x = around(T, holes, int((s - a0) / l.COLUMN), before=True)
        if x: o.append(dict(encounter=e, call=key(r), listeners=len(x)))
    return o


def who(out):
    with Pool(4) as p: R = [r for o in p.imap(bouts, [x for x in encounters() if not x[1]], chunksize=1) for r in o]
    write(out, R, ["encounter", "call", "listeners"]); print(len(R), "bouts with", sum(r["listeners"] for r in R), "listeners in", len({r["encounter"] for r in R}), "encounters")


def draw(table, folder):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; import cards
    eye, _ = q.words(); B = [r["call"] for r in read(table) if r["call"] not in eye]; D = {key(r): r for r in q.calls()}; g = np.random.default_rng(len(B)); B = [B[i] for i in g.permutation(len(B))]; folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    for a in range(0, len(B), cards.CALLS):
        fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75)
        for x in ax.ravel(): x.set_visible(False)
        for i, c in enumerate(B[a:a + cards.CALLS]): x = ax[i % 8, i // 8]; x.set_visible(True); cards.call(x, D[c], KEEP, a + i + 1)
        fig.tight_layout(pad=.3); fig.savefig(folder / f"call{a // cards.CALLS + 1:02d}.png"); plt.close(fig)
    write(folder / "key.csv", [dict(number=i + 1, call=c) for i, c in enumerate(B)], ["number", "call"]); print(len(B), "calls to look at,", len(read(table)) - len(B), "have their word already")


def join(folder, words):
    """Lines like "17 call" and "18 not"."""
    said = dict(x.split() for x in open(words) if x.strip()); write(HERE / "looks.csv", [dict(call=r["call"], eye=said[r["number"]]) for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv"))], ["call", "eye"])


# made-up answers
def hushed(V, k, X, first, n, g):
    """The line is gone for n steps from step `first` on: its bins get values from 40 to 120 bins away."""
    V = V.copy()
    for i in range(first, min(first + n, len(X), len(V) - k)):
        d, e = int(np.floor(X[i] + .5)), int(g.choice([-1, 1]) * g.integers(40, 121))
        if 6 <= d < V.shape[1] - 6: x = int(np.clip(d + e, f.LOW + 6, V.shape[1] - 8)); V[k + i, d - 6:d + 7] = V[k + i, x - 6:x + 7]
    return V


def bent(V, k, X, v, g):
    """The line goes v ms/s faster to later echoes for two minutes and stays shifted from there on."""
    old, V = V, hushed(V, k, X, 0, len(X), g)
    for i in range(min(len(X), len(V) - k)):
        d = int(np.floor(X[i] + .5)); e = d + int(round(v * l.COLUMN * min(i + .5, 24) / l.BIN))
        if 6 <= d < V.shape[1] - 6 and f.LOW + 6 <= e < V.shape[1] - 7: V[k + i, e - 6:e + 7] = old[k + i, d - 6:d + 7]
    return V


ANSWERS = {"silent for 15 s": lambda V, k, X, g: hushed(V, k, X, 0, 3, g), "silent for 30 s": lambda V, k, X, g: hushed(V, k, X, 0, 6, g), "turns by .4 ms/s, up or down": lambda V, k, X, g: bent(V, k, X, .4 * g.choice([-1, 1]), g),
           "comes up by .2 ms/s more": lambda V, k, X, g: bent(V, k, X, -.2, g), "comes up by .4 ms/s more": lambda V, k, X, g: bent(V, k, X, -.4, g), "ends its hunt within 5 minutes": lambda V, k, X, g: hushed(V, k, X, int(g.integers(0, 60)), 999, g)}


def made_up(a):
    """At the quiet moments of a training encounter: what is measured with no answer and with each made-up one."""
    e, _, C = a; _, free = moments(C); a0 = C[0]["clock"] - AROUND; long = C[-1]["clock"] + AROUND - a0; T, holes = kept(C, a0, long); g = np.random.default_rng(e); o = []
    for s in free:
        x = around(T, holes, int((s - a0) / l.COLUMN))
        for n, h in enumerate(x[1] if x else []):
            V, _, k = x; k0, y, v = int(h[-1, 0]), float(h[-1, 1]), int(h[-1, 2]); m = f.on(V, k0, y, v, 1); k1, y1, v1 = (int(m[-1][0]), float(m[-1][1]), int(m[-1][2])) if m else (k0, y, v); X = np.r_[[q[1] for q in m], f.path(V, k1, y1, v1, 1, 36)[0]][k - 1 - k0:]
            for name, make_it in (("none", lambda V, k, X, g: V), *ANSWERS.items()): o.append(dict(encounter=e, moment=round(s, 3), listener=n, answer=name, **{c: round(float(u), 4) for c, u in f.after(make_it(V, k, X, g), h, k).items()}))
    return o


def planted(out):
    E = [x for x in encounters() if x[1]]; E.sort(key=lambda x: x[2][0]["clock"] - x[2][-1]["clock"])
    with Pool(4) as p: R = sorted((r for o in p.imap_unordered(made_up, E, chunksize=1) for r in o), key=lambda r: (r["encounter"], r["moment"], r["listener"], r["answer"]))
    write(out, R, list(R[0])); print(sum(r["answer"] == "none" for r in R), "listeners at quiet moments,", len(ANSWERS), "made-up answers each")


# the count
def past(R): c = lambda n: np.array([float(r[n]) for r in R]); return np.c_[np.ones(len(R)), c("strength"), c("last"), np.log(c("age")), np.abs(c("before"))]


def next_moves(R):
    """hush, turn, rise, over of every listener; not a number where the sound ends too soon."""
    c = lambda n: np.array([float(r[n] or "nan") for r in R]); return np.c_[c("next"), np.abs(c("way") - c("before")), c("way") - c("before"), (c("goes") < 10).astype(float)]


def read(name): return [r for r in csv.DictReader(open(HERE / name))]


def weights(name="listeners.csv"):
    """Least squares on the quiet moments of the training encounters."""
    R = [r for r in read(name) if r["training"] == "1" and r["what"] == "quiet" and r["delay"]]; X, Y = past(R), next_moves(R); print(len(R), "listeners at quiet moments of", len({r["encounter"] for r in R}), "training encounters")
    for j, n in enumerate(NAMES): ok = np.isfinite(Y[:, j]); b = np.linalg.lstsq(X[ok], Y[ok, j], rcond=None)[0]; print(f'    "{n}": ({", ".join(f"{x:.3f}" for x in b)}),   # leaves {np.var(Y[ok, j] - X[ok] @ b) / np.var(Y[ok, j]):.0%} of the spread')


def tell(R):
    """What each listener does less what its own past foretells."""
    return next_moves(R) - past(R) @ np.array([WEIGHTS[n] for n in NAMES]).T


def by_moment(R):
    """Mean over the listeners of a moment, without a line that is the caller's own."""
    R = [r for r in R if r["delay"] and not r["own_ms"]]; D = {}
    if R:
        for r, x in zip(R, tell(R)): D.setdefault((r["encounter"], r["what"], r["moment"]), (r, []))[1].append(x)
    return [(r, np.nanmean(x, 0)) for r, x in D.values()]


def compare(on, free, j):
    """Encounter of every bout and what its listeners do less the mean of the quiet moments of the encounter (of its deployment, of all, if there are fewer than five)."""
    o = []; free = [(r, x[j]) for r, x in free if np.isfinite(x[j])]
    for r, x in on:
        if not np.isfinite(x[j]): continue
        for same in ("encounter", "deployment", None):
            c = [v for s, v in free if same is None or s[same] == r[same]]
            if len(c) >= 5: break
        o.append((r["encounter"], x[j] - np.mean(c)))
    return o


def sums(D): return np.array([[sum(d for x, d in D if x == e), sum(x == e for x, _ in D)] for e in sorted({e for e, _ in D})], float).reshape(-1, 2)


def lots(D, draws=100000, seed=1):
    """The sum of every encounter keeps or changes its sign by lot: share of draws as far from zero as what was seen."""
    a = sums(D)[:, 0]; g = np.random.default_rng(seed); return float((np.abs((2. * g.integers(0, 2, (draws, len(a))) - 1) @ a) >= abs(a.sum()) - 1e-9).mean())


def limits(D, draws=20000, seed=1):
    """95% limits of the mean, by drawing encounters."""
    a = sums(D); b = a[np.random.default_rng(seed).integers(0, len(a), (draws, len(a)))].sum(1); return np.percentile(b[:, 0] / b[:, 1], (2.5, 97.5))


def ask(R, title):
    """The four counts. An answer needs p of .0125 or less, must be new at the call, and a silence must also be there where the caller is known to be another whale."""
    M = by_moment(R); of = lambda what: [m for m in M if m[0]["what"] == what]; free = of("quiet"); print(title); seen = []
    for j, n in enumerate(NAMES):
        least = LONG_QUIET if n == "over" else QUIET; on = [m for m in of("bout") if float(m[0]["quiet"]) >= least]; D = compare(on, free, j)
        if len({e for e, _ in D}) < 6: print(f"   {NAMES[n]}: too few"); continue
        t = np.mean([d for _, d in D]); a, b = limits(D); p = lots(D); full = FULL[n]; most = min(1., max(0., (a if full < 0 else b) / full))
        early = {m[0]["call"]: m[1][j] for m in of(f"{least:.0f} s before")}; new = [(r["encounter"], x[j] - early[r["call"]]) for r, x in on if np.isfinite(x[j] - early.get(r["call"], np.nan))]; other = compare([m for m in on if m[0]["caller"]], free, j)
        said = lambda D: f"{np.mean([d for _, d in D]):+.3f} in {len(D)} bouts of {len({e for e, _ in D})} encounters, p = {lots(D):.2g}" if len(D) else "none"; same = lambda D: len(D) > 0 and np.mean([d for _, d in D]) * t > 0 and lots(D) <= .05; yes = p <= .05 / len(NAMES) and same(new) and (n != "hush" or t > 0 or same(other)); seen += [n] * yes
        print(f"   {NAMES[n]}: {t:+.3f} ({a:+.3f} to {b:+.3f}) in {len(D)} bouts of {len({e for e, _ in D})} encounters, p = {p:.2g}. If every listener answered it would be {full:+.2f}, so at most {most:.0%} do.\n      less the same {least / 60:.0f} minutes before the call: {said(new)}; where the echo of the caller is read: {said(other)}")
    return seen


def count(name="listeners.csv"):
    out = {r["call"] for r in read("looks.csv") if r["eye"] == "not"}; R = [r for r in read(name) if r["call"] not in out]; test = [r for r in R if r["training"] == "0"]; n = lambda Q: len({(r["encounter"], r["what"], r["moment"]) for r in Q}); h = [r for r in test if r["delay"]]; on = [r for r in h if r["what"] == "bout"]
    print(f"{len(out)} bouts are left out because the eye takes their first call for none. {n(R)} moments in {len({r['encounter'] for r in R})} encounters, {n([r for r in R if r['what'] == 'hole'])} left out for a hole in the sound. In the {len({r['encounter'] for r in test})} encounters of the test: {n([r for r in test if r['what'] == 'bout'])} bouts, {n(on)} of them with {len(on)} listeners in {len({r['encounter'] for r in on})} encounters ({sum(bool(r['own_ms']) for r in on)} lines are the caller's own and left out), {n([r for r in h if r['what'] == 'quiet'])} quiet moments with {sum(r['what'] == 'quiet' for r in h)}\n")
    seen = ask(test, "TEST ENCOUNTERS: after a whale begins to call, less the quiet moments of the same encounter"); print("\nVERDICT:", "an answer is seen: " + ", ".join(seen) if seen else "no answer seen", "\n\nWithout a vote")
    ask([r for r in R if r["training"] == "1"], "training encounters"); ask(R, "all encounters")
    for k in ("fast", "slower"): ask([r for r in test if r["what"] == "quiet" or r["kind"] == k], f"test, bouts that begin with a {k} call")


def power(name="planted.csv", encounters_=54, bouts=4, long=2, tries=1000):
    """Encounters of the training drawn by lot with replacement. In each some quiet moments play the bouts, others the time before them, and each listener at a bout gives the made-up answer with a set chance."""
    encounters_, bouts, long, tries = map(int, (encounters_, bouts, long, tries)); G = {}
    for r in read(name): G.setdefault(r["answer"], []).append(r)
    known = past(G["none"]) @ np.array([WEIGHTS[n] for n in NAMES]).T; T = {a: next_moves(Q) - known for a, Q in G.items()}; none = T["none"]; M = {}
    for i, r in enumerate(G["none"]): M.setdefault(r["encounter"], {}).setdefault(r["moment"], []).append(i)
    print("if every listener answers, the four measures change by"); [print(f"   {a}: " + ", ".join(f"{n} {x:+.3f}" for n, x in zip(NAMES, np.nanmean(T[a] - none, 0)))) for a in ANSWERS]
    E = [e for e in M if len(M[e]) >= 2 * bouts + 5]; g = np.random.default_rng(1); print(f"{len(E)} training encounters with {2 * bouts + 5} or more quiet moments with listeners. Share of {tries} tries in which an answer is seen, with {encounters_} encounters and {bouts} bouts in each ({long} for the end of the hunt)")
    far = lambda a: abs(a.sum()) / np.sqrt((a ** 2).sum())
    for a, share in [("none", 0.)] + [(a, x) for a in ANSWERS for x in (.2, .5, 1.)]:
        hits = np.zeros(5)
        for _ in range(tries):
            Z, Y = np.zeros((encounters_, 4)), np.zeros((encounters_, 4))
            for c, e in enumerate(g.choice(E, encounters_)):
                m = list(M[e].values()); k = g.permutation(len(m)); at = [np.nanmean([T[a if g.random() < share else "none"][q_] for q_ in m[i]], 0) for i in k[:bouts]]; early = np.array([np.nanmean(none[m[i]], 0) for i in k[bouts:2 * bouts]]); rest = np.nanmean([np.nanmean(none[m[i]], 0) for i in k[2 * bouts:]], 0); at = np.array(at)
                for j, b in ((slice(0, 3), bouts), (slice(3, 4), long)): Z[c, j] = np.nansum(at[:b, j] - rest[j], 0); Y[c, j] = np.nansum(at[:b, j] - early[:b, j], 0)
            hit = np.array([far(Z[:, j]) > 2.498 and far(Y[:, j]) > 1.96 and Z[:, j].sum() * Y[:, j].sum() > 0 for j in range(4)]); hits += np.r_[hit, hit.any()]
        print(f"   {a}, {share:.0%} of the listeners: " + ", ".join(f"{n} {x:.0%}" for n, x in zip([*NAMES, "ANY"], hits / tries)))


if __name__ == "__main__":
    do = sys.argv[1] if sys.argv[1:] else ""
    {"moments": make, "who": who, "draw": draw, "join": join, "planted": planted, "weights": weights, "power": power}.get(do, count)(*sys.argv[2:])
