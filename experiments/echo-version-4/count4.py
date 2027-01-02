#!/usr/bin/env python3
"""The count of plan.md: version 3 (old) and version 4 (new) of the echo tools on the same recordings. A verdict for each step, both regions, every place by itself.

    python3 count4.py FOLDER            FOLDER: the tables of read4.py, weather.csv, and ground-first.csv and ground-new.csv (who_counts.py of T-3987)

Every range is drawn by days of a recorder, 10,000 times, because recordings of one day hold the same whales. 95 of 100 draws lie in it.
"""
import csv, gzip, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata

VOTE = ("BLE2018-384", "BLE2019-705", "SAV2018-509", "WIL2018-504", "HAT2018-501", "HAT2019-378", "VAC2018-510", "VAC2019-510"); DEEP = VOTE[:4]        # places like those of the practice; those deep enough for the distance
TRUE, FALSE, LOST, MORE, CHANCE, FIXED = 60., 10., 3., 1., .01, 2.31                                        # of 100, but for the last two: chance; km
SAME = 70, 75, 80
EARLY, FAINT, TAILS = 26., 21., dict(atlantic=5, islands=3)                                                               # ms; dB; tails in a recording
RUNS, LOTS = 10000, 100000
KM, POWER, DEPTH, SHARE = 1.53, .48, 430., .8                                                                              # the learned distance; the assumed depth of a whale, m, or this share of the recorder's


def table(folder, name):
    f = pathlib.Path(folder) / name; return list(csv.DictReader(gzip.open(f, "rt") if name.endswith(".gz") else open(f))) if f.exists() else []
def group(R, key): o = defaultdict(list); [o[key(r)].append(r) for r in R]; return o
def day(r): return r["recording"].rsplit("_", 1)[0] + r["recording"].rsplit("_", 1)[1][:8] if "T" in r["recording"] else r["recording"].rsplit("_", 1)[0]
def place(r): return r["recording"].rsplit("_", 1)[0]
def num(r, k): return float(r[k] or 0)


class Units:
    """Sums over days, and draws of days."""
    def __init__(s, R, *f):
        s.a = np.array([[sum(g(r) for r in v) for g in f] for v in group(R, day).values()], float).reshape(-1, len(f)); s.all = s.a.sum(0); n = len(s.a); s.n, s.recordings = n, len({r["recording"] for r in R}); s.draws = np.stack([np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), RUNS) @ s.a]).reshape(-1, len(f)) if n else np.full((RUNS, len(f)), np.nan)
    def get(s, f): return f(s.all), *np.nanquantile(f(s.draws.T), (.025, .975))


def ratio(i, j): return lambda x: 100 * x[i] / np.maximum(x[j], 1e-9)
def less(f, g): return lambda x: f(x) - g(x)
def say(q, sign=False): f = "+.1f" if sign else ".1f"; return f"{q[0]:{f}} ({q[1]:{f}} to {q[2]:{f}})"
def yes(*q): return "yes" if all(q) else "no"


def compare(name, R, old, new, cases, end=""):
    """Of cases, how many are hit by the old and by the new tool. -> units, both shares, the difference"""
    U = Units(R, old, new, cases); a, b = ratio(0, 2), ratio(1, 2); d = U.get(less(b, a)); print(f"   {name:58s} of {U.all[2]:7.0f}: old {U.all[0]:6.0f} = {say(U.get(a))}, new {U.all[1]:6.0f} = {say(U.get(b))}, difference {say(d, True)}; {U.n} days{end}"); return U.get(a), U.get(b), d


def backed(r, late=""): a = {r["answer" + late], r["side" + late]}; return "1" if "1" in a else "0" if "0" in a else "-1"            # four microphones back a line if one of the two questions says yes; it can be asked if one of them can be


