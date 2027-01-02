#!/usr/bin/env python3
"""Do hunting whales click more slowly after another whale's call? Gulf of Mexico. plan.md gives every rule in words.

    python3 pace.py choose                     draws the calls by lot from the public tables: calls.csv
    python3 pace.py before FOLDER [JOBS]       reads the sound up to each call and keeps its clicks in FOLDER
    python3 pace.py listeners FOLDER           who is hunting in hearing when a call begins: listeners.csv
    python3 pace.py rehearse FOLDER            the count at the places without a call, half a minute earlier: as it was, shaken, and with calls and whales planted
    python3 pace.py after FOLDER [JOBS]        reads the calls with a listener and 17 s more (only when the plan is public)
    python3 pace.py score FOLDER               the count: rows.csv and the words
    python3 pace.py again                      the same words from rows.csv alone, without any sound

Needs numpy, and for the sound numba, scipy and soundfile. FOLDER is outside the repository.
"""
import csv, hashlib, pathlib, sys
from collections import defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent
SEED, MOST = 3198, 5                        # the lot; calls of one encounter at most
WINDOW, WAIT = 15., 1.                      # s before the call; s after it, from 1 s behind its last click
LOW, HIGH, REACH, FAR = .3, 2., 4., 9.      # s: a step, shortest and longest; s and dB: two clicks further apart are no pair
LIKE, BEND, MISS, SKIP = .45, 200., 3., 1   # worth of a pair 10 x (likeness - LIKE); price of a change of step, of a missed click; clicks missed in one pair at most
STOP, WORTH, ROUGH, LEAST, NEAR = 3., 20., .1, 6, 2.      # no more rows below STOP; a row counts from this worth and number of steps on; a listener: roughness, s from its last click to the call
CUT, OWN, SEAM, EDGE = .06, .004, .02, .5   # a larger change counts as this one; s around a click of a known call; s before the call where the first sound ends; s read beyond
LIMIT, LESS = 18., np.arange(0, 12.5, .5)     # dB: what the click finder keeps; by so much fainter behind the places, until as many clicks are missing as after the calls
WIDE, STAY, LOUD = .3, 48, 22.              # without a vote: the cut of T-3198, beyond which a change is left out; h, encounters closer than this at one recorder taken as one; dB, the louder listeners
FINDER = {"gulf-fast-start/whale.py": "b620a180e6feab2e167a4a57ff9cf764acf3fe51ae4cfaf882f75aa0b1604164", "gulf-mended/mended.py": "9f16f58e463fea2e00e7e1a129d38f03fba182ccb75d1acb68ed0c6052d480da"}      # the click finder of this study
LOTS, FIRST, SECOND = 100_000, .01, .05     # draws; chance allowed for the change after the calls, and for what it is more than before them
SIZES, OUT = (1, 1.5, 3, 6), (1.5, 3)       # %, slowings of a planted whale; of these the ones that can be ruled out
READS = {1.5: .009, 3: .017}                # what the count reads when all listeners slow down by so much (rehearse.txt)


# ---------------------------------------------------------------- the calls
def table(name):
    with open(UP / name, newline="", encoding="utf-8-sig") as f: return list(csv.DictReader(f))


def known():
    """Every call of T-2871, both rounds, the click finder mended: by recorder and file, the seconds of its clicks."""
    o = defaultdict(dict)
    for name in ("whole.csv", "calls.csv"):
        for r in table("gulf-mended/gulf-fast-start/" + name): t = float(r["start"]); o[r["deployment"], r["file"]].setdefault(f"{t:.4f}", np.r_[t, t + np.cumsum([float(g) for g in r["gaps"].split()]) / 1e3])
    return o


def choose():
    K = known(); no = {r["call"] for r in table("after-a-call/looks.csv") if r["eye"] == "not"}; pins = {(r["deployment"], r["file"][-21:-6]): r for r in table("gulf-fast-start/recordings.csv")}; E, why = defaultdict(dict), defaultdict(set)
    for r in table("gulf-mended/after-a-call/listeners.csv"):
        if r["what"] != "bout" or not r["delay"]: continue
        file, second = r["call"].split("@"); key = r["deployment"], r["call"]; t = K[r["deployment"], file].get(second)
        if r["call"] in no: why["struck out by eye"].add(key)
        elif t is None: why["gone in the mended reading"].add(key)
        elif t[0] < 40 or t[-1] > 3575: why["at the edge of a file"].add(key)
        else: E[int(r["encounter"])][key] = (float(t[0]), float(t[-1]), len(t), r["kind"])
    rng = np.random.default_rng(SEED); o = []
    for e in sorted(E):
        C = sorted(E[e])
        for k in sorted(rng.permutation(len(C))[:MOST]): dep, call = C[k]; a, b, n, kind = E[e][C[k]]; p = pins[dep, call.split("@")[0]]; o.append(dict(encounter=e, deployment=dep, call=call, first=f"{a:.4f}", last=f"{b:.4f}", clicks=n, kind=kind, file=p["file"], bytes=p["bytes"], md5=p["md5"]))
    write("calls.csv", o); print(f"{sum(map(len, E.values()))} calls that begin a bout while an echo line of a hunting whale can be followed, in {len(E)} encounters. Drawn: {len(o)} calls, {sum(r['kind'] == 'fast' for r in o)} fast and {sum(r['kind'] != 'fast' for r in o)} slower. Left out before the draw: " + ", ".join(f"{len(v)} {k}" for k, v in why.items()))


