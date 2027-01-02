#!/usr/bin/env python3
"""Do we find the next row of the same voice as well after a slow end as after an end at full pace? We lay rows with a known answer into the real sound.

    python3 laid.py LIST.csv KEEP_PRACTICE DONORS.pkl FIRST LAST PROCESSES > LAID.csv
    python3 laid.py LAID.csv PAIRS.csv                               sums it up, with the marks of PAIRS.csv (near.py)

LIST: stretches whose sound is used. KEEP_PRACTICE: what hear.py keeps of the practice stretches, for the times of the clicks. DONORS.pkl: made by ../own-clicks/donors.py.
Two times out of three a second row of the same voice begins .6 to 10 s after the end of the first, one time out of three the first stays alone. Both rows get the clicks of one practice call of that sea,
one place (the same echoes off the ground and the surface) and nearly the same loudness, 22 to 34 dB over the noise. The first has the times of a practice row with a slow end or with an end at full pace, in turn."""
import collections, csv, glob, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
import near as N
if __name__ in ("__main__", "__mp_main__") and len(sys.argv) > 3:   # the sums alone need no sound
    sys.path[:0] = [str(HERE.parent / "own-clicks")]
    import listen
    sys.path.append(str(HERE)); import hear

COLUMNS = "number sea kind second_laid lag level clicks first clear second after".split()


def place(g): return dict(d1=g.uniform(.0025, .013), a1=-g.uniform(8, 18), d2=g.uniform(.03, .45), a2=-g.uniform(3, 16))


def lay(x, w, g, clicks, T, top, p):
    """adds clicks at the times T (s from the start of x), `top` dB over the noise, with the echoes of place p: the way of made_up.py in T-3250"""
    y = listen.flat(x, w); noise = np.median(np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745) ** 2; n = len(T); L = top + np.convolve(g.normal(0, .8, n + 2), np.ones(3) / 3, "valid"); last, more = [c for z, c in clicks if z], [c for z, c in clicks if not z]; m = len(more) - 1; tail = int(.03 * w.FS); r = np.hanning(120)
    for i, t in enumerate(T):
        c = (last[i - n + 2] if i >= n - 2 else more[abs((n - 3 - i) % (2 * m) - m)]).copy(); c[:60] *= r[:60]; c[-60:] *= r[60:]; e = listen.flat(np.r_[np.zeros(1200, "f4"), c, np.zeros(400, "f4")], w) ** 2; c = c * 10 ** ((L[i] - 10 * np.log10(np.convolve(e, np.ones(10) / 10, "same").max() / noise)) / 20); j = int(t * w.FS) - int(.001 * w.FS); x[j:j + len(c)] += c
        q = j + int(p["d1"] * w.FS); x[q:q + len(c)] += c * 10 ** (p["a1"] / 20); h = g.normal(size=tail) * np.exp(-np.arange(tail) / (.0047 * w.FS)); h /= np.sqrt((h ** 2).sum()); v = np.convolve(c, h)[:len(c) + tail]; q = j + int(p["d2"] * w.FS); x[q:q + len(v)] += v * 10 ** (p["a2"] / 20)
    return x


def start(table, keep, donors):
    global PLACES, DONORS, ROWS
    PLACES = list(csv.DictReader(open(table))); DONORS = pickle.load(open(donors, "rb")); ROWS = collections.defaultdict(list)
    for f in sorted(glob.glob(keep + "/*.pkl")):
        for r in N.usable(pickle.load(open(f, "rb"))["rows"]):
            if r["opens"] and len(r["t"]) >= 9 and r["level"] >= N.LOUD and r["goes_on"] < 3 and r["t"][-1] - r["t"][0] < 12 and N.kind(r) in ("slow", "pace"): ROWS[N.kind(r)].append(np.diff(r["t"]))