def equal(M, L):
    """The two finders at the same reliability. The limit of the new one is raised until four microphones back as large a share of its lines as of the old one's at its own limit. Then: how many minutes does each find? In every draw of days the limit is chosen anew. Beside: both at SAME of 100."""
    days = sorted({day(r) for r in M} | {day(r) for r in L}); at = {d: i for i, d in enumerate(days)}; G = group(L, lambda r: (r["finder"], r["recording"])); Q, B = {}, {}; m = np.array([at[day(r)] for r in M])
    for f in ("old", "new"):
        q = sorted(((float(r["score"]), float(backed(r) == "1"), at[day(r)]) for r in L if r["finder"] == f and backed(r) != "-1"), reverse=True)
        if len(q) < 20: return None
        Q[f] = np.array(q); B[f] = np.array([max((float(u["score"]) for u in G[f, r["recording"]] if abs(float(u["mid"]) - float(r["mid"])) <= 20 and abs(float(u["ms"]) + float(u["way"]) * (float(r["mid"]) - float(u["mid"])) - 1 - float(r["ms"])) < 4), default=-np.inf) for r in M])
    def found(f, n, same):
        """share of the minutes, with each day counted n times, once `same` of the lines are backed (None: at the locked limit)"""
        w = n[Q[f][:, 2].astype(int)]; c = np.cumsum(w * Q[f][:, 1]) / np.maximum(np.cumsum(w), 1e-9); k = [len(c) - 1] if same is None else np.flatnonzero((c >= same - 1e-12) & (np.cumsum(w) >= 20)); return (100 * (n[m] * (B[f] >= (Q[f][k[-1], 0] if same is not None else -1e9))).sum() / max(n[m].sum(), 1e-9) if len(k) else 0.), c[-1]
    def two(n): a, c = found("old", n, None); b, _ = found("new", n, c); return a, b, b - a
    one = np.ones(len(days)); g = np.random.default_rng(0); D = np.quantile([two(n) for n in g.multinomial(len(days), one / len(days), 4000)], (.025, .975), axis=0); v = two(one); q = [(v[i], D[0, i], D[1, i]) for i in range(3)]
    print(f"   the new one made as reliable as the old one, minutes found: old {say(q[0])}, new {say(q[1])}, difference {say(q[2], True)}; both at " + "; ".join(f"{s} of 100 lines backed: " + ", ".join(f"{f} {found(f, one, s / 100)[0]:.1f}" for f in ("old", "new")) for s in SAME)); return q[2]


