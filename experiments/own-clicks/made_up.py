#!/usr/bin/env python3
"""Made-up calls with a known end, laid into the real sound of the test recorders beside real calls, and read again. How often does a reader misread the end?

    python3 made_up.py read SEA LIST.csv S01.csv KEEP FIRST LAST PROCESSES OUT.csv
    python3 made_up.py OUT.csv [...]

SEA: gulf or pacific. LIST: stretches with the times at which calls are known to begin in them (last column). S01.csv: sperm-whale-dialogues.csv, for the times of the clicks.
KEEP: holds donors.pkl of donors.py. FIRST LAST: numbers of the made-up calls; each comes in three versions, "as", "lot" and "on".

Each call: 14 s of real sound around a known call drawn by lot. The made-up call begins within 1.5 s before or after it, so there are as many whales around as there are around real calls.
The times of the clicks are those of a call off Dominica that passes the opening of W01 ("as"), or the same with the gaps after click nine in an order drawn by lot ("lot"), so that the first
wide gap foretells nothing, or those of a call with a forecast that does not end but goes on for 3 to 8 clicks ("on"), each gap .8 to 1.6 times the first wide one. The clicks are those of one practice call from the same sea in their order, so that its last two are the last two here; a longer call goes back and forth over the others. Loudness 24 to 38 dB over the noise, changing by .8 dB from click to click; the
first four and last six clicks are fainter or louder as those of a loud practice call drawn by lot (contours.csv). With every click goes a copy off the ground (2.5 to 13 ms later, 8 to 18 dB
fainter) and an echo off the surface (30 to 450 ms later, 3 to 16 dB fainter, drawn out over some ms). The truth is what W01 says about the clicks that are arrivals at all.
"""
import collections, csv, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path[1:1] = [str(HERE.parent)]
import listen, words as W

PIECE, SAME, LOUD = 14., .0015, 22.               # s; s: two times are the same click; dB: as in count.py
WAYS = "place", "voice", "second", "copies_out", "as_heard"
ORDERS = "as", "lot", "on"
COLUMNS = ("sea number order host at donor clicks loud first_db last_db audible truth truth_of_all found level".split()
           + [w + x for w in WAYS[:3] for x in ("", "_as_read", "_missed", "_strange", "_end")] + list(WAYS[3:]) + "same_end gaps_true_ms gaps_ms second_gaps_ms".split())


def times(source):
    """gaps in s of the Dominica calls that pass the opening of W01, as closing.py takes them"""
    import closing
    return [g for _, g, _ in closing.calls("dominica", pathlib.Path(source))]


def contours():
    R = list(csv.DictReader(open(HERE / "contours.csv")))
    return {s: np.array([[float(x) for x in list(r.values())[3:]] for r in R if r["sea"] == s]) for s in ("gulf", "pacific")}


def lay(x, w, g, clicks, gaps, contour):
    """lays a call into the raw sound x: sound, times, loudness"""
    T = 3. + g.uniform(0, 1) + np.r_[0, np.cumsum(gaps)]; n = len(T); top = g.uniform(24, 38)
    L = top + np.convolve(g.normal(0, .8, n + 2), np.ones(3) / 3, "valid"); L[:4] += contour[:4]; L[-6:] += contour[4:]
    y = listen.flat(x, w); noise = np.median(np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745) ** 2
    last, clicks = [c for z, c in clicks if z], [c for z, c in clicks if not z]; m = len(clicks) - 1; D1 = g.uniform(.0025, .013); a1 = -g.uniform(8, 18); D2 = g.uniform(.03, .45); a2 = -g.uniform(3, 16); slope = g.normal(0, .3e-3); tail = int(.03 * w.FS); r = np.hanning(120)
    for i, t in enumerate(T):
        c = (last[i - n + 2] if i >= n - 2 else clicks[abs((n - 3 - i) % (2 * m) - m)]).copy(); c[:60] *= r[:60]; c[-60:] *= r[60:]; e = listen.flat(np.r_[np.zeros(1200, "f4"), c, np.zeros(400, "f4")], w) ** 2
        c = c * 10 ** ((L[i] - 10 * np.log10(np.convolve(e, np.ones(10) / 10, "same").max() / noise)) / 20); j = int(t * w.FS) - int(.001 * w.FS); x[j:j + len(c)] += c
        q = j + int(D1 * w.FS); x[q:q + len(c)] += c * 10 ** (a1 / 20)
        h = g.normal(size=tail) * np.exp(-np.arange(tail) / (.0047 * w.FS)); h /= np.sqrt((h ** 2).sum()); v = np.convolve(c, h)[:len(c) + tail]
        q = j + int((D2 + slope * (t - T[0])) * w.FS); x[q:q + len(v)] += v * 10 ** (a2 / 20)
    return x, T, L, dict(loud=round(float(top), 1), first_db=round(float(L[0] - top), 1), last_db=round(float(L[-1] - top), 1))


