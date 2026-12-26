#!/usr/bin/env python3
"""Can voices find a step like Dominica's where there is one? And how much of its voice does a caller keep? Both are asked of callers that are known by their direction: the calls of T-1539 on a towed line of hydrophones off Hawaii.

    python3 known.py voices FOLDER PROCESSES known-voices.csv       reads the minutes that hold these calls, 170 MB each, one hydrophone, and keeps no sound (FOLDER: room for one minute per process)
    python3 known.py sums known-recordings.csv PROCESSES             reads these minutes once more: size, MD5 and SHA-256 of each, with the number of its calls
    python3 known.py count known-voices.csv alone.csv looks.csv     without sound, needs the tables of T-1539 in ../ (work.py copies them)

The voices are made as in voice.py, from the same filter and the same 444 samples of each click. The rules stood in the dated note of plan.md before we compared two voices from there.
"""
import csv, hashlib, os, pathlib, subprocess, sys
import numpy as np
from collections import defaultdict
from multiprocessing import Pool
import direction as d, voice, whale as w

BUCKET = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/"
RATE, OTHER = 500000, 1.                               # samples a second; ms, from here on two calls come from two whales
PARTS = (("after .6 to 2.5 s", d.SHORT), ("after 2.5 to 10 s", d.LONG), ("1 to 5 minutes apart", d.LATER))


def chosen():
    """Calls that are clear or likely (direction.py) and whose angle can be used, with file and second in it."""
    R, E = d.tables(); likely, clear = d.rules(R); enc = {r["encounter"]: r for r in E}; M = defaultdict(list); o = []
    for r in csv.DictReader(open(d.UP / "hawaii-codas-minutes.csv")): M[r["encounter"]].append((float(r["start"]), r["file"]))
    for v in M.values(): v.sort()
    for r in R:
        if not (likely(r) or clear(r)) or {"endfire", "turning"} & set(r["flags"].split()): continue
        v = M[r["encounter"]]; t = float(r["start"]); a, f = v[int(np.searchsorted([m[0] for m in v], t, "right")) - 1]; o.append(dict(encounter=r["encounter"], start=r["start"], file=f, at=t - a + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1e3, ear=int(enc[r["encounter"]]["pair"].split()[0])))
    return o


def shape(x, t):
    """444 thinned samples of the click near second t, its strongest pulse at sample 48, as whale.py keeps them."""
    from scipy.signal import resample_poly
    a = round((t - .03) * RATE)
    if a < 0 or a + 25000 > len(x): return None
    y = w._thin(np.concatenate([np.zeros(28, "f4"), resample_poly(x[a:a + 25000].astype("f4"), 2, 5).astype("f4"), np.zeros(28, "f4")]), w.THIN, w.Q); w._high(y, w.HIGH); e = w._energy(y, 10); p = 1350 + int(e[1350:1651].argmax()); return y[p - w.PRE:p + w.LONG - w.PRE]


def read(a):
    """One minute: load, check, cut, throw away."""
    import soundfile as sf
    name, digest, C, folder = a; raw = pathlib.Path(folder) / f"{os.getpid()}.flac"; subprocess.run(["curl", "-sSf", "--retry", "5", "-o", str(raw), BUCKET + name], check=True); b = raw.read_bytes()
    if hashlib.new("md5" if len(digest) == 32 else "sha256", b).hexdigest() != digest: raise ValueError(f"{name} is not the file of T-1539")
    n = len(b); del b; x, fs = sf.read(raw, dtype="int16", always_2d=True); raw.unlink(); assert fs == RATE; o = []
    for c in C:
        s = [shape(x[:, c["ear"]], t) for t in c["at"]]
        if all(v is not None and np.abs(v).max() > 0 for v in s): o.append((c["encounter"], c["start"], *map(voice.write, voice.rows(np.stack([v / np.abs(v).max() for v in s]), w.F4))))
    return o, n