def one(n):
    g = np.random.default_rng([20261230, n]); q = PLACES[g.integers(len(PLACES))]; d, gulf = q["deployment"], q["deployment"][:3] == "dep"; w = listen.sea(d); k = ("slow", "pace")[n % 2]; two = n % 3 > 0; A = ROWS[k][g.integers(len(ROWS[k]))]; both = ROWS[("slow", "pace")[g.integers(2)]]; B = both[g.integers(len(both))]; lag = float(g.uniform(N.REST, N.NEAR))
    a = 4 + np.r_[0, np.cumsum(A)]; b = a[-1] + lag + np.r_[0, np.cumsum(B)]; long = a[-1] + N.NEAR + 14; u = 240. * int(q["stretch"]) + g.uniform(2, max(3, 238 - long)); err = ""
    for tries in range(5):
        try: name, size = listen.files(d)[q["file"]]; x, t0 = w.sound(name, size, u, min(w.length(name), u + long)); break
        except Exception as e: err = repr(e)[:150]; time.sleep(1 + 2 * tries)
    else: return dict(number=n, error=err)
    x = np.array(x[int((u - t0) * w.FS):][:int(long * w.FS)], "f4")
    if len(x) < (long - 1) * w.FS or not np.abs(x).max(): return dict(number=n, error="no sound")
    like = [c for c in DONORS if (c["deployment"][:3] == "dep") == gulf]; clicks = like[g.integers(len(like))]["clicks"]; p, top = place(g), float(g.uniform(22, 34)); x = lay(x, w, g, clicks, a, top, p)
    if two: x = lay(x, w, g, clicks, b, top + float(g.normal(0, 2)), p)
    R = N.usable(hear.rows(x, 0., w, 0., long)); hits = lambda T, r: sum(np.abs(T - s).min() < .0015 for s in r["t"]); best = lambda T: max(((hits(T, r), i) for i, r in enumerate(R)), default=(0, -1)); m, i = best(a)
    o = dict(number=n, sea="gulf" if gulf else "pacific", kind=k, second_laid=int(two), lag=f"{lag:.2f}" if two else "", level=f"{top:.1f}", clicks=len(a), first=0)
    if i < 0 or m < max(5, .5 * len(R[i]["t"])) or not R[i]["opens"] or len(R[i]["t"]) < 9 or R[i]["level"] < N.LOUD or N.kind(R[i]) != k or R[i]["goes_on"] >= 3: return o
    F = R[i]; e = F["t"][-1]
    if any(abs(r["t"][0] - e) < N.REST for r in R if r is not F): return o
    o.update(first=1, clear=f"{F['clear']:.3f}", after=";".join(f"{r['t'][0] - e:.2f}:{N.V.alike(F['v'], r['v']):.3f}:{r['clear']:.3f}" for r in R if r is not F and N.REST <= r["t"][0] - e <= N.NEAR))
    if two: m, j = best(b); o["second"] = int(j >= 0 and j != i and m >= max(5, .5 * len(R[j]["t"])) and abs(R[j]["t"][0] - b[0]) < .15)
    return o


def main(table, keep, donors, first, last, procs):
    [listen.files(d) for d in sorted({r["deployment"] for r in csv.DictReader(open(table))})]; w = csv.DictWriter(sys.stdout, COLUMNS, lineterminator="\n"); w.writeheader(); bad = 0
    with Pool(int(procs), initializer=start, initargs=(table, keep, donors)) as p:
        for o in p.imap(one, range(int(first), int(last))):
            if "error" in o: bad += 1; print("no sound", o, file=sys.stderr); continue
            w.writerow(o); sys.stdout.flush()
    print(bad, "without sound", file=sys.stderr)


def tell(path, pairs, only=None):
    """prints check 3 and says if it holds"""
    import score as S
    R = list(csv.DictReader(open(path))); rng = np.random.default_rng(1); f = lambda v: f"{sum(v)} of {len(v)}, {100 * np.mean(v):.0f}%" if len(v) else "none"; good = True
    for sea in [only] if only else sorted({r["sea"] for r in R}):
        low = S.marks(pairs, sea)["minutes"][0]; Q = [dict(r, clear=float(r["clear"] or 0), after=np.array([[float(x) for x in q.split(":")] for q in r["after"].split(";") if q]).reshape(-1, 3)) for r in R if r["sea"] == sea]; h = [r for r in Q if r["first"] == "1"]; G = {}
        if not h: print("  check 3: nothing was laid here: FAILS"); good = False; continue
        per = lambda q: q[:, 0].sum() / q[:, 1].sum()
        for k, name in (("slow", "slow end"), ("pace", "end at full pace")):
            for two in "10": G[k, two] = np.array([(S.own(r, "after", low), np.sqrt(r["clear"])) for r in h if r["kind"] == k and r["second_laid"] == two])
            print(f"    laid with {name}: read so, and the end is sure: {f([r['first'] == '1' for r in Q if r['kind'] == k])} | second row found: {f([r['second'] == '1' for r in h if r['kind'] == k and r['second_laid'] == '1'])} | own rows with a second row {per(G[k, '1']):.3f}, alone {per(G[k, '0']):.3f}")
        draw = lambda q: q[rng.integers(0, len(q), len(q))]; x = lambda d: per(d["slow", "1"]) / per(d["pace", "1"]); B = [x({k: draw(v) for k, v in G.items()}) for _ in range(4000)]; alone = [abs(per(G[k, "0"])) / per(G[k, "1"]) for k in ("slow", "pace")]; ok = .8 <= x(G) <= 1.25 and max(alone) <= .15; good &= ok
        print(f"  check 3: after a slow end we find {x(G):.2f} times ({np.percentile(B, 2.5):.2f} to {np.percentile(B, 97.5):.2f}) as much of the second row as after an end at full pace (.8 to 1.25 asked for), and where there is none we find {100 * max(alone):.0f}% of it (15 at most): {'holds' if ok else 'FAILS'}")
    return good


if __name__ == "__main__": main(*sys.argv[1:7]) if len(sys.argv) > 3 else tell(*sys.argv[1:3])