def make(sea, number, order):
    """the sound with the call in it, times and loudness of the clicks, notes; or the reason why there is none"""
    g = np.random.default_rng([{"gulf": 1, "pacific": 2}[sea], number]); d, stem, at = HOSTS[g.integers(len(HOSTS))]; w = listen.sea(d); name, size = listen.files(d)[stem]
    u = float(np.clip(at - 3.5 + g.uniform(-1.5, 1.5), 0, max(0, w.length(name) - PIECE - 1)))
    for tries in range(4):
        try: x, t0 = w.sound(name, size, u, u + PIECE); break
        except Exception as e: err = repr(e)[:150]; time.sleep(1 + 2 * tries)
    else: return err
    x = np.array(x[int((u - t0) * w.FS):][:int(PIECE * w.FS)], "f4"); near = [q for q in DONORS if listen.sea(q["deployment"]) is w]; donor = near[g.integers(len(near))]; G = GAPS if order != "on" else [q for q in GAPS if max(q[7:]) >= W.LONG]; gaps = list(G[g.integers(len(G))])
    if order == "lot": gaps = gaps[:8] + g.permutation(gaps[8:]).tolist()
    if order == "on": k = next(i for i in range(7, len(gaps)) if gaps[i] >= W.LONG); gaps = gaps[:k + 1] + (gaps[k] * g.uniform(.8, 1.6, g.integers(3, 9))).tolist()
    if len(x) < (PIECE - .5) * w.FS or not np.abs(x).max(): return "no sound"
    x, T, L, m = lay(x, w, g, donor["clicks"], np.array(gaps), CONTOURS[sea][g.integers(len(CONTOURS[sea]))])
    return w, x, T, L, dict(m, sea=sea, number=number, order=order, host=f"{d}_{stem}@{at:.1f}", at=round(u, 2), donor=donor["deployment"] + "_" + donor["call"], clicks=len(T))


def one(a):
    q = make(*a)
    if isinstance(q, str): return dict(number=a[1], error=q)
    w, x, T, _, o = q; C, s = listen.read(x, 0., w); ms = lambda t: " ".join(f"{1e3 * g:.1f}" for g in np.diff(t)); mine = lambda t: sum(np.abs(T - q).min() < SAME for q in t); audible = np.array([np.abs(s.t - q).min() < SAME for q in T])
    o.update(audible=int(audible.sum()), gaps_true_ms=ms(T[audible]), truth=W.judge(T[audible])[2], truth_of_all=W.judge(T)[2], found=0); c = max(C, key=lambda c: mine(c["t"]), default=None)
    if c is None or mine(c["t"]) < 5 or not audible.any(): return o
    o.update(found=1, level=round(float(np.median(c["db"][:9])), 1)); end = np.flatnonzero(audible)[-1]
    for way, t, H in (("place", c["t"], c["hidden"]), ("voice", c["voice"], c["voice_hidden"]), ("second", c["second"], ())):
        got = np.array([np.abs(t - q).min() < SAME for q in T]); word, _, read, *_ = W.judge(t, H); over = (t > T[-1] + SAME).any()
        o.update({way: word, way + "_as_read": read, way + "_missed": int((audible & ~got).sum()), way + "_strange": int(sum(np.abs(T - q).min() >= SAME for q in t)), way + "_end": "too long" if over else "right" if got[end] else "cut short"})
    first = min(T, key=lambda q: abs(q - c["t"][0])); o.update(same_end=int(abs(c["t"][-1] - c["second"][-1]) < SAME), gaps_ms=ms(c["t"]), second_gaps_ms=ms(c["second"]), as_heard=W.forecast(W.heard(c["around"], first))[0], copies_out=W.forecast(W.heard(W.clean(c["around"], c["echo"]), first))[0]); return o


