#!/usr/bin/env python3
"""The second program of plan.md, written from its text and not from the other programs. It reads the sound again, with a filter, clicks, voices, encounters, pairs, weights and limits of its own.
The voice is the plain envelope after the main pulse, in dB, without matching.

    python3 recount.py read calls.csv alone.csv recount.npz PROCESSES [looks.csv]     from the archive: every call of an encounter with both kinds of pairs, and 300 whales that click alone, by lot
    python3 recount.py pack recount.npz recount-voices.csv recount-alone.csv          the same as text: 103 numbers for each voice, two letters each, in 4,096 steps from -.6 to .6
    python3 recount.py count calls.csv recount.npz [looks.csv]                        the count, without sound. Instead of the .npz the two tables: recount-voices.csv,recount-alone.csv

looks.csv, the words of the blind look: recorders with more than a third of "not" are left out. Then the count once more without the single calls that were struck out. Several tables of a kind are given with commas between them. The reader of the archive (whale.sound) is the one thing that both programs share.
"""
import csv, hashlib, sys
import numpy as np
from collections import defaultdict
from scipy.signal import butter, hilbert, sosfiltfilt

FROM, TO, STEP = 1.5e-3, 6.6e-3, .05e-3                  # s after the main pulse
EDGES = [.6, 1.5, 2.5, 4, 6, 10]                         # s of silence
WHALES, DRAWS, KEEPERS = 300, 10000, 200


def rows(names): return [r for n in names.split(",") for r in csv.DictReader(open(n))]


def struck(looks):
    """Recorders without a vote, the single calls that the eye struck out, and the recorders that vote."""
    n = defaultdict(list)
    for r in rows(looks) if looks else []: n[r["deployment"]].append((r["call"], r["eye"] == "not"))
    no = {d for d, v in n.items() if 3 * sum(x for _, x in v) > len(v)}; return no, {(d, c) for d, v in n.items() for c, x in v if x}, set(n) - no


# ---------------------------------------------------------------- calls and pairs
def echo_of(a, b):
    """Click times of two calls. Lag of b behind a if they are one call heard twice, else None."""
    best = None
    for x in a:
        for y in b:
            lag = y - x; hit = sum(np.abs(b - u - lag).min() <= 1.5e-3 for u in a)
            if hit >= 4 and hit >= min(len(a), len(b)) - 1 and (best is None or hit > best[0]): best = hit, lag
    return best and best[1]


def encounters(calls, out=()):
    """Lists of calls (place, times of the clicks, name), echoes left out, a new list after six hours."""
    P = defaultdict(list)
    for r in rows(calls):
        if r["deployment"] in out: continue
        P[r["deployment"]].append((float(r["clock"]) + np.concatenate([[0], np.cumsum([float(g) / 1e3 for g in r["gaps"].split()])]), r["file"], float(r["start"])))
    E = []
    for place, C in sorted(P.items()):
        C.sort(key=lambda c: c[0][0]); gone = set()
        for i, a in enumerate(C):
            j = i + 1
            while j < len(C) and C[j][0][0] - a[0][0] < .5:
                lag = echo_of(a[0], C[j][0])
                if lag is not None: gone.add(j if lag > 0 else i)
                j += 1
        last = None
        for i, c in enumerate(C):
            if i in gone: continue
            if last is None or c[0][0] - last >= 6 * 3600: E.append([])
            E[-1].append((place, *c)); last = c[0][0]
    return E


def pairs(C):
    """For one encounter: next calls after a short and after a long pause, with the pause, and all calls 1 to 5 minutes apart."""
    q = [(i, i + 1, b[1][0] - a[1][-1]) for i, (a, b) in enumerate(zip(C, C[1:]))]
    return [x for x in q if .6 <= x[2] < 2.5], [x for x in q if 2.5 <= x[2] < 10], [(i, j, 0) for i in range(len(C)) for j in range(i + 1, len(C)) if 60 <= C[j][1][0] - C[i][1][-1] < 300]