def find(F, votes):
    A, L, M, I = (table(F, k + ".csv.gz") for k in ("atlantic-recordings", "atlantic-lines", "atlantic-minutes", "islands-recordings")); M = [r for r in M if float(r["ms"]) >= EARLY]; A, I = ([r for r in q if not r["error"]] for q in (A, I)); print("1 FIND\n Atlantic, four microphones are the judge. Minutes of a known whale with a line of the finder; 40 ms later, where none should be")
    def part(title, keep, vote=False):
        m, n = [r for r in M if keep(place(r))], [r for r in L if keep(place(r))]
        if not m: return print(f"  {title}: no known whale with an echo of {EARLY:.0f} ms or more")
        print(f"  {title}: {len(m)} minutes of a known whale"); hit = lambda k: lambda r: float(bool(r[k])); one = lambda r: 1.; found = compare("found", m, hit("old"), hit("new"), one); wrong = compare("a line 40 ms later", m, hit("old_aside"), hit("new_aside"), one)
        for t, q in ((f"found, faint clicks (middle under {FAINT:.0f} dB)", [r for r in m if r["level"] and float(r["level"]) < FAINT]), ("found, several whales at once", [r for r in m if int(r["whales"]) > 1])):
            if q: compare(t, q, hit("old"), hit("new"), one)
        U = Units(m, hit("old"), hit("new"), hit("old_aside"), hit("new_aside"), one); net = U.get(lambda x: 100 * (x[1] - x[3] - x[0] + x[2]) / np.maximum(x[4], 1e-9)); print(f"   more found, less those 40 ms later: {say(net, True)}"); is_ = lambda f, a=None: lambda r: float(r["finder"] == f and backed(r) != "-1" and (a is None or backed(r) == a)); V = Units(n, is_("old", "1"), is_("old"), is_("new", "1"), is_("new")); a, b = V.get(ratio(0, 1)), V.get(ratio(2, 3)); d = V.get(less(ratio(2, 3), ratio(0, 1)))
        late = {f: 100 * np.mean([backed(r, "_late") == "1" for r in n if r["finder"] == f and backed(r, "_late") != "-1"] or [np.nan]) for f in ("old", "new")}; print(f"   lines that four microphones back: old {V.all[0]:.0f} of {V.all[1]:.0f} = {say(a)}, new {V.all[2]:.0f} of {V.all[3]:.0f} = {say(b)}, difference {say(d, True)}; the same lines 100 ms later: old {late['old']:.1f}, new {late['new']:.1f}; cannot be asked: old {sum(r['finder'] == 'old' and backed(r) == '-1' for r in n)}, new {sum(r['finder'] == 'new' and backed(r) == '-1' for r in n)}")
        strict = {f: 100 * np.mean([r["answer"] == "1" for r in n if r["finder"] == f and r["answer"] != "-1"] or [np.nan]) for f in ("old", "new")}; print(f"   by the stricter question alone (above the click): old {strict['old']:.1f}, new {strict['new']:.1f}"); e = equal(m, n)
        if vote: votes["1 find, Atlantic"] = yes(net[1] > 0, b[0] >= TRUE, e is not None and e[1] > 0)
    part("places like those of the practice (they vote)", lambda p: p in VOTE, True); part("Gulf of Maine, never tried before (no vote)", lambda p: p not in VOTE)
    for p in sorted({place(r) for r in M}): part(p, lambda q, p=p: q == p)
    n = lambda k: lambda r: num(r, k); print(" Both regions, all sounds shaken by up to 20 ms, so every line that is left is false")
    for title, R in (("Atlantic", A), ("islands", I)):
        U = Units(R, *map(n, ("lines_old", "shaken_old", "lines_new", "shaken_new", "lines_tested", "shaken_tested"))); a, b = U.get(ratio(1, 0)), U.get(ratio(3, 2)); d = U.get(lambda x: 100 * ((x[2] - x[3]) - (x[0] - x[1])) / np.maximum(x[0] - x[1], 1e-9)); print(f"  {title}: {len(R)} recordings; old {U.all[0]:.0f} lines, shaken {U.all[1]:.0f} = {say(a)} of 100; new {U.all[2]:.0f}, shaken {U.all[3]:.0f} = {say(b)}; lines less shaken ones, new against old, of 100: {say(d, True)}\n    beside, the old one with the self-test of the new one: {U.all[4]:.0f}, shaken {U.all[5]:.0f} = {say(U.get(ratio(5, 4)))} of 100; new against that {say(U.get(lambda x: 100 * ((x[2] - x[3]) - (x[4] - x[5])) / np.maximum(x[4] - x[5], 1e-9)), True)}; the new one gave none in {sum(num(r, 'doubted') for r in R):.0f} pieces")
        if title == "islands": votes["1 find, islands"] = yes(b[0] <= FALSE, d[1] > 0)
    for p, R in sorted(group(I, lambda r: r["place"]).items()): s = [sum(num(r, k) for r in R) for k in ("lines_old", "shaken_old", "lines_new", "shaken_new")]; print(f"   {p:12s} {len(R):3d} recordings: old {s[0]:4.0f}, shaken {s[1]:3.0f}; new {s[2]:4.0f}, shaken {s[3]:3.0f}")