def minutes():
    """The minutes that hold the chosen calls: {name: calls}, and the lists of T-1539: {name: (path, its MD5 or SHA-256)}."""
    by = defaultdict(list); [by[c["file"]].append(c) for c in chosen()]
    return by, {pathlib.Path(n).stem: (n, s) for f in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5") for s, n, *_ in (l.split(maxsplit=2) for l in (d.UP / f).read_text().splitlines())}


def total(a):
    import urllib.request
    name, digest, n = a
    for k in range(5):
        try:
            m, h, size = hashlib.md5(), hashlib.sha256(), 0
            with urllib.request.urlopen(BUCKET + name, timeout=60) as r:
                while b := r.read(1 << 20): m.update(b); h.update(b); size += len(b)
            if digest not in (m.hexdigest(), h.hexdigest()): raise ValueError(f"{name} is not the file of T-1539")
            return [name, size, m.hexdigest(), h.hexdigest(), n]
        except OSError as e: err = e
    raise err


def sums(out, procs):
    by, known = minutes()
    with Pool(int(procs)) as pool: T = pool.map(total, [(*known[f], len(C)) for f, C in sorted(by.items())], chunksize=1)
    with open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["file", "bytes", "md5", "sha256", "calls"]); W.writerows(T)
    print(len(T), "minutes,", sum(t[4] for t in T), "calls,", round(sum(t[1] for t in T) / 1e9, 1), "GB, each as in the lists of T-1539")


def voices(folder, procs, out):
    by, sums = minutes(); O = []; size = 0
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True); w.clicks(np.random.default_rng(0).normal(size=w.FS).astype("f4"))
    with Pool(int(procs)) as pool:
        for k, (o, n) in enumerate(pool.imap_unordered(read, [(*sums[f], C, folder) for f, C in sorted(by.items())])): O += o; size += n; k % 40 or print(k, "of", len(by), "minutes,", len(O), "voices", flush=True)
    with open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["encounter", "start", "odd", "even"]); W.writerows(sorted(O))
    print(sum(map(len, by.values())), "calls in", len(by), "minutes,", len(O), "voices,", round(size / 1e9, 1), "GB read")


def count(voices, alone, looks):
    """Everything here takes all pairs alike. Limits come from 2,000 drawings of stretches of five minutes."""
    import next as nx
    R, E = d.tables(); likely, clear = d.rules(R); group = {r["encounter"]: r["field_encounter"] for r in E}; V = {(r["encounter"], r["start"]): r for r in nx.tables(voices)}; at = {k: i for i, k in enumerate(V)}; O, Q = (voice.read([r[k] for r in V.values()]) for k in ("odd", "even")); half = np.maximum((O * Q).sum(1), 0); K = nx.Alone(alone, nx.voters(nx.tables(looks))).keeps(); edge = [a for a, _ in nx.CLASSES] + [nx.CLASSES[-1][1]]
    print(f"{len(V)} calls with a voice, halves alike by {np.median(half):.2f} in the middle")
    for name, ok in (("Likely calls", likely), ("Clear calls", clear)):
        by = defaultdict(list); T = []
        for r in R:
            if ok(r): by[r["encounter"]].append(r)
        for e, v in by.items():
            v.sort(key=lambda r: float(r["start"])); u = [at.get((e, r["start"])) for r in v]; a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms"))
            for i in range(len(v)):
                for j in range(i + 1, len(v)):
                    q = a[j] - b[i]
                    if q >= d.LATER[1]: break
                    part = 0 if j == i + 1 and d.SHORT[0] <= q < d.SHORT[1] else 1 if j == i + 1 and d.LONG[0] <= q < d.LONG[1] else 2 if q >= d.LATER[0] else None
                    if part is not None and u[i] is not None and u[j] is not None: T.append((part, abs(m[i] - m[j]), voice.alike(O, Q, np.array([u[i]]), np.array([u[j]]))[0], np.sqrt(half[u[i]] * half[u[j]]), K[min(len(K) - 1, max(0, np.searchsorted(edge, q, "right") - 1))], hash_(e, b[i]), group[e] == "1706-58"))
        T = np.array(T); say(name + ", all encounters", T); say(name + ", 19 July 2017", T[T[:, 6] == 1]); say(name + ", the other encounters", T[T[:, 6] == 0]); apart(name, T)