# ---------------------------------------------------------------- the sound
def listen(name, size, a, b):
    import whale as w
    x, t0 = w.sound(name, size, max(0., a), min(w.length(name), b)); x = sosfiltfilt(butter(4, [3000, 22000], "bandpass", fs=w.FS, output="sos"), np.asarray(x, float)); return np.abs(hilbert(x)), t0, w.FS


def curve(e, i, fs):
    """Envelope in dB after a main pulse at sample i, mean of .1 ms every .05 ms."""
    n = int(.1e-3 * fs); c = np.concatenate([[0], np.cumsum(e[i:i + int((TO + .3e-3) * fs)])]); k = np.round(np.arange(FROM, TO + 1e-9, STEP) * fs).astype(int); k = k[k + n < len(c)]; v = 20 * np.log10((c[k + n - n // 2] - c[k - n // 2]) / n + 1e-12)
    return v if len(v) == len(np.arange(FROM, TO + 1e-9, STEP)) else None


def straight(v):
    """The curve less its straight line, length 1."""
    x = np.linspace(-1, 1, len(v)); v = v - v.mean(); v = v - x * (v @ x) / (x @ x); return v / max(np.linalg.norm(v), 1e-9)


def call(a):
    """Two voices of a call: mean curve of the odd clicks and of the even ones."""
    name, size, t = a
    try:
        e, t0, fs = listen(name, size, t[0] - .1, t[-1] + .1); V = []
        for u in t: i = int((u - t0) * fs); lo = max(0, i - int(.004 * fs)); V.append(curve(e, lo + int(np.argmax(e[lo:i + int(.004 * fs)])), fs))
        if any(v is None for v in V): return None
        return straight(np.mean(V[::2], 0)), straight(np.mean(V[1::2], 0))
    except Exception as x: return repr(x)[:200]


def whale(a):
    """One whale alone: its clicks are looked for again from the first one on, each where the last gap lets us expect it. Mean likeness and mean root of the halves for each class of silence."""
    name, size, stretch, start, clicks, spacing = a
    try:
        import whale as w; b0 = max(0., 240. * stretch - 2); start += w.sound(name, size, b0, b0 + 1)[1]                     # the table counts from the first sample of the four minutes that were read
        e, t0, fs = listen(name, size, start - .1, start + 1.45 * spacing * clicks + 1); s = np.convolve(e, np.ones(int(5e-4 * fs)) / int(5e-4 * fs), "same"); i = int((start - t0) * fs); lo = max(0, i - int(.004 * fs)); T = [lo + int(np.argmax(e[lo:i + int(.004 * fs)]))]; gap = spacing * fs; level = 20 * np.log10(s[T[0]] + 1e-12)
        while len(T) < clicks:
            a, b = T[-1] + int(.7 * gap), T[-1] + int(1.43 * gap)
            if b >= len(s): break
            k = a + int(np.argmax(s[a:b])); v = 20 * np.log10(s[k] + 1e-12)
            if abs(v - level) > 8: break
            q = max(0, k - int(.002 * fs)); k = q + int(np.argmax(e[q:k + int(.002 * fs)])); gap = k - T[-1]; level = .8 * level + .2 * v; T.append(k)
        V = [curve(e, k, fs) for k in T]; n = next((i for i, v in enumerate(V) if v is None), len(V)); T, V = np.array(T[:n]) / fs, V[:n]
        if n < 12: return None
        O = np.array([straight(np.mean(V[i:i + 5:2], 0)) for i in range(n - 4)]); E = np.array([straight(np.mean(V[i + 1:i + 5:2], 0)) for i in range(n - 4)]); h = np.maximum((O * E).sum(1), 0); L = (O @ E.T + E @ O.T) / 2; o = []
        for x, y in zip(EDGES, EDGES[1:]):
            K = [(i, j) for i in range(n - 4) for j in range(i + 5, n - 4) if x <= T[j] - T[i + 4] < y]; o.append([np.mean([L[k] for k in K]), np.mean([np.sqrt(h[i] * h[j]) for i, j in K])] if K else [0, 0])
        return np.array(o)
    except Exception as x: return repr(x)[:200]


def read(calls, alone, out, procs, looks=None):
    import whale as w
    from multiprocessing import Pool
    no, _, vote = struck(looks); E = [C for C in encounters(calls, no) if all(pairs(C)[:2])]; C = [c for x in E for c in x]; A = sorted([r for r in rows(alone) if not looks or r["deployment"] in vote], key=lambda r: hashlib.sha256(f"{r['deployment']} {r['file']} {r['stretch']} {r['start']}".encode()).hexdigest())[:WHALES]
    F = {(d, w.stamp(n)): (n, s) for d in {c[0] for c in C} | {r["deployment"] for r in A} for n, s, _ in w.recordings(d)}
    with Pool(int(procs)) as p: V = p.map(call, [(*F[c[0], c[2]], c[1] - c[1][0] + c[3]) for c in C], chunksize=4); K = p.map(whale, [(*F[r["deployment"], r["file"]], int(r["stretch"]), float(r["start"]), int(r["clicks"]), float(r["spacing"])) for r in A], chunksize=2)
    bad = [v for v in V + K if isinstance(v, str)]; good = [k for k, v in enumerate(V) if v is not None and not isinstance(v, str)]; K = [k for k in K if k is not None and not isinstance(k, str)]; print(len(C), "calls in", len(E), "encounters,", len(good), "with two voices,", len(K), "of", len(A), "whales alone,", len(bad), "failed", bad[:2])
    np.savez_compressed(out, name=np.array([f"{C[k][0]} {C[k][2]}@{C[k][3]:.4f}" for k in good]), odd=np.array([V[k][0] for k in good], "f4"), even=np.array([V[k][1] for k in good], "f4"), alone=np.array(K, "f4"))


# ---------------------------------------------------------------- text, for replaying without sound
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


def pack(npz, voices, alone):
    Z = np.load(npz); f = lambda v: "".join(LETTERS[k // 64] + LETTERS[k % 64] for k in np.clip(np.round((v + .6) / 1.2 * 4095), 0, 4095).astype(int))
    with open(voices, "w", newline="") as o: W = csv.writer(o, lineterminator="\n"); W.writerow(["call", "odd", "even"]); W.writerows((n, f(a), f(b)) for n, a, b in zip(Z["name"], Z["odd"], Z["even"]))
    with open(alone, "w", newline="") as o: W = csv.writer(o, lineterminator="\n"); W.writerow([f"{k}_{a:g}_{b:g}" for a, b in zip(EDGES, EDGES[1:]) for k in ("alike", "halves")]); W.writerows([f"{x:.5f}" for x in r.ravel()] for r in Z["alone"])


def load(path):
    if "," not in path: return np.load(path)
    voices, alone = path.split(","); R = rows(voices); at = {c: i for i, c in enumerate(LETTERS)}; f = lambda s: np.array([64 * at[a] + at[b] for a, b in zip(s[::2], s[1::2])]) * 1.2 / 4095 - .6
    return dict(name=np.array([r["call"] for r in R]), odd=np.array([f(r["odd"]) for r in R]), even=np.array([f(r["even"]) for r in R]), alone=np.array([[float(x) for x in r.values()] for r in rows(alone)]).reshape(-1, len(EDGES) - 1, 2))


# ---------------------------------------------------------------- the count
def count(calls, voices, looks=None):
    no, bad, _ = struck(looks); tally(calls, voices, no, set())
    if bad: print("Without the calls that the eye struck out:"); tally(calls, voices, no, bad)


def tally(calls, voices, no, bad):
    Z = load(voices); at = {n: i for i, n in enumerate(Z["name"])}; O, E = Z["odd"].astype(float), Z["even"].astype(float); half = np.maximum((O * E).sum(1), 0); T = []
    for C in encounters(calls, no):
        C = [c for c in C if (c[0], f"{c[2]}@{c[3]:.4f}") not in bad]; k = [at.get(f"{c[0]} {c[2]}@{c[3]:.4f}") for c in C]; row = []
        for P in pairs(C):
            P = [(k[i], k[j], q) for i, j, q in P if k[i] is not None and k[j] is not None]; row.append((len(P), np.mean([(O[i] @ E[j] + E[i] @ O[j]) / 2 for i, j, _ in P]) if P else 0, np.mean([np.sqrt(half[i] * half[j]) for i, j, _ in P]) if P else 0, np.histogram([q for *_, q in P], EDGES)[0] / max(1, len(P))))
        if row[0][0] and row[1][0]: T.append(row)
    n = np.array([[c[0] for c in r] for r in T], float); m, g = (np.array([[c[k] for c in r] for r in T]) for k in (1, 2)); cls = np.array([[r[0][3], r[1][3]] for r in T]); w = np.minimum(5, n[:, 0] * n[:, 1] / (n[:, 0] + n[:, 1])); rng = np.random.default_rng(7); A = Z["alone"].astype(float)
    keep = lambda k: A[k, :, 0].sum(0) / np.maximum(A[k, :, 1].sum(0), 1e-9); Q = [keep(np.arange(len(A)))] + [keep(rng.integers(0, len(A), len(A))) for _ in range(KEEPERS)]
    def one(d, q):
        W = w[d]; r = [(W * m[d, k]).sum() / max((W * g[d, k]).sum(), 1e-9) for k in (0, 1)]; z = W * (n[d, 2] > 0); o = (z * m[d, 2]).sum() / max((z * g[d, 2]).sum(), 1e-9); k = [(W[:, None] * cls[d, j]).sum(0) @ q / W.sum() for j in (0, 1)]; return (r[0] - o) / max(k[0] - o, .05), (r[1] - o) / max(k[1] - o, .05), (r[1] - o) / max(k[0] - o, .05), *r, o, *k
    first = one(np.arange(len(T)), Q[0]); D = np.array([one(rng.integers(0, len(T), len(T)), Q[1 + rng.integers(KEEPERS)]) for _ in range(DRAWS)]); lim = lambda v: "{:+.0f} to {:+.0f}".format(*(100 * np.percentile(v, (2.5, 97.5))))
    print(f"{len(T)} encounters with both kinds of pairs, {int(n[:, 0].sum())} next calls after .6 to 2.5 s, {int(n[:, 1].sum())} after 2.5 to 10 s; {len(A)} whales alone\n   likeness in parts of what two halves have: {first[3]:.2f} and {first[4]:.2f}, calls 1 to 5 minutes apart {first[5]:.2f}; one whale keeps {first[6]:.2f} and {first[7]:.2f}")
    print(f"   the same whale calls next: {first[0]:.0%} after short pauses, {first[1]:.0%} after long ones\n   step {100 * (first[1] - first[0]):+.0f} points ({lim(D[:, 1] - D[:, 0])}), flat reading {100 * (first[2] - first[0]):+.0f} ({lim(D[:, 2] - D[:, 0])})")
    low, high = np.percentile(D[:, 2] - D[:, 0], 2.5), np.percentile(D[:, 1] - D[:, 0], 97.5); print("  ", "UNDECIDED, TOO FEW ENCOUNTERS" if len(T) < 12 else "AS OFF DOMINICA" if low > 0 else "NO STEP LIKE THE ONE OFF DOMINICA" if high < .18 else "UNDECIDED")


if __name__ == "__main__": {"read": read, "pack": pack, "count": count}[sys.argv[1]](*sys.argv[2:])
