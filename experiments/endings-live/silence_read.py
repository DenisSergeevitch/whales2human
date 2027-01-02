"""Reads the sound of T-3250 once more as an ear that hears it live, and goes on after the first wide gap: every own click at the moment at which it is known.
Needs the sound (1,884 stretches of four minutes) and the rows that own-clicks/listen.py writes from test.csv (KEEP). Nothing of this is needed for silence_count.py.

python3 silence_read.py read KEEP STATES PROCESSES     one file for each stretch
python3 silence_read.py tables STATES KEEP OUT         words.csv, early-gulf.csv, early-pacific.csv
"""
import collections, csv, pathlib, pickle, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; OWN = HERE.parent / "own-clicks"; sys.path.insert(0, str(OWN))
SILENCES = (100, 125, 150, 175, 200, 250, 300)  # ms
SAME_START = .002  # s, a row here and a row of live-1..3.csv are one if they start together


def stretch(x, t0, w, F):
    """{number of the row read afterwards, or a negative one if there is none: states, level}. A state is (moment T at which it is known, last own click, number of own clicks, starting pace, last six gaps, clicks that still come after that last click)"""
    import count, ear, listen, live as V, words as W
    f4 = w.F4; watch = [n for n, c in enumerate(F) if len(c["t"]) >= V.SHORT and np.median(c["db"][:9]) >= V.FAINT and np.median(c["colour"][:9]) <= V.HUE]; N = {}
    if not watch: return N
    y = listen.flat(x, w).astype(float); s = V.Heard(y, f4, t0); span = {n: (F[n]["t"][4], F[n]["t"][-1] + ear.GAP) for n in watch}; kept, store = {}, V.Store()
    past = {n for n in watch if W.opening(np.diff(F[n]["t"])) is not None}; wait = {n: F[n]["t"][min(13, len(F[n]["t"]) - 1)] for n in watch}; gone, bad, seen = set(), set(), set()
    for i in sorted({int(i) for a, b in span.values() for i in range(*np.searchsorted(s.t, (a, b)))}):
        T = s.t[i]; on = [n for n in watch if n not in gone and span[n][0] <= T <= span[n][1]]
        for n in [n for n in on if n not in past and T > wait[n] and n not in N]: gone.add(n); on.remove(n)
        if not on: continue
        q = s.upto(i, int(np.searchsorted(s.t, min([T - V.BACK] + [F[n]["t"][0] - 5 for n in on]))))
        if q is None: continue
        L = V.rows(q, ear.PLACE, kept, store, i); e = s.end(i)
        for own, _ in L:
            if s.t[own[-1]] < T - 1.3 or s.t[own[0]] > T or tuple(own) in seen: continue
            seen.add(tuple(own)); t, db, _, _ = listen.mend(y[:e], f4, t0, q, np.searchsorted(q.at, own))
            if len(t) < W.WAIT or np.median(db[:9]) < count.LOUD or W.opening(np.diff(t)) is None: continue
            n = V.partner(t, F)
            if n is None: n = -1 - int(1e4 * t[0])
            if n in bad: continue
            if n not in N:
                hue = float(np.median(listen.colour(x, np.round((t[:9] - t0) * w.FS).astype(int), w.FS)))
                C = [dict(file="", t=s.t[list(o)], db=10 * np.log10(s.e[list(o)] / q.noise), i=o[-1]) for o, _ in L]; count.twins(C)
                if hue > count.COLOUR or next(c for c in C if c["i"] == own[-1])["echo_of"] is not None: bad.add(n); continue
                N[n] = dict(states=[], level=float(np.median(db[:9])))
            last = float(t[-1]); N[n]["states"].append((float(T), last, len(t), float(W.opening(np.diff(t))), np.diff(t)[-6:].round(5).tolist(), int((F[n]["t"] > last + V.SAME).sum()) if n >= 0 else None))
    for n, v in N.items(): v["full"] = F[n]["t"] if n >= 0 else None
    return N


def one(a):
    import listen, live as V
    d, stem, k, keep, out = a; name = f"{d}_{stem}_{k:02d}.pkl"; q = pathlib.Path(out) / name
    if q.exists(): return 0
    with open(pathlib.Path(keep) / name, "rb") as f: F = pickle.load(f)
    o = {}
    if any(len(c["t"]) >= V.SHORT and np.median(c["db"][:9]) >= V.FAINT for c in F): x, t0 = V.sound(d, stem, k); o = stretch(x, t0, listen.sea(d), F)
    h = q.with_name("half_" + name)
    with open(h, "wb") as f: pickle.dump(o, f)
    h.replace(q); return len(o)