def hash_(e, t): return int(hashlib.md5(f"{e} {int(t // 300)}".encode()).hexdigest()[:12], 16)


def say(name, T):
    same, other = T[:, 1] <= d.SAME, T[:, 1] >= OTHER; B = np.unique(T[:, 5], return_inverse=True)[1]; n = B.max() + 1; D = np.random.default_rng(0).integers(0, n, (2000, n)); c = np.vstack([np.ones(n), np.stack([np.bincount(v, minlength=n) for v in D])])
    s = lambda k, v: c @ np.bincount(B[k], v[k], n); part = [T[:, 0] == p for p in range(3)]; ratio = lambda k: s(k, T[:, 2]) / np.maximum(s(k, T[:, 3]), 1e-9); f = lambda v, u=1, p=2: f"{u * v[0]:.{p}f} ({u * np.nanpercentile(v[1:], 2.5):.{p}f} to {u * np.nanpercentile(v[1:], 97.5):.{p}f})"
    print(f"\n{name}")
    for p, (lab, _) in enumerate(PARTS): print(f"   {lab}: one direction {(part[p] & same).sum()} pairs, alike {f(ratio(part[p] & same))}. Two directions {(part[p] & other).sum()} pairs, alike {f(ratio(part[p] & other))}")
    told = same | other; o = ratio(part[2] & told); X, Y, Z = [], [], []
    for p in (0, 1):
        k = part[p] & told; one = s(k, np.ones(len(T))); X.append(s(k & same, np.ones(len(T))) / np.maximum(one, 1)); r = ratio(k); keep = s(k, T[:, 4]) / np.maximum(one, 1); Y.append((r - o) / (keep - o)); own = ratio(part[p] & same); two = ratio(part[p] & other); Z.append((r - o) / (own - o))
    for lab, v in (("by direction", X), ("by voice, as in the count", Y), ("by voice, if callers keep what those from one direction do here", Z)): print(f"   the same whale next, {lab}: {f(v[0], 100, 0)} after short pauses, {f(v[1], 100, 0)} after long ones, step {f(v[1] - v[0], 100, 0)}")


def apart(name, T):
    """Looked at after the count: does a neighbour hide within the .3 ms that pass for one direction?"""
    B = np.unique(T[:, 5], return_inverse=True)[1]; n = B.max() + 1; D = np.random.default_rng(0).integers(0, n, (2000, n)); c = np.vstack([np.ones(n), np.stack([np.bincount(v, minlength=n) for v in D])]); s = lambda k, v: c @ np.bincount(B[k], v[k], n); r = lambda k: s(k, T[:, 2]) / np.maximum(s(k, T[:, 3]), 1e-9); print(f"\n{name}, how alike next calls sound by how far their directions lie apart")
    for p, lab in ((0, PARTS[0][0]), (1, PARTS[1][0])): print(f"   {lab}: " + ". ".join(f"{a:g} to {b:g} ms {k.sum()} pairs, alike {v[0]:.2f} ({np.nanpercentile(v[1:], 2.5):.2f} to {np.nanpercentile(v[1:], 97.5):.2f})" for a, b in ((0, .05), (.05, d.SAME), (.05, .1), (.1, .2), (.2, d.SAME)) for k in [(T[:, 0] == p) & (T[:, 1] >= a) & (T[:, 1] < b)] for v in [r(k)]))


if __name__ == "__main__":
    if sys.argv[1:2] == ["voices"]: voices(*sys.argv[2:5])
    elif sys.argv[1:2] == ["sums"]: sums(*sys.argv[2:4])
    elif sys.argv[1:2] == ["count"]: count(*sys.argv[2:5])
    else: sys.exit(__doc__)