def take_out(F, votes):
    A, I = table(F, "atlantic-cleaned.csv.gz"), table(F, "islands-cleaned.csv.gz"); print("\n2 TAKE OUT. Sounds that are off the list after the cleaning"); total = lambda k, steps, v="": lambda r: sum(num(r, f"{k}_{s}{v}") for s in steps); BAND = ((18,), "18 dB or more"), ((14,), "14 to 18 dB"), ((10,), "10 to 14 dB"), ((8,), "8 to 10 dB")
    def one(name, R, k, steps): return compare(name, R, total(k, steps, "_old"), total(k, steps, "_new"), total(k, steps))
    def laid(R):
        for a, x in (("in", "in the places of echoes"), ("any", "anywhere")):
            for b in ("loud", "faint"): compare(f"strange {b} clicks laid {x}, lost", R, lambda r: num(r, f"laid_{a}_{b}_old"), lambda r: num(r, f"laid_{a}_{b}_new"), lambda r: num(r, f"laid_{a}_{b}"))
    for title, keep in (("places like those of the practice (they vote)", lambda p: p in VOTE), ("Gulf of Maine (no vote)", lambda p: p not in VOTE)):
        R = [r for r in A if keep(place(r))]; print(f" Atlantic, {title}: {len(R)} recordings")
        if not R: continue
        Q = {}
        for k, x in (("echo", "echoes gone"), ("straight", "straight clicks lost"), ("aside", "sounds 31 ms behind an echo lost"), ("rest", "sounds that the judge does not know lost")):
            for steps, b in BAND: Q[k, steps[0]] = one(f"{x}, {b}", R, k, steps)
        compare("lines gone", R, lambda r: num(r, "lines_old"), lambda r: num(r, "lines_new"), lambda r: num(r, "lines")); laid(R)
        if keep(VOTE[0]): e, s = Q["echo", 18], Q["straight", 18]; votes["2 take out, Atlantic"] = yes(e[2][1] > 0, s[1][0] <= LOST, s[2][2] <= MORE)
    for p, R in sorted(group(A, place).items()): print(f"  {p}, {len(R)} recordings"); one("echoes gone, 18 dB or more", R, "echo", (18,)); one("straight clicks lost, 18 dB or more", R, "straight", (18,))
    print(f" Islands: {len(I)} recordings"); x = one("at a line of either finder, 18 dB or more", I, "line", (18,)); one("at a line 40 ms later, so by chance", I, "later", (18,)); y = one("at neither", I, "neither", (18,)); one("all sounds of 10 to 18 dB", I, "faint", (10, 14)); compare("lines gone", I, lambda r: num(r, "lines_old"), lambda r: num(r, "lines_new"), lambda r: num(r, "lines")); laid(I)
    U = Units(I, *(total(k, (18,), v) for k in ("line", "later") for v in ("_old", "_new", ""))); net = U.get(lambda q: 100 * ((q[1] - q[0]) / np.maximum(q[2], 1e-9) - (q[4] - q[3]) / np.maximum(q[5], 1e-9))); print(f"   more gone at a line, less what is more gone 40 ms later: {say(net, True)}"); votes["2 take out, islands"] = yes(net[1] > 0, y[1][0] <= LOST, y[2][2] <= MORE); names = {r["recording"]: r["place"] for r in table(F, "islands-recordings.csv.gz")}
    for p, R in sorted(group(I, lambda r: names[r["recording"]]).items()): print(f"  {p}, {len(R)} recordings"); one("at a line of either finder, 18 dB or more", R, "line", (18,)); one("at neither", R, "neither", (18,))


# ---------------------------------------------------------------- distance

def alone(ms, H): z = min(DEPTH, SHARE * H); t = 1.5 * ms; return (4 * H * z - t * t) / (2 * t) / 1e3
def centred(x, g): x = np.asarray(x, float); o = np.zeros(len(x)); [o.__setitem__(g == k, rankdata(x[g == k]) / ((g == k).sum() + 1) - .5) for k in np.unique(g)]; return o
def tie(x, y, g, out=None):
    a, b = centred(x, g), centred(y, g)
    if out is not None: c = centred(out, g); a, b = (q - c * (q @ c) / max(c @ c, 1e-12) for q in (a, b))
    return float((a @ b) / max(np.sqrt((a @ a) * (b @ b)), 1e-12))