def silent(states, S):
    """(moment, clicks that still come, clicks so far) when S seconds have gone by after the last own click that is known, for the first time"""
    for i, (T, last, n, _, _, left) in enumerate(states):
        say = max(T, last + S)
        if say < (states[i + 1][0] if i + 1 < len(states) else np.inf): return say, left, n


def w01(r, look=False):
    """clicks that still come after the forecast of W01 as live-1..3.csv has it: made in time, and sure. '' without one"""
    if r["cut_click"] == "" or r["cut_after"] != "0" or r["cut_sure"] != "1": return ""
    if look and not (r["look_click"] == r["cut_click"] and r["look_after"] == "0" and r["look_sure"] == "1"): return ""
    return r["cut_left"]


def tables(states, keep, out):
    import count
    csv.field_size_limit(10 ** 8); T = collections.defaultdict(list); enc = {}; W = []
    for k in (1, 2, 3):
        with open(OWN / f"live-{k}.csv") as f:
            for r in csv.DictReader(f): T[r["deployment"], r["file"]].append(r)
    for (d, f, _), e in count.encounters(str(OWN / "test.csv")).items(): enc[d, f] = e
    used = set()
    for p in sorted(pathlib.Path(states).glob("*.pkl")):
        if p.name.startswith("half_"): continue
        stem = p.stem.rsplit("_", 1)[0]; key = next(k for k in enc if "_".join(k) == stem)
        with open(p, "rb") as f: N = pickle.load(f)
        for n, v in N.items():
            if not v["states"]: continue
            known = n >= 0; start = float(v["full"][0]) if known else -(n + 1) / 1e4
            r = next((r for r in T[key] if known and abs(float(r["start"]) - start) < SAME_START), None)
            kind = "table" if r else "not in table" if known else "lost"
            if r:
                if id(r) in used: continue                                                      # the same row, reached from the stretch beside it
                used.add(id(r))
            o = dict(sea="gulf" if stem[:3] == "dep" else "pacific", deployment=key[0], file=key[1], encounter=enc[key], start=f"{start:.4f}", kind=kind, clicks=len(v["full"]) if known else "", w01_left=w01(r) if r else "", look_left=w01(r, True) if r else "", left_at_nine=v["states"][0][5] if known else "")
            for S in SILENCES: say, left, m = silent(v["states"], S / 1e3); o.update({f"said_{S}": f"{say - start:.3f}", f"clicks_{S}": m, f"left_{S}": left if known else ""})
            W.append(o)
    W.sort(key=lambda o: (o["sea"], o["deployment"], o["file"], float(o["start"])))
    with open(pathlib.Path(out) / "words.csv", "w", newline="") as f: w = csv.DictWriter(f, W[0], lineterminator="\n"); w.writeheader(); w.writerows(W)
    E = count.encounters(str(OWN / "test.csv")); R = {"gulf": [], "pacific": []}
    for c in count.load(str(keep)):
        k = count.key(c)
        if k in E and c["level"] >= 22 and c["hue"] <= -7 and c["echo_of"] is None: R["gulf" if k[0][:3] == "dep" else "pacific"].append((E[k], k[1], f"{c['t'][0]:.4f}", len(c["t"]), " ".join(f"{1e3 * g:.1f}" for g in np.diff(c["t"])[:8])))
    for sea, L in R.items():
        with open(pathlib.Path(out) / f"early-{sea}.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("encounter file start clicks first_gaps_ms".split()); w.writerows(sorted(L))
    print(len(W), "rows heard live,", {s: len(L) for s, L in R.items()}, "rows from the first click")


if __name__ == "__main__":
    if sys.argv[1] == "tables": tables(*sys.argv[2:5])
    else:
        import listen
        from multiprocessing import Pool
        keep, out, n = sys.argv[2:5]; pathlib.Path(out).mkdir(exist_ok=True)
        with open(OWN / "test.csv") as f: L = [(r["deployment"], r["file"], int(r["stretch"]), keep, out) for r in csv.DictReader(f)]
        for d in sorted({a[0] for a in L}): listen.files(d)
        with Pool(int(n)) as p: print(sum(p.imap_unordered(one, L)), "rows")