def write(name, rows):
    with open(HERE / name, "w", newline="") as f: w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def calls():
    with open(HERE / "calls.csv", newline="") as f: return list(csv.DictReader(f))


def heard():
    """The calls with a listener, as published in listeners.csv."""
    with open(HERE / "listeners.csv", newline="") as f: return {(r["deployment"], r["call"]) for r in csv.DictReader(f)}


def back(r): return float(r["last"]) - float(r["first"]) + WAIT + WINDOW      # the place without a call stands so many seconds earlier


# ---------------------------------------------------------------- the sound
def finder():
    for name, pin in FINDER.items(): assert hashlib.sha256((UP / name).read_bytes()).hexdigest() == pin, f"{name} is another version of the click finder than the one of this study"
    sys.path[:0] = [str(UP / "gulf-mended"), str(UP / "gulf-fast-start")]
    import mended, whale
    whale._energy = mended.right; return whale


def store(folder, r, part): return pathlib.Path(folder) / f"{r['deployment']}_{r['call']}.{dict(before='cut').get(part, part)}.npz"      # not .before, as it was when the sound still ran past the first click


def read(a):
    """Clicks of one stretch in seconds of the file; bytes read, -1 if the stretch is not whole. Before the call nothing from SEAM before its first click on is kept."""
    r, part, folder = a; name = store(folder, r, part)
    if name.exists(): return 0
    w = finder(); c0, c1 = float(r["first"]), float(r["last"]); got = [0]; get = w.fetch

    def fetch(n, x, y): got[0] += y - x; return get(n, x, y)
    w.fetch = fetch; x0, x1 = (c0 - WINDOW - back(r) - EDGE, c0) if part == "before" else (c0 - 4 * EDGE, c1 + WAIT + WINDOW + .05)      # 2 s: the noise level feels the start of a piece for 1.25 s
    try: x, t0 = w.sound(r["file"], int(r["bytes"]), x0, x1)
    finally: w.fetch = get
    if t0 > x0 + .01 or t0 + len(x) / w.FS < x1 - .05: return -1
    if part == "before": x = x[:int(np.ceil(c0 * w.FS)) - round(t0 * w.FS)]      # sound() reads a little further; its noise level must not know the call
    z = w.clicks(x); t = z["t"] + t0; k = t < c0 - SEAM if part == "before" else t >= c0 - SEAM; tmp = name.with_name(name.name + ".part.npz"); np.savez_compressed(tmp, t=t[k], s=z["s"][k], w=z["w"][k], got=got[0]); tmp.rename(name); return got[0]


def fetch(folder, part, jobs):
    from multiprocessing import Pool
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True); C = calls()
    if part == "after": H = heard(); C = [r for r in C if (r["deployment"], r["call"]) in H]
    with Pool(jobs) as pool: n = list(pool.imap_unordered(read, [(r, part, folder) for r in C]))
    print(f"{part}: {len(C)} calls, {sum(x < 0 for x in n)} stretches not whole, {sum(max(0, x) for x in n) / 1e9:.2f} GB read now, {sum(int(np.load(store(folder, r, part))['got']) for r in C if store(folder, r, part).exists()) / 1e9:.2f} GB in all")


def strike(t, marks):
    if not len(marks) or not len(t): return np.ones(len(t), bool)
    m = np.sort(marks); i = np.searchsorted(m, t); return np.minimum(np.abs(t - m[np.clip(i, 0, len(m) - 1)]), np.abs(t - m[np.clip(i - 1, 0, len(m) - 1)])) > OWN


# ---------------------------------------------------------------- rows of clicks
def engine():
    """The compiled parts: likeness of all pairs that can be a step, and the best chain of such pairs."""
    from numba import njit
    w = finder(); like = w.like

    @njit(cache=True)
    def pairs(t, s, W, P):
        I, J, C = [], [], []
        for i in range(len(t)):
            j = i + 1
            while j < len(t) and t[j] - t[i] <= REACH:
                if t[j] - t[i] >= LOW and abs(s[j] - s[i]) <= FAR: c, _ = like(W, P, i, j); I.append(i); J.append(j); C.append(c)
                j += 1
        return np.array(I, np.int64), np.array(J, np.int64), np.array(C, np.float64)

    @njit(cache=True)
    def chain(n, t, I, J, C, start, step):
        """Worth S, step H and forerunner B of the best chain that ends with each pair (in order of the later click) and each number of missed clicks. With start >= 0 a chain begins at that click, after a step of `step`."""
        m, K = len(I), SKIP + 1; S = np.full(K * m, -1e9); H = np.zeros(K * m); B = np.full(K * m, -1); by = [[0] for _ in range(n)]
        for x in by: x.pop()
        for q in range(m):
            i, j = I[q], J[q]; v = 10. * (C[q] - LIKE)
            for k in range(K):
                h = (t[j] - t[i]) / (k + 1)
                if not LOW <= h <= HIGH: continue
                b = 0. if start < 0 else -BEND * np.log(h / step) ** 2 if i == start else -1e9; a = -1
                for r in by[i]:
                    y = S[r] - BEND * np.log(h / H[r]) ** 2
                    if y > b: b = y; a = r
                if b < -1e8: continue
                z = K * q + k; S[z] = b + v - MISS * k; H[z] = h; B[z] = a; by[j].append(z)
        return S, H, B
    return w, pairs, chain