def distance(F, votes):
    H = {r["recording"]: float(r["depth"]) for r in table(F, "atlantic-recordings.csv.gz") if not r["error"]}; W = {}; known = set()
    for (rec, whale), v in group([r for r in table(F, "atlantic-minutes.csv.gz") if float(r["ms"]) >= EARLY and place(r) in VOTE], lambda r: (r["recording"], r["whale"])).items():
        known.add((rec, whale))
        for f in ("old", "new"):
            q = [(alone(float(r[f]), H[rec]), float(r["range"]) / 1e3) for r in v if r[f] and alone(float(r[f]), H[rec]) > 0]
            if q: a, b = np.median(q, 0); W[f, rec, whale] = dict(recording=rec, assumed=a, learned=KM * a ** POWER, fixed=FIXED, four=b)
    near = lambda k: lambda r: float(2 / 3 <= r[k] / r["four"] <= 1.5); print(f"\n3 DISTANCE, against four microphones. Learned: {KM} km x (distance with the assumed depth, km) ^ {POWER}")
    for f in ("old", "new"):
        for title, P in (("Blake, Savannah, Wilmington" + (" (they vote)" if f == "new" else ""), DEEP), ("the shallow places", VOTE[4:])):
            R = [v for k, v in W.items() if k[0] == f and place(v) in P]; n = sum(k[0].rsplit("_", 1)[0] in P for k in known)
            if len(R) < 5: print(f"  {f} lines, {title}: {len(R)} of {n} whales"); continue
            U = Units(R, near("assumed"), near("learned"), near("fixed"), lambda r: 1.); t = lambda R: tie([r["learned"] for r in R], [r["four"] for r in R], np.array([place(r) for r in R])); G = list(group(R, day).values()); g = np.random.default_rng(0); D = np.quantile([t([r for i in g.integers(0, len(G), len(G)) for r in G[i]]) for _ in range(2000)], (.025, .975)); a, b = (U.get(less(ratio(1, 3), ratio(k, 3))) for k in (0, 2)); print(f"  {f} lines, {title}: {len(R)} of {n} whales have a distance, {U.n} days; rank tie {t(R):+.2f} ({D[0]:+.2f} to {D[1]:+.2f}); within a factor of 1.5, of 100: assumed depth {say(U.get(ratio(0, 3)))}, learned {say(U.get(ratio(1, 3)))}, always {FIXED} km {say(U.get(ratio(2, 3)))}; learned less assumed {say(a, True)}, learned less always {FIXED} km {say(b, True)}")
            if f == "new" and P is DEEP: votes["3 distance"] = yes(D[0] > 0, a[1] > 0, b[1] > 0)


# ---------------------------------------------------------------- waves

def middle(a): a = np.sort(a); k = len(a) // 5; return float(np.mean(a[k:len(a) - k]))


def sea(F, region, finder, noise, weather):
    """day of a recorder -> tail, height, wind, noise: means of its recordings. Only recorders with two such days or more."""
    T = group([r for r in table(F, f"{region}-tails.csv.gz") if r["finder"] == finder and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25], lambda r: r["recording"]); o = defaultdict(list)
    for k, v in T.items():
        if len(v) >= TAILS[region] and k in weather: rec, date = k.rsplit("_", 1) if region == "atlantic" else k.rsplit("_", 2)[:2]; o[rec, date[:8]].append((middle([np.log(float(r["tail_ms"])) - .51 * np.log(float(r["ms"]) / 200) for r in v]), float(weather[k]["height"]), float(weather[k]["wind"]), noise.get(k, np.nan), len(v)))
    n = defaultdict(int); [n.__setitem__(k[0], n[k[0]] + 1) for k in o]; return {k: np.array(v).mean(0) for k, v in sorted(o.items()) if n[k[0]] > 1}


def lot(x, y, g, out=None):
    a, b = centred(x, g), centred(y, g)
    if out is not None: c = centred(out, g); a, b = (q - c * (q @ c) / max(c @ c, 1e-12) for q in (a, b))
    G = np.random.default_rng(1); s = np.zeros(LOTS)
    for k in np.unique(g): i = np.flatnonzero(g == k); s += G.permuted(np.tile(b[i], (LOTS, 1)), axis=1) @ a[i]
    return (1 + int((s >= a @ b - 1e-12).sum())) / (1 + LOTS)