def read(sea, table, source, keep, first, last, procs, out):
    global HOSTS, DONORS, GAPS, CONTOURS
    HOSTS = [(r["deployment"], r["file"], float(c)) for r in csv.DictReader(open(table)) if (r["deployment"][:3] == "dep") == (sea == "gulf") for c in r["calls"].split()]
    DONORS = pickle.load(open(pathlib.Path(keep) / "donors.pkl", "rb")); GAPS = times(source); CONTOURS = contours(); [listen.files(d) for d in sorted({h[0] for h in HOSTS})]; t = time.time()
    with Pool(int(procs)) as p: R = p.map(one, [(sea, i, o) for i in range(int(first), int(last)) for o in ORDERS], chunksize=4)
    bad = [r for r in R if "error" in r]; print(len(R), "made-up calls,", len(bad), "without sound", [(r["number"], r["error"]) for r in bad][:3], round(time.time() - t), "s")
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, COLUMNS, lineterminator="\n"); w.writeheader(); w.writerows(r for r in R if "error" not in r)


def limits(x, unit, tries=10000, seed=1):
    """95% limits of a mean when whole units are drawn again"""
    u, i = np.unique(np.array(unit), return_inverse=True); s, n = np.bincount(i, np.asarray(x, float)), np.bincount(i); k = np.random.default_rng(seed).integers(0, len(u), (tries, len(u))); return np.percentile(s[k].sum(1) / n[k].sum(1), (2.5, 97.5))


def count(*tables):
    R = [r for t in tables for r in csv.DictReader(open(t))]; seas = list(dict.fromkeys(r["sea"] for r in R)); good = lambda r: r["found"] == "1" and float(r["level"]) >= LOUD
    for sea in seas:
        S = [r for r in R if r["sea"] == sea]; print(f"\n{sea}: {len(S)} made-up calls (" + ", ".join(f"{k} {v}" for k, v in collections.Counter(r["order"] for r in S).items()) + f"), {sum(map(good, S))} found and of {LOUD:g} dB and more as read; in {sum(r['truth'] != r['truth_of_all'] for r in S)} the clicks that are no arrivals would change the word")
        for way in WAYS:
            print(f"   {way}")
            for truth in ("right", "wrong", "no forecast"):
                Q = [r for r in S if r["truth"] == truth]; c = collections.Counter(r[way] if good(r) else "not found" for r in Q); print(f"      {truth + ' in truth':22s}{len(Q):4d}   read as", ", ".join(f"{k} {v}" for k, v in c.most_common()))
    print("\nIs the last click that is an arrival also the last one read?")
    for name, Q in [(s, [r for r in R if r["sea"] == s and good(r)]) for s in seas] + ([("both", [r for r in R if good(r)])] if len(seas) > 1 else []):
        z = {w: np.array([r[w + "_end"] == "right" for r in Q], float) for w in WAYS[:3]}; d = z["place"] - z["voice"]; a, b = limits(d, [r["sea"] + r["number"] for r in Q])
        print(f"   {name:8s}{len(Q)} calls: with the copies {100 * z['place'].mean():.1f}, by the voice alone {100 * z['voice'].mean():.1f}, second reader {100 * z['second'].mean():.1f} of 100. The copies bring {100 * d.mean():+.1f} ({100 * a:+.1f} to {100 * b:+.1f})")
        for w in WAYS[:3]: e = collections.Counter(r[w + "_end"] for r in Q); print(f"      {w:8s}cut short {e['cut short']}, too long {e['too long']}; whole call without a fault {sum(int(r[w + '_missed']) + int(r[w + '_strange']) == 0 for r in Q)}")
    print("\nClick by click: how many of the clicks that a reader gives to the caller are the caller's, and how many of the caller's arrivals does it find?")
    for sea in seas:
        for w, gaps in (("place", "gaps_ms"), ("second", "second_gaps_ms")):
            Q = [r for r in R if r["sea"] == sea and good(r)]; given = sum(len(r[gaps].split()) + 1 for r in Q); strange, missed, there = (sum(int(r[k]) for r in Q) for k in (w + "_strange", w + "_missed", "audible"))
            print(f"   {sea:8s}{w:8s}{given - strange} of {given} clicks given to the caller are the caller's = {1 - strange / given:.3f}; it finds {there - missed} of {there} = {1 - missed / there:.3f}; no strange click in {sum(r[w + '_strange'] == '0' for r in Q)} of {len(Q)} calls")


if __name__ == "__main__": read(*sys.argv[2:10]) if sys.argv[1] == "read" else count(*sys.argv[1:])