def walk(S, H, B, I, J, x):
    r, g = [int(J[x // (SKIP + 1)])], []
    while x >= 0: r.append(int(I[x // (SKIP + 1)])); g.append(float(H[x])); x = int(B[x])
    return np.array(r[::-1]), np.array(g[::-1])


def rows_of(E, t, s, W, c0, c1, mark=None):
    """The listeners when a call begins, found with the clicks before it only; and what is needed to follow them. mark: clicks of a planted whale."""
    w, pairs, chain = E; k = (t >= c0 - WINDOW) & (t <= c1 + WAIT + WINDOW); mark = np.zeros(k.sum()) if mark is None else mark[k]; t, s, W = t[k], s[k].astype(float), np.ascontiguousarray(W[k]).astype("f4"); rows = []
    if len(t) < 2: return rows, None
    I, J, C = pairs(t, s, W, w._pulses(W)); q = np.argsort(J, kind="stable"); I, J, C = I[q], J[q], C[q]; free, early = np.ones(len(t), bool), t < c0 - SEAM
    while True:
        q = free[I] & free[J] & early[J] if len(I) else np.zeros(0, bool)
        if not q.any(): break
        i, j, c = I[q], J[q], C[q]; S, H, B = chain(len(t), t, i, j, c, -1, 0.); x = int(np.argmax(S))
        if S[x] <= STOP: break
        r, g = walk(S, H, B, i, j, x); free[r] = False; h = np.log(g); rough = float(np.std(np.diff(h))) if len(h) > 1 else 9.
        if S[x] >= WORTH and len(g) >= LEAST and rough <= ROUGH and c0 - t[r[-1]] <= NEAR: rows.append(dict(r=r, step=float(g[-1]), worth=float(S[x]), steps=len(g), pace=float(np.median(h)), rough=rough, silent=float(c0 - t[r[-1]]), level=float(np.median(s[r])), planted=float(mark[r].mean()), t=t[r] - c0, s=s[r], w=W[r]))
    return rows, (t, I, J, C, free)


def follow(E, t, s, W, c0, c1, mark=None):
    """The listeners, and by how much the pace of each differs after the call."""
    rows, rest = rows_of(E, t, s, W, c0, c1, mark); chain = E[2]
    for o in rows:
        t, I, J, C, free = rest; last = int(o["r"][-1]); q = (free[I] | (I == last)) & free[J] & (I >= last); i, j, c = I[q], J[q], C[q]; o["later"], o["change"] = 0, np.nan
        if len(i):
            S, H, B = chain(len(t), t, i, j, c, last, o["step"]); x = int(np.argmax(S))
            if S[x] >= WORTH:
                r, g = walk(S, H, B, i, j, x); free[r] = False; a = t[r]; h = np.log(g)[(a[:-1] >= c1 + WAIT) & (a[1:] <= c1 + WAIT + WINDOW)]; o["later"] = len(h)
                if len(h) >= LEAST: o["change"] = float(np.median(h)) - o["pace"]
    return [{k: v for k, v in o.items() if k not in ("r", "t", "s", "w")} for o in rows]


def common(E, t, s, W, c0, c1):
    """A second way without rows: by how much must the times between alike clicks be stretched to fall on those of before?"""
    w, pairs, _ = E; x = np.arange(np.log(.3), np.log(2.7), .005); H = []
    for a, b in ((c0 - WINDOW, c0 - 1e-9), (c1 + WAIT, c1 + WAIT + WINDOW)):
        k = (t >= a) & (t <= b); u = t[k]
        if len(u) < 8: return np.nan
        V = W[k].astype("f4"); I, J, C = pairs(u, s[k].astype(float), V, w._pulses(V)); d = u[J] - u[I] if len(I) else np.zeros(0); q = (C >= .6) & (d <= 2.2)
        if q.sum() < 10: return np.nan
        h = np.histogram(np.log(d[q]), np.r_[x - .0025, x[-1] + .0025], weights=C[q] - .6)[0]; g = np.exp(-.5 * (np.arange(-20, 21) * .005 / .02) ** 2); h = np.convolve(h, g / g.sum(), "same"); H.append(h - np.convolve(h, np.ones(81) / 81, "same"))
    return .005 * (int(np.argmax([np.sum(H[0][60:-60] * H[1][60 + l:len(x) - 60 + l]) for l in range(-60, 61)])) - 60)


# ---------------------------------------------------------------- one call, or the place without one
ENGINE, KNOWN, WHALES = [None], [None], [None]


def begin(whales=None): ENGINE[0], KNOWN[0], WHALES[0] = engine(), known(), whales


def shake(rng, t, s, W, c1):
    """Every click moved by .1 s or so: no whale keeps a beat any more, and every row is a false one."""
    t = t + rng.normal(0, .1, len(t)); q = np.argsort(t, kind="stable"); return t[q], s[q], W[q], np.zeros(len(t))


def strange(rng, t, s, W, c1, n):
    """n calls of 5 to 8 clicks planted behind the place, each with the shape of a loud click from here."""
    L = np.flatnonzero(s >= 24); x, y, v = [t], [s], [W]
    for _ in range(n if len(L) else 0): m = rng.integers(5, 9); q = rng.choice(L); x.append(c1 + rng.uniform(.5, 15) + np.r_[0, np.cumsum(rng.uniform(.06, .3, m - 1))]); y.append(s[q] + rng.normal(0, 1.5, m)); v.append(np.repeat(W[q][None], m, 0))
    t, s, W = map(np.concatenate, (x, y, v)); q = np.argsort(t, kind="stable"); return t[q], s[q], W[q], np.zeros(len(t))


def whale(rng, t, s, W, c0, c1, encounter, factor):
    """A listener of another encounter planted here with its own clicks. After its last click it goes back over its steps, and forth again; behind the place every step is longer by factor."""
    D = [d for d in WHALES[0] if d[0] != encounter]; _, u, su, Wu = D[rng.integers(len(D))]; g = np.diff(u); i, way, at, x = len(u) - 1, -1, list(range(len(u))), [c0 + v for v in u]
    while x[-1] < c1 + WAIT + WINDOW + HIGH:
        if way < 0 and i == 0 or way > 0 and i == len(u) - 1: way = -way
        x.append(x[-1] + g[min(i, i + way)] * (factor if x[-1] > c1 else 1.)); i += way; at.append(i)
    x, su, Wu = np.array(x), su[at], Wu[at].astype(W.dtype); k = np.array([not np.any((np.abs(t - a) < OWN) & (s > b)) for a, b in zip(x, su)]); t, s, W, m = np.r_[t, x[k]], np.r_[s, su[k]], np.concatenate([W, Wu[k]]), np.r_[np.zeros(len(t)), np.ones(k.sum())]; q = np.argsort(t, kind="stable"); return t[q], s[q], W[q], m[q]


def clicks(folder, r, place):
    """Clicks around a call ('call'), around the place without one half a minute earlier ('none'), or around that with time running backwards ('turned'). Clicks of known calls are struck, and at the place also what lies where they
    would lie if they had come so much earlier. 'own': there only for this call and earlier ones, not for those that follow."""
    z = [np.load(store(folder, r, p)) for p in (("before", "after") if place == "call" and store(folder, r, "after").exists() else ("before",))]; t, s, W = (np.concatenate([x[k] for x in z]) for k in "tsw"); d = 0. if place == "call" else back(r); c0, c1 = float(r["first"]) - d, float(r["last"]) - d
    k = strike(t, np.concatenate([x - d for x in KNOWN[0][r["deployment"], r["call"].split("@")[0]].values() if place != "own" or x[0] <= float(r["first"]) + .001])); t, s, W = t[k], s[k], W[k]; return (-t[::-1], s[::-1], np.ascontiguousarray(W[::-1]), -c1 - WAIT, -c0 - WAIT) if place == "turned" else (t, s, W, c0, c1)


def faint(t, s, W, c1, less):
    """Every click behind the place is fainter by so many dB, and what falls below the limit of the click finder is struck."""
    s = np.where(t > c1, s - less, s); k = (t <= c1) | (s >= LIMIT); return t[k], s[k], W[k]


def amount(a):
    """ln of the number of clicks behind a call or place over that before it (one added to each), for every number of dB less."""
    folder, r, place = a; t, s, W, c0, c1 = clicks(folder, r, place); n = ((t >= c0 - WINDOW) & (t < c0 - SEAM)).sum(); q = (t >= c1 + WAIT) & (t <= c1 + WAIT + WINDOW); return [np.log((np.sum(q & (s - x >= LIMIT)) + 1) / (n + 1)) for x in LESS]


def one(a):
    """a: folder, call, place, number for the lot, and what is planted: '' or 'shake', 'strange' and how many, 'whale' and by what its steps grow; or 'faint' (or 'fade', without the second way of common()) and by how many dB."""
    folder, r, place, number, what, much = a; t, s, W, c0, c1 = clicks(folder, r, place); rng = np.random.default_rng([SEED, number]); m = None
    if what == "shake": t, s, W, m = shake(rng, t, s, W, c1)
    if what == "strange": t, s, W, m = strange(rng, t, s, W, c1, much)
    if what in ("faint", "fade"): t, s, W = faint(t, s, W, c1, much)
    if what == "whale": t, s, W, m = whale(rng, t, s, W, c0, c1, r["encounter"], much)
    return follow(ENGINE[0], t, s, W, c0, c1, m), np.nan if what in ("shake", "whale", "fade") else common(ENGINE[0], t, s, W, c0, c1)


def every(folder, C, place, what="", much=0, first=0, whales=None, jobs=8):
    from multiprocessing import Pool
    with Pool(jobs, begin, (whales,)) as pool: return pool.map(one, [(folder, r, place, first + i, what, much) for i, r in enumerate(C)], chunksize=4)


def donor(a):
    """The even listeners of a call, with their clicks, to be planted elsewhere."""
    folder, r = a; t, s, W, c0, c1 = clicks(folder, r, "call"); k = t < c0 - SEAM; o = []
    for x in rows_of(ENGINE[0], t[k], s[k], W[k], c0, c1)[0]:
        if x["steps"] >= 14 and x["rough"] <= .06: o.append((r["encounter"], x["t"], x["s"], x["w"]))
    return o


# ---------------------------------------------------------------- the count
def mean(rows):
    """Mean change over the listeners of a call. A change beyond CUT counts as CUT. Those lost are left out."""
    v = np.array([float(o["change"]) for o in rows if o["change"] not in ("", None)]); v = v[np.isfinite(v)]; return float(np.clip(v, -CUT, CUT).mean()) if len(v) else np.nan


def wide(rows, most=WIDE):
    """The same with the cut of T-3198: changes beyond WIDE are left out, smaller ones count in full. Or with another cut."""
    v = np.array([float(o["change"]) for o in rows if o["change"] not in ("", None)]); v = v[np.abs(v) <= most]; return float(v.mean()) if len(v) else np.nan


def stays(keys):
    """Encounters less than STAY hours apart at one recorder get one number."""
    from datetime import datetime, timedelta
    T = sorted((k[1], datetime.strptime(k[2].split("@")[0], "%Y%m%d_%H%M%S") + timedelta(seconds=float(k[2].split("@")[1])), i) for i, k in enumerate(keys)); o, n = np.zeros(len(keys), int), 0
    for x, y in zip([None, *T], T): n += x is None or x[0] != y[0] or y[1] - x[1] >= timedelta(hours=STAY); o[y[2]] = n
    return o


def lot(x, seed, draws=LOTS):
    """Chance of a sum as high as seen if every encounter's part keeps or changes its sign by lot."""
    rng = np.random.default_rng([SEED, seed]); n = 0
    for _ in range(draws // 10_000): n += int((rng.choice([-1., 1.], (10_000, len(x))) @ x >= x.sum() - 1e-12).sum())
    return (n + 1) / (draws + 1)


def parts(v, e, U): return np.array([v[(e == u) & np.isfinite(v)].sum() for u in U]), np.array([((e == u) & np.isfinite(v)).sum() for u in U])


def answer(a, b, e, draws=LOTS, lots=10_000):
    """a: change at the calls, b: at the places without one, e: encounter of each. Means, 95% limits (encounters drawn with replacement) and chances of a, of b and of a less b. Without a single number: no mean, and chance 1."""
    U = np.unique(e); (A, n), (B, m) = parts(a, e, U), parts(b, e, U); q = np.random.default_rng([SEED, 9]).integers(0, len(U), (lots, len(U))); o = {}
    N, M = n.sum() or np.nan, m.sum() or np.nan
    with np.errstate(all="ignore"): p, r = A[q].sum(1) / n[q].sum(1), B[q].sum(1) / m[q].sum(1)
    for name, x, D in (("a", A / N, p), ("b", B / M, r), ("a-b", A / N - B / M, p - r)): seen = x.sum(); o[name] = (seen, *np.nanpercentile(D, [2.5, 97.5]), lot(x[x != 0], 1 + len(o), draws)) if np.isfinite(seen) else (np.nan, np.nan, np.nan, 1.)
    return o


def word(o):
    """The word of plan.md. It needs all three tests, and a chance counts only where there is a number."""
    ok = lambda k, most: bool(np.isfinite(o[k][0])) and o[k][3] <= most
    if not np.isfinite(o["a"][0]): return "nothing can be said: no listener was followed"
    if ok("a", FIRST) and ok("a-b", SECOND) and ok("a-c", SECOND): return "slower after a call, and more than before it"
    if ok("a", FIRST): return "slower after a call, but not shown to be more than before it"
    return "no slowing shown"


def states(folder, C):
    """At every place without a call, with all clicks behind it 0, .5, 1 ... 12 dB fainter: the change, and the ln of rule 8a. And whether a listener was there before it. Worked out once and kept in FOLDER."""
    from multiprocessing import Pool
    name = pathlib.Path(folder) / "states.npz"
    if not name.exists():
        with Pool(8, begin) as pool: M = np.array(pool.map(amount, [(folder, r, "none") for r in C], chunksize=4)).T
        X = [every(folder, C, "none", "fade", float(less)) for less in LESS]; np.savez(name, V=[[mean(x[0]) for x in Y] for Y in X], M=M, there=[bool(x[0]) for x in X[0]])
    z = np.load(name); return z["V"], z["M"], z["there"]


def made_up(rng, V, M, e, here, lost, gain, fade=0, draws=10_000, lots=1000):
    """One made-up count with all tests of rule 9. Its places are drawn from the real ones, each with its change and its number of clicks for every number of dB less. A call gets gain, less half of the change at the place before it, plus .87 of
    another draw; and its number of clicks in the same way, as if all clicks behind the calls were LESS[fade] fainter. How many clicks are then struck at the places is found by rule 8a, as in the count."""
    base = np.nanmean(V[0]); w = V[0][np.isfinite(V[0])] - base; q, z = rng.integers(0, V.shape[1], (2, len(e))); b = V[0][q] - base; a = np.where(here & (rng.random(len(e)) >= lost), gain - .5 * np.nan_to_num(b) + .75 ** .5 * rng.choice(w, len(e)), np.nan)
    m = M[0] - M[0].mean(); n = (M[fade].mean() - .5 * m[q] + .75 ** .5 * m[z])[here].mean(); N = M[:, q][:, here].mean(1); i = int(np.argmin(np.abs(N - n))) if n < N[0] else 0
    o = answer(a, b, e, draws, lots); o["a-c"] = answer(a, V[i][q] - base, e, draws, 10)["a-b"]; return o, i


STUDY, STUDIES = [None], 4000


def prepare(a): STUDY[0] = a


def study(a): seed, lost, gain, fade, lots = a; V, M, e, here = STUDY[0]; return made_up(np.random.default_rng(seed), V, M, e, here, lost, gain, fade, lots=lots)


def studies(world, seed, lost, gain, fade=0, lots=1000):
    """4,000 made-up counts, each with a seed of its own."""
    from multiprocessing import Pool
    with Pool(8, prepare, (world,)) as pool: return pool.map(study, [([SEED, *seed, k], lost, gain, fade, lots) for k in range(STUDIES)], chunksize=50)


def pct(x): return f"{100 * (np.exp(x) - 1):+.1f}%"


def tell(name, a, b, e, fewer=None):
    o = answer(a, b, e); print(f"\n{name}"); f = lambda k: f"{pct(o[k][0])} ({pct(o[k][1])} to {pct(o[k][2])}), chance {o[k][3]:.4f}"
    for k, v, what in (("a", a, "after the calls"), ("b", b, "at the same places half a minute earlier")): g = np.isfinite(v); print(f"  {what}: {f(k)}; {g.sum()} calls in {len(set(e[g]))} encounters, spread {v[g].std(ddof=1):.3f}")
    print(f"  the first less the second: {f('a-b')}")
    if fewer is not None: q = answer(a, fewer, e); o["c"], o["a-c"] = q["b"], q["a-b"]; g = np.isfinite(fewer); print(f"  there with as many clicks missing as after the calls: {f('c')}; {g.sum()} calls in {len(set(e[g]))} encounters\n  the first less this: {f('a-c')}")
    return o


def hear(a):
    """The listeners of a call from the sound before it alone."""
    folder, r = a; t, s, W, c0, c1 = clicks(folder, r, "call"); k = t < c0 - SEAM; return [{k: v for k, v in o.items() if k not in ("r", "t", "s", "w")} for o in rows_of(ENGINE[0], t[k], s[k], W[k], c0, c1)[0]]


def listeners(folder):
    from multiprocessing import Pool
    C = calls(); X = every(folder, C, "none")
    with Pool(8, begin) as pool: Y = pool.map(hear, [(folder, r) for r in C], chunksize=4)
    write("listeners.csv", [dict(encounter=r["encounter"], deployment=r["deployment"], call=r["call"], listener=i, steps=o["steps"], pace_s=f"{np.exp(o['pace']):.4f}", rough=f"{o['rough']:.3f}", silent_s=f"{o['silent']:.3f}", worth=f"{o['worth']:.2f}", level_db=f"{o['level']:.1f}") for r, y in zip(C, Y) for i, o in enumerate(y)]); k = [r for r, y in zip(C, Y) if y]
    print(f"{sum(map(len, Y))} listeners at {len(k)} of {len(C)} calls, {len({r['encounter'] for r in k})} encounters; at the same places half a minute earlier {sum(len(x[0]) for x in X)} at {sum(bool(x[0]) for x in X)}")


def rehearse(folder):
    from multiprocessing import Pool
    C = calls(); e = np.array([int(r["encounter"]) for r in C]); get = lambda X: (np.array([mean(x[0]) for x in X]), np.array([x[1] for x in X])); seen = lambda X: sum(np.isfinite(o["change"]) for x in X for o in x[0]); show = lambda v: f"{pct(np.nanmean(v))} +- {100 * np.nanstd(v, ddof=1) / np.isfinite(v).sum() ** .5:.1f}, {np.isfinite(v).sum()} calls"
    print("The count at the places without a call, 15 s against 15 s. A mean of nought is right for both lines.")
    for name, place in (("as it was", "none"), ("time turned round", "turned"), ("as it was, but calls that follow leave no mark there", "own")):
        X = every(folder, C, place); v, u = get(X); L = [o for x in X for o in x[0]]; print(f"  {name}: {show(v)}, spread {np.nanstd(v, ddof=1):.3f}; of {len(L)} listeners lost {np.mean([not np.isfinite(o['change']) for o in L]):.0%}, beyond the cut {np.mean([abs(o['change']) > CUT for o in L]):.0%} | without rows: {show(u)}", flush=True)
        if place == "none": v0, u0, n0, lost = v, u, seen(X), np.mean([not np.isfinite(mean(x[0])) for x in X if x[0]])
    false = np.mean([seen(every(folder, C, "none", "shake", first=1000 * k)) for k in range(3)]) / n0; print(f"Every click moved by .1 s at random, so that nobody keeps a beat: {false:.0%} as many listeners are followed. So many may be false.", flush=True)
    for n in (1, 3, 6):
        D = [get(every(folder, C, "none", "strange", n, 1000 * k)) for k in range(6)]; D = 100 * np.array([(np.nanmean(v) - np.nanmean(v0), np.nanmean(u) - np.nanmean(u0)) for v, u in D]); m, s = D.mean(0), D.std(0, ddof=1) / 6 ** .5; print(f"{n} strange call{'s' * (n > 1)} planted behind, 6 lots: the mean moves by {m[0]:+.2f} +- {s[0]:.2f} | without rows {m[1]:+.1f} +- {s[1]:.1f}", flush=True)
    with Pool(8, begin) as pool: D = [d for x in pool.map(donor, [(folder, r) for r in C], chunksize=4) for d in x]
    P, gain = {}, {}
    for x in (0, *SIZES): P[x] = np.array([[next((o["change"] for o in y[0] if o["planted"] >= .5), np.inf) for y in every(folder, C, "none", "whale", 1 + x / 100, 1000 * k, D)] for k in range(2)]).ravel()
    print(f"A whale planted at the {len(C)} places, twice, one of {len(D)} real rows of other encounters: found {np.isfinite(P[0]).mean() + np.isnan(P[0]).mean():.0%}, followed {np.isfinite(P[0]).mean():.0%}")
    for x in P: k = np.isfinite(P[0]) & np.isfinite(P[x]); d = np.clip(P[x][k], -CUT, CUT) - (np.clip(P[0][k], -CUT, CUT) if x else 0); gain[x] = d.mean() * (1 - false) if x else 0.; print(f"  {f'slower by {x}% behind the place' if x else 'going on evenly'}: reads {100 * d.mean():+.2f} +- {100 * d.std(ddof=1) / len(d) ** .5:.2f}" + (f", and {100 * gain[x]:+.2f} in the count, if {false:.0%} of the rows are false" if x else ""), flush=True)
    assert all(abs(READS[x] - gain[x]) < .001 for x in OUT), f"READS at the head of the program is not what the count reads: {gain}"
    H = heard(); n = np.array([(r["deployment"], r["call"]) in H for r in C]); V, M, there = states(folder, C)
    print(f"Made-up studies, {STUDIES:,} each: the {n.sum()} calls with a listener, {lost:.0%} of them without a change as here; changes drawn from the places without a call, that of a call and that of the place before it linked by -.5 as neighbours are; all three tests, the clicks struck as rule 8a says")
    for x in (0, *SIZES):
        T, low, struck = defaultdict(int), defaultdict(int), 0
        for q, i in studies((V, M, e, n), (7, int(10 * x)), lost, gain[x]):
            T[word(q)] += 1; struck += i > 0
            for y in OUT: low[y] += q["a"][2] < READS[y]
        print(f"  {f'{x}% slower' if x else 'no effect'}: " + ", ".join(f"\"{k}\" {100 * v / STUDIES:.1f}%" for k, v in sorted(T.items())) + "; ruled out: " + ", ".join(f"{y}% in {100 * low[y] / STUDIES:.0f}%" for y in OUT) + f"; clicks struck at the places in {100 * struck / STUDIES:.0f}%", flush=True)


def score(folder):
    C = calls(); H = heard(); assert all(store(folder, r, "after").exists() for r in C if (r["deployment"], r["call"]) in H), "the sound after the calls is not there"
    from multiprocessing import Pool
    Q = [r for r in C if (r["deployment"], r["call"]) in H]; X = every(folder, C, "none"); Y = every(folder, Q, "call"); o = []
    with Pool(8, begin) as pool: N = {p: np.array(pool.map(amount, [(folder, r, p) for r in Q], chunksize=4)).mean(0) for p in ("call", "none")}
    less = float(LESS[np.argmin(np.abs(N["none"] - N["call"][0]))]) if N["call"][0] < N["none"][0] else 0.; Z = every(folder, C, "none", "faint", less) if less else X; X2 = every(folder, C, "own"); Z2 = every(folder, C, "own", "faint", less) if less else X2
    write("clicks.csv", [dict(db_less=f"{x:g}", after_the_calls=f"{N['call'][0]:.4f}" if not i else "", without_a_call=f"{N['none'][i]:.4f}", taken="yes" if x == less else "") for i, x in enumerate(LESS)])
    with open(HERE / "listeners.csv", newline="") as f: said = [(r["call"], r["steps"], r["pace_s"]) for r in csv.DictReader(f)]
    assert said == [(r["call"], str(l["steps"]), f"{np.exp(l['pace']):.4f}") for r, y in zip(Q, Y) for l in y[0]], "not the listeners that were published"
    Y = iter(Y)
    for r, x, z, x2, z2 in zip(C, X, Z, X2, Z2):
        y = next(Y) if (r["deployment"], r["call"]) in H else ([], np.nan)
        for place, (L, u) in (("call", y), ("none", x), ("fewer", z), ("own", x2), ("own fewer", z2)):
            for i, l in enumerate(L or [None]): o.append(dict(encounter=r["encounter"], deployment=r["deployment"], call=r["call"], kind=r["kind"], place=place, listener="" if l is None else i, steps="" if l is None else l["steps"], later="" if l is None else l["later"], pace_s="" if l is None else f"{np.exp(l['pace']):.4f}", change="" if l is None or not np.isfinite(l["change"]) else f"{l['change']:.5f}", level_db="" if l is None else f"{l['level']:.1f}", without_rows="" if i or not np.isfinite(u) else f"{u:.3f}"))
    write("rows.csv", o); again()


def again():
    with open(HERE / "rows.csv", newline="") as f: R = list(csv.DictReader(f))
    keys = list(dict.fromkeys((int(r["encounter"]), r["deployment"], r["call"], r["kind"]) for r in R)); e = np.array([k[0] for k in keys]); G = defaultdict(list)
    for r in R: G[(int(r["encounter"]), r["deployment"], r["call"], r["kind"]), r["place"]].append(r)
    get = lambda place, f: np.array([f(G[k, place]) for k in keys]); single = lambda q: float(q[0]["without_rows"]) if q and q[0]["without_rows"] else np.nan; a, b = get("call", mean), get("none", mean); o = tell("THE COUNT: change of the click pace of the listeners, + is slower", a, b, e, get("fewer", mean)); print(f"\nIN WORDS: {word(o)}.")
    for x in OUT: print(f"  A slowing by {x}%, which this count reads as {pct(READS[x])}, is " + ("ruled out" if o["a"][2] < READS[x] else "not ruled out") + " here.")
    with open(HERE / "clicks.csv", newline="") as f: N = list(csv.DictReader(f)); x = next(r for r in N if r["taken"]); print(f"  Clicks from 1 to 16 s behind over those in the 15 s before, mean ln: {float(N[0]['after_the_calls']):+.3f} at the calls, {float(N[0]['without_a_call']):+.3f} half a minute earlier" + (f", and {float(x['without_a_call']):+.3f} there with all clicks behind {x['db_less']} dB fainter." if x["db_less"] != "0" else ". So no clicks are missing, and nothing is struck."))
    print("\nWITHOUT A VOTE"); L = [r for r in R if r["listener"] != ""]
    for place in ("call", "none"): q = [r for r in L if r["place"] == place]; print(f"  listeners {'at the calls' if place == 'call' else 'half a minute earlier'}: {len(q)}, lost {np.mean([r['change'] == '' for r in q]):.0%}, beyond the cut {np.mean([r['change'] != '' and abs(float(r['change'])) > CUT for r in q]):.1%}: slower {np.mean([r['change'] != '' and float(r['change']) > CUT for r in q]):.1%}, faster {np.mean([r['change'] != '' and float(r['change']) < -CUT for r in q]):.1%}")
    low = lambda r: float(r["level_db"]) < LOUD; lost = lambda q: f"{np.mean([r['change'] == '' for r in q]):.0%} of {len(q)}"
    for place in ("call", "none"): q = [r for r in L if r["place"] == place]; print(f"  lost {'after the calls' if place == 'call' else 'half a minute earlier'}: {lost([r for r in q if low(r)])} listeners below {LOUD:g} dB, {lost([r for r in q if not low(r)])} louder ones")
    tell("without rows: common stretch of the times between alike clicks", get("call", single), get("none", single), e); fast = np.array([k[3] == "fast" for k in keys])
    for name, k in (("calls with fast clicks", fast), ("slower calls", ~fast)): tell(name, np.where(k, a, np.nan), np.where(k, b, np.nan), e)
    s = {u: np.nansum(np.where(e == u, a, 0)) for u in set(e)}; big = max(s, key=lambda u: abs(s[u])); tell(f"without encounter {big}, the one with the largest sum", np.where(e == big, np.nan, a), np.where(e == big, np.nan, b), e)
    own = {(r["deployment"], r["call"]) for r in table("gulf-mended/after-a-call/listeners.csv") if r["what"] == "bout" and r["own_ms"]}; k = np.array([x[1:3] in own for x in keys]); tell(f"without the {k.sum()} calls at which T-2886 follows an echo line that is the caller's own", np.where(k, np.nan, a), np.where(k, np.nan, b), e)
    tell(f"encounters less than {STAY} h apart at one recorder taken as one", a, b, stays(keys)); tell(f"with the cut of T-3198: changes beyond +-{WIDE} left out, smaller ones in full", get("call", wide), get("none", wide), e)
    tell("only changes within the cut, so without most rows that pass to another whale", get("call", lambda q: wide(q, CUT)), get("none", lambda q: wide(q, CUT)), e)
    tell("calls that follow leave no mark at the places without a call", a, get("own", mean), e, get("own fewer", mean))
    loud = lambda q: mean([r for r in q if r["listener"] != "" and not low(r)]); tell(f"listeners of {LOUD:g} dB or more only", get("call", loud), get("none", loud), e)
    eye = {r["call"] for name in ("after-a-call/looks.csv", "gulf-mended/gulf-fast-start/looks.csv", "gulf-mended/gulf-fast-start/whole-looks.csv") for r in table(name) if r["eye"] == "call"}; k = np.array([x[2] in eye for x in keys]); tell(f"only the {k.sum()} calls that somebody has looked at and kept", np.where(k, a, np.nan), np.where(k, b, np.nan), e)


if __name__ == "__main__":
    A = sys.argv[1:]
    if not A or A[0] in ("-h", "--help"): raise SystemExit(__doc__)
    if A[0] == "choose": choose()
    elif A[0] == "again": again()
    elif len(A) < 2: raise SystemExit(__doc__)
    elif A[0] in ("before", "after"): fetch(A[1], A[0], int(A[2]) if len(A) > 2 else 4)
    elif A[0] in ("listeners", "rehearse", "score"): globals()[A[0]](A[1])
    else: raise SystemExit(__doc__)