def waves(F, votes):
    weather = {r["call"]: r for r in table(F, "weather.csv")}; print("\n4 WAVES: the tail of the echo against the height of the waves (ERA5), days of one recorder against each other")
    if not weather: return print("  no weather yet")
    noise = {f"{f.name[:-7]}_{r['recording']}": float(r["noise"]) for f in (pathlib.Path(__file__).resolve().parent.parent / "whale-minutes" / "recordings").glob("*.csv.gz") for r in csv.DictReader(gzip.open(f, "rt")) if r["noise"]}; noise.update({k: float(np.median([float(r["noise_db"]) for r in v])) for k, v in group(table(F, "islands-pieces.csv.gz"), lambda r: r["recording"]).items()}); good = []
    for region in ("atlantic", "islands"):
        D = {f: sea(F, region, f, noise, weather) for f in ("old", "new")}
        for f, d in D.items():
            if len(d) < 5: print(f"  {region}, {f}: {len(d)} days"); good.append(False) if f == "new" else None; continue
            a, g = np.array(list(d.values())), np.array([k[0] for k in d]); p = lot(a[:, 0], a[:, 1], g); ok = np.isfinite(a[:, 3]).all(); print(f"  {region}, {f} lines: {len(d)} days of {len(set(g))} recorders, {a[:, 4].sum():.0f} echoes; height {tie(a[:, 0], a[:, 1], g):+.2f}, chance {p:.5f}; wind {tie(a[:, 0], a[:, 2], g):+.2f}" + (f"; noise {tie(a[:, 0], a[:, 3], g):+.2f}; height with the noise taken out {tie(a[:, 0], a[:, 1], g, a[:, 3]):+.2f}, chance {lot(a[:, 0], a[:, 1], g, a[:, 3]):.5f}" if ok else "")); f == "new" and good.append(p <= CHANCE)
        K = sorted(set(D["old"]) & set(D["new"]))
        if len(K) > 4: g = np.array([k[0] for k in K]); x, y = (np.array([D[f][k] for k in K]) for f in ("old", "new")); print(f"  {region}, the same {len(K)} days: height, old {tie(x[:, 0], x[:, 1], g):+.2f}, new {tie(y[:, 0], y[:, 1], g):+.2f}")
    votes["4 waves"] = yes(len(good) == 2, *good)


# ---------------------------------------------------------------- ground

def ground(F):
    """No vote: the two numbers of the ground keep the lines of version 1. The curve against the angle is that of the whales of T-3987, so nothing is fitted to the new ones."""
    S = {k: [r for r in table(F, f"ground-{k}.csv") if not r["no"]] for k in ("first", "new")}; print("\n5 GROUND at the islands, no vote")
    if not S["first"]: return print("  not counted yet")
    ref = [r for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent.parent / "rocky-islands" / "counted.csv")) if not r["no"]]; B = lambda R: (lambda s: np.stack([np.ones(len(R)), s, s ** 2], 1))(np.sin(np.radians([float(r["angle"]) for r in R]))); C = {k: np.linalg.lstsq(B(ref), np.array([float(r[k]) for r in ref]), rcond=None)[0] for k in ("all_db", "stretch")}; m = B(ref).mean(0)
    def spots(R):
        Y = np.stack([np.array([float(r[k]) for r in R]) - (B(R) - m) @ C[k] for k in C], 1); o = defaultdict(lambda: defaultdict(list)); [o[r["place"], r["hydrophone"]][r["recording"]].append(Y[i]) for i, r in enumerate(R)]; return {u: np.array([np.median(v, 0) for v in q.values()]) for u, q in o.items()}
    A = spots(ref); g = np.random.default_rng(2)
    for k, R in S.items():
        Q = spots(R); u = np.concatenate([[i] * len(b) for i, b in enumerate(Q.values())]); print(f"  lines of version {'1' if k == 'first' else '4'}: {len(R)} whales that count, {len(u)} recordings, {len(Q)} hydrophones")
        for i, name in enumerate(("what comes back, dB", "stretch")):
            X = np.concatenate([b[:, i] for b in Q.values()]); D = np.abs(X[:, None] - X[None]); up = np.triu(np.ones(D.shape, bool), 1); f = lambda u: D[up & (u[:, None] == u[None])].mean(); same = (up & (u[:, None] == u[None])).any(); a = f(u) if same else np.nan; p = np.nan if not same else np.mean([f(g.permutation(u)) <= a + 1e-12 for _ in range(4000)]); K = [x for x in Q if x in A]; print(f"    {name}: two recordings of one hydrophone differ {a / D[up].mean():.2f} times as much as any two, chance {p:.4f}; against T-3987 at {len(K)} hydrophones, middle difference {np.median([abs(np.median(A[x][:, i]) - np.median(Q[x][:, i])) for x in K]):.2f}")


def main(F): votes = {}; find(F, votes); take_out(F, votes); distance(F, votes); waves(F, votes); ground(F); print("\nVERDICTS"); [print(f"{k}: {v}") for k, v in votes.items()]


if __name__ == "__main__": main(sys.argv[1])
