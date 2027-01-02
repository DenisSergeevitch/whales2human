#!/usr/bin/env python3
"""The count of plan.md: five steps, one verdict each, and a mark for each place.

    python3 count_steps.py FOLDER counted.csv                     FOLDER: the tables of read_steps.py and weather.csv; counted.csv: the two numbers of the same whales, by who_counts.py of T-3987
    python3 count_steps.py lot FOLDER                             only how many lines there are in recordings drawn by lot, no verdict

Every range is drawn by recordings, 10,000 times. "Clean" means that echo lines stand out: at least LINES of them, and at most TURNED as many with time turned round.
"""
import csv, gzip, pathlib, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata
import places
import region
import smear

LOT = sys.argv[1:2] == ["lot"]; FOLDER = pathlib.Path(sys.argv[2 if LOT else 1])
LINES, TURNED, FEWEST = 5, .2, 5                       # lines in a clean recording; lines turned round for each of them; recordings (or units) that a mark for a place needs
FALSE = .10                                            # step 1
GONE, GONE_LOW, STAY, STAY_LOW, STRANGERS, BESIDE = .80, .70, .95, .90, .80, .30        # step 2
WHALE, NEAR = 430., 2.                                 # step 3: depth of a whale, m, or .8 of the microphone's; km
PIECES, POWER = 5, .51                                 # step 4: tails in a recording; how the tail grows with the delay (T-2891)
UNIT, KNOWN = 3, places.HERE.parent / "rocky-islands" / "counted.csv"       # step 5: recordings of a hydrophone in both tables; the numbers of T-3987
RUNS, LOTS = 10000, 100000
ORDER = ("Kauai", "PHR A", "PHR B north", "PHR B south", "Kona", "Saipan", "Wake east", "Wake west", "Howland", "Ladd", "Cross")


def table(name): return list(csv.DictReader(gzip.open(FOLDER / f"{name}.csv.gz", "rt")))
def group(R, key): o = defaultdict(list); [o[r[key]].append(r) for r in R]; return o


def drawn(units, f, level=(.025, .975), runs=RUNS):
    """f of the units and its range, the units drawn anew with their parts."""
    g = np.random.default_rng(0); n = len(units); return f(np.arange(n)), *np.nanquantile([f(g.integers(0, n, n)) for _ in range(runs)], level)


def share(units, level=(.025, .975)):
    """units: (hits, cases) of each recording. The share with its range."""
    a = np.array(units, float).reshape(-1, 2); return (*drawn(a, lambda i: a[i, 0].sum() / max(a[i, 1].sum(), 1e-9), level=level), int(a[:, 0].sum()), int(a[:, 1].sum()), len(a))


def say(s): return f"{s[3]} of {s[4]} = {100 * s[0]:.1f} of 100 ({100 * s[1]:.1f} to {100 * s[2]:.1f}), {s[5]} recordings"


def mark(ok, enough): return "yes" if ok and enough else "too little" if not enough else "no"


# ---------------------------------------------------------------- 1 find

def halves(L):
    """Lines and lines turned round in the even and in the odd pieces of a recording. Each half counts if the other half is clean, so that no half vouches for itself."""
    n = np.zeros((2, 2), int)
    for r in L: n[int(r["piece"]) % 2, int(int(r["sense"]) < 0)] += 1
    good = lambda q: q[0] >= LINES // 2 and q[1] <= TURNED * q[0]; return [n[k] for k in (0, 1) if good(n[1 - k])]


def again(R, L):
    """Beside: the lines that T-2639 had heard in the copies with 10,000 samples a second. Does the new reading hear a line at the same minute (45 s) and delay (8 ms)? By chance: with the delays of the next recording in the list."""
    names = {(r["deployment"], r["recording"][-15:]): r["recording"] for r in R}; old = defaultdict(list); G = group([r for r in L if r["sense"] == "1"], "recording")
    for r in csv.DictReader(gzip.open(places.HERE / "heard.csv.gz", "rt")):
        k = names.get((r["deployment"], r["file"])); k and float(r["score"]) >= 6 and float(r["turned"]) < 5 and float(r["delay_ms"]) >= 25 and old[k].append((float(r["after_s"]) + 30, float(r["delay_ms"])))
    K = sorted(old); hit = lambda k, t, ms: any(abs(float(q["mid_s"]) - t) <= 45 and abs(float(q["ms"]) + float(q["way"]) * (t - float(q["mid_s"])) - ms) <= 8 for q in G[k]); D = [ms for k in K for _, ms in old[k]]
    if K: a = [(sum(hit(k, *x) for x in old[k]), len(old[k])) for k in K]; b = sum(hit(k, t, D[(i + j + 7) % len(D)]) for i, k in enumerate(K) for j, (t, _) in enumerate(old[k])); print(f"   beside: lines of the old reading that are heard again: {say(share(a))}; with the delays of other recordings {b}")


def find(R, L, marks):
    by = {r["recording"]: r["place"] for r in R}; U = defaultdict(list); clean = set(); G = group(L, "recording")
    for r in R:
        n = Counter(int(q["sense"]) for q in G[r["recording"]]); h = halves(G[r["recording"]]); h and U[r["place"]].append((sum(q[1] for q in h), sum(q[0] for q in h)))
        if n[1] >= LINES and n[-1] <= TURNED * n[1]: clean.add(r["recording"])
    A = share([u for v in U.values() for u in v]); print("1 FIND. False lines, by turning time round, for each line; a half of a recording counts if the other half is clean"); print("   all:", say(A)); n = group(R, "place"); out = {}
    for p in ORDER:
        if p not in n: continue
        s = share(U[p]) if U[p] else (np.nan,) * 3 + (0, 0, 0); c = sum(r["recording"] in clean for r in n[p]); marks[p]["find"] = mark(s[0] <= FALSE, s[5] >= FEWEST); print(f"   {p:12s} {len(n[p]):3d} recordings, {c:3d} clean; {say(s) if s[5] else 'none counts'}: {marks[p]['find']}")
    again(R, L); p = np.mean([share(v)[0] for v in U.values() if len(v) >= FEWEST]); ok = A[4] > 0 and A[0] <= FALSE and A[2] <= 1.5 * FALSE; print(f"   every place alike: {100 * p:.1f} of 100\n   VERDICT 1: {'the lines are real' if ok else 'not shown' if A[4] else 'undecided'} (asked: at most {100 * FALSE:.0f} of 100, upper end at most {150 * FALSE:.0f})"); return clean, ok


# ---------------------------------------------------------------- 2 take out

WAYS = dict(new="each echo cut from its beginning to its end", old="13 ms behind each click, once, as T-2975", three="13 ms behind each click, three rounds", beside="the first with every cut 40 ms too late, a control")


def take_out(marks, clean, place):
    C = [r for r in table("cleaned") if r["recording"] in clean]; G = group(C, "recording"); s = {k: share([(sum(int(q[k]) for q in v), len(v)) for v in G.values()]) for k in WAYS}; print("\n2 TAKE OUT\n   a  Echo lines of whales that hunt, gone after the cleaning (clean recordings, the piece with the most lines)")
    for k, name in WAYS.items(): print(f"      {name:46s} {say(s[k])}")
    d = {k: drawn(list(G.values()), lambda i, v=list(G.values()), k=k: sum(int(q["new"]) - int(q[k]) for j in i for q in v[j]) / sum(len(v[j]) for j in i)) for k in ("old", "three", "beside")}; [print(f"      new less {k}: {100 * q[0]:+.1f} ({100 * q[1]:+.1f} to {100 * q[2]:+.1f})") for k, q in d.items()]
    L = [r for r in table("laid") if r["before"] == "1" and r["recording"] in clean]; stay = {i: share([(sum(int(q["after"]) for q in v), len(v)) for v in group([r for r in L if r["in_echo"] == i], "recording").values()]) for i in "10"}; print(f"   b  Clicks of a stranger that we laid in, still listed after the cleaning\n      into the very echoes that were cut out         {say(stay['1'])}\n      anywhere                                       {say(stay['0'])}")
    n = table("cleaned_clicks"); q = {k: sum(int(r[k]) for r in n if r["recording"] in clean) for k in ("before", *WAYS)}; print("      clicks listed in all:", ", ".join(f"{k} {v}" for k, v in q.items()))
    K = table("calls"); H = [r for r in K if r["new_gone"]]; G = group(H, "stretch"); c = {k: share([(sum(int(q[k + "_gone"]) for q in v), len(v)) for v in G.values()]) for k in WAYS}; true = [r for r in K if r["echo"] == "0" and r["new_same"]]; c["same"] = share([(sum(int(q["new_same"]) for q in v), len(v)) for v in group(true, "stretch").values()]); D = [r for r in K if r["echo"] == "1" and r["new_same"]]; W = table("laid_calls"); c["laid"] = share([(sum(int(q["after"]) for q in v), len(v)) for v in group(W, "stretch").values()])
    print(f"   c  Calls: {len(K)} listed, {sum(r['echo'] == '1' for r in K)} of them echoes of the call before; {len(H)} calls with a sure echo, {sum(r['sure_back'] == '1' and r['echo'] == '0' for r in K)} with time turned round"); [print(f"      echo gone, {name:46s} {say(c[k])}") for k, name in WAYS.items()]
    print(f"      calls that are no echo, listed the same        {say(c['same'])}; with 13 ms once {sum(int(r['old_same']) for r in true)}, in three rounds {sum(int(r['three_same']) for r in true)}, too late {sum(int(r['beside_same']) for r in true)}\n      echoes that were listed as calls, still listed {sum(int(r['new_same']) for r in D)} of {len(D)}, with 13 ms once {sum(int(r['old_same']) for r in D)}, in three rounds {sum(int(r['three_same']) for r in D)}\n      calls of a stranger laid over the echo, listed {say(c['laid']) if W else 'none'}")
    T = {"echo lines gone": s["new"][0] >= GONE and s["new"][1] >= GONE_LOW, "not by cutting anywhere": s["beside"][0] <= BESIDE, "strangers' clicks stay": stay["1"][0] >= STAY and stay["1"][1] >= STAY_LOW, "echoes of calls gone": c["new"][0] >= GONE and c["new"][1] >= GONE_LOW, "calls stay": c["same"][0] >= STAY and c["same"][1] >= STAY_LOW, "strangers' calls stay": c["laid"][0] >= STRANGERS}; ok = all(T.values()); print("   " + ", ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in T.items())); print(f"   VERDICT 2: {'the echoes go and the whales stay' if ok else 'not shown in full'}")
    lines, calls = group(C, "recording"), group(H, "stretch"); name = {r["stretch"]: r["place"] for r in K}
    for p in ORDER:
        a = [(sum(int(q["new"]) for q in v), len(v)) for k, v in lines.items() if place[k] == p]; b = [(sum(int(q["new_gone"]) for q in v), len(v)) for k, v in calls.items() if name[k] == p]
        if p not in marks: continue
        x, y = (tuple(map(sum, zip(*q))) if q else (0, 0) for q in (a, b)); marks[p]["take out"] = mark(all(h >= GONE * n for h, n in (x, y) if n >= FEWEST), len(a) >= FEWEST or len(b) >= FEWEST); print(f"   {p:12s} lines gone {x[0]:3d} of {x[1]:3d} in {len(a):2d} recordings, echoes of calls gone {y[0]:3d} of {y[1]:3d}: {marks[p]['take out']}")
    return ok


# ---------------------------------------------------------------- 3 distance

def away(ms, H, mic):
    """km from the microphone to a whale WHALE m deep whose echo off the surface comes ms after the click (T-2975)."""
    u = H - mic; z = min(WHALE, .8 * u); t = 1.5 * ms; return np.maximum((4 * u * z - t * t) / (2 * t), abs(u - z)) / 1e3


def centred(x, g): return x - (np.bincount(g, x) / np.maximum(np.bincount(g), 1))[g]
def tie(x, y, g): a, b = centred(rankdata(x), g), centred(rankdata(y), g); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def left(x, y, z, g):
    """tie of x and y when z is taken out of both."""
    a, b, c = (centred(rankdata(q), g) for q in (x, y, z)); a, b = (q - c * (q @ c) / (c @ c) for q in (a, b)); return float(a @ b / np.sqrt((a @ a) * (b @ b)))


def slope(x, y, g):
    i, j = np.triu_indices(len(x), 1); k = (g[i] == g[j]) & (np.abs(x[j] - x[i]) > 1e-6); return float(np.median((y[j] - y[i])[k] / (x[j] - x[i])[k])) if k.any() else np.nan


def whales_away(clean, place):
    """recording, place, km, high tones less low ones in dB, loudness in dB of every whale in a clean recording."""
    W = defaultdict(list); [W[r["recording"], r["whale"]].append(r) for r in table("minutes") if r["recording"] in clean]; o = []
    for (rec, _), M in W.items(): p = place[rec]; o.append((rec, p, float(np.mean(away(np.array([float(m["ms"]) for m in M]), region.depth(rec + ".npz"), region.mic(p)))), float(np.mean([float(m["band4"]) - float(m["band2"]) for m in M])), float(np.median([float(m["loud"]) for m in M]))))
    return o


def distance(marks, clean, place):
    o = whales_away(clean, place)
    names = sorted({x[0] for x in o}); at = [np.array([i for i, x in enumerate(o) if x[0] == n]) for n in names]; g = np.unique([x[1] for x in o], return_inverse=True)[1]; d, y = (np.array([x[i] for x in o]) for i in (2, 3)); f = lambda i, s=None: (lambda k: tie(d[k], y[k], g[k]))(np.concatenate([at[j] for j in i])); r = drawn(names, f, level=(.01, .99)); near = d <= NEAR; h = lambda i: (lambda k: slope(d[k], y[k], g[k]))((lambda k: k[near[k]])(np.concatenate([at[j] for j in i])))
    s = drawn(names, h, runs=1000); ok = r[2] < 0; print(f"\n3 DISTANCE by the surface echo against the tones that the water swallows (25 to 40 kHz less 10 to 16 kHz)\n   {len(o)} whales in {len(names)} clean recordings, compared within a place: rank {r[0]:+.2f} (99 of 100 on either side: {r[1]:+.2f} to {r[2]:+.2f}); up to {NEAR:.0f} km {near.sum()} whales, {s[0]:+.1f} dB a km ({s[1]:+.1f} to {s[2]:+.1f}); the books say -4.8 to -5.4\n   beside: with the loudness of the clicks taken out {left(d, y, np.array([x[4] for x in o]), g):+.2f}\n   VERDICT 3: {'the distance is real' if ok else 'not shown'} (asked: the upper end below 0)")
    for p in marks:
        q = np.array([x[1] == p for x in o]) if o else np.zeros(0, bool); n = len({x[0] for x in o if x[1] == p}); v = tie(d[q], y[q], np.zeros(q.sum(), int)) if q.sum() > 3 else np.nan; marks[p]["distance"] = mark(v <= -.25, q.sum() >= 10 and n >= FEWEST); print(f"   {p:12s} {q.sum():3d} whales in {n:2d} recordings, {np.min(d[q]) if q.any() else 0:.1f} to {np.max(d[q]) if q.any() else 0:.1f} km, rank {v:+.2f}: {marks[p]['distance']}")
    return ok


# ---------------------------------------------------------------- 4 waves

def tails_and_wind(clean, place):
    """Tail of the surface echo, tail of the click itself, noise, wind and height of the waves for every clean recording with PIECES tails or more, of recorders with two such recordings or more."""
    T = defaultdict(list); [T[r["recording"]].append(r) for r in table("tails") if r["recording"] in clean and float(r["out"]) >= smear.FIT and smear.SHORT < float(r["tail_ms"]) < smear.LONG and float(r["ms"]) >= smear.EARLY]; wx = {r["call"]: r for r in csv.DictReader(open(FOLDER / "weather.csv"))}; noise = {k: float(np.median([float(q["noise_db"]) for q in v])) for k, v in group(table("pieces"), "recording").items()}; o = []
    for k, v in T.items():
        if len(v) >= PIECES and k in wx: o.append(dict(rec=k, dep=k[2:-16], place=place[k], tail=smear.middle(np.log([float(q["tail_ms"]) for q in v]) - POWER * np.log([float(q["ms"]) / 200 for q in v])), click=smear.middle(np.log([float(q["click_ms"]) for q in v])), noise=noise[k], wind=float(wx[k]["wind"]), height=float(wx[k]["height"])))
    n = Counter(x["dep"] for x in o); return [x for x in o if n[x["dep"]] > 1]


def waves(marks, clean, place):
    o = tails_and_wind(clean, place); a = lambda k, q=None: np.array([x[k] for x in (o if q is None else q)]); g = np.unique(a("dep"), return_inverse=True)[1]; rng = np.random.default_rng(25)
    def lot(x, y):
        p, q = centred(rankdata(x), g), centred(rankdata(y), g); s = np.zeros(LOTS)
        for k in range(g.max() + 1): i = np.flatnonzero(g == k); s += rng.permuted(np.tile(q[i], (LOTS, 1)), axis=1) @ p[i]
        return s / np.sqrt((p * p).sum() * (q * q).sum())
    def line(k, v): r = tie(a(k), a(v), g); return r, (1 + np.sum(lot(a(k), a(v)) >= r)) / (1 + LOTS)
    r, p = line("tail", "wind"); b = drawn(o, lambda i: tie(a("tail")[i], a("wind")[i], g[i])); ok = p <= .01; part = left(a("tail"), a("wind"), a("noise"), g)
    print(f"\n4 WAVES: the tail of the surface echo against the wind of the same hour (ERA5), compared within a recorder\n   {len(o)} recordings of {g.max() + 1} recorders, wind {a('wind').min():.1f} to {a('wind').max():.1f} m/s: rank {r:+.2f} ({b[1]:+.2f} to {b[2]:+.2f}), chance {p:.5f}\n   beside: height of the waves {line('tail', 'height')[0]:+.2f}; noise in place of the tail {line('noise', 'wind')[0]:+.2f}; tail and wind with the noise taken out {part:+.2f}; the click itself in place of the echo {line('click', 'wind')[0]:+.2f}\n   VERDICT 4: {'the echo tells the wind' if ok else 'not shown'} (asked: chance .01 or less)")
    for p in marks:
        q = [x for x in o if x["place"] == p]; v = tie(a("tail", q), a("wind", q), np.unique(a("dep", q), return_inverse=True)[1]) if len(q) > 3 else np.nan; marks[p]["waves"] = mark(v >= .25, len(q) >= 2 * FEWEST); print(f"   {p:12s} {len(q):3d} recordings of {len({x['dep'] for x in q})} recorders, rank {v:+.2f}: {marks[p]['waves']}")
    return ok


# ---------------------------------------------------------------- 5 two numbers of the ground

def whales(f): return [r for r in csv.DictReader(open(f)) if not r["no"]]


def beside_it(R, out):
    """What is taken out of the numbers: the angle as in T-3821, and out."""
    s = np.sin(np.radians([float(r["angle"]) for r in R])); return np.stack([np.ones(len(R)), s, s ** 2] + [np.array([float(r[k]) for r in R]) for k in out], 1)


def recordings(R, out=()):
    """place and hydrophone -> both numbers of each recording, the middle of its whales. The curve of the whales of T-3987 is taken out of all, so nothing is fitted to the new whales."""
    A = whales(KNOWN); M, N = beside_it(A, out), beside_it(R, out); o = defaultdict(lambda: defaultdict(list))
    Y = [np.array([float(r[k]) for r in R]) - (N - M.mean(0)) @ np.linalg.lstsq(M, np.array([float(r[k]) for r in A]), rcond=None)[0] for k in ("all_db", "stretch")]
    for i, r in enumerate(R): o[r["place"], r["hydrophone"]][r["recording"]].append((Y[0][i], Y[1][i]))
    return {u: np.array([np.median(v, 0) for _, v in sorted(q.items())]) for u, q in sorted(o.items())}


def units(R, out=()): return {u: (len(v), *np.median(v, 0)) for u, v in recordings(R, out).items()}


def ground(marks, new):
    A, B = units(whales(KNOWN)), units(whales(new)); K = sorted(u for u in A if u in B and A[u][0] >= UNIT and B[u][0] >= UNIT); print(f"\n5 TWO NUMBERS OF THE GROUND: a hydrophone's numbers in T-3987 against its new ones, {UNIT} recordings or more in both"); ok = {}; g = np.random.default_rng(5)
    for i, name in ((1, "what comes back, dB"), (2, "stretch")):
        a, b = (np.array([q[u][i] for u in K]) for q in (A, B)); r = tie(a, b, np.zeros(len(K), int)) if len(K) > 3 else np.nan; p = (1 + sum(tie(a, g.permutation(b), np.zeros(len(K), int)) >= r - 1e-12 for _ in range(20000))) / 20001 if len(K) > 3 else 1.; ok[name] = p <= .025; print(f"   {name:20s} {len(K)} hydrophones, rank {r:+.2f}, chance {p:.4f}; middle difference {np.median(np.abs(a - b)) if K else np.nan:.2g}")
    P, Q = (units(whales(f), ("noise_db", "loud")) for f in (KNOWN, new)); len(K) > 3 and print("   beside: noise and loudness taken out, too: " + ", ".join(f"{name} {tie(*(np.array([q[u][i] for u in K]) for q in (P, Q)), np.zeros(len(K), int)):+.2f}" for i, name in ((1, "what comes back"), (2, "stretch"))))
    for u in sorted(set(A) | set(B)): x, y = A.get(u, (0, np.nan, np.nan)), B.get(u, (0, np.nan, np.nan)); print(f"      {u[0]:12s} {u[1]:4s} known {x[0]:2d} recordings {x[1]:6.1f} dB {x[2]:.2f}   new {y[0]:2d} recordings {y[1]:6.1f} dB {y[2]:.2f}{'' if u in K else '   (too few)'}")
    print(f"   VERDICT 5: {', '.join(f'{k}: ' + ('a hydrophone keeps it' if v else 'undecided' if len(K) < FEWEST else 'not shown') for k, v in ok.items())} (asked: chance .025 or less for each)")
    good = [u for u in sorted(A) if A[u][0] >= UNIT]; far = {i: np.median([abs(A[u][i] - A[v][i]) for u in good for v in good if u < v and u[0] != v[0] and u[1] != v[1]]) for i in (1, 2)}; print(f"   Two hydrophones with nothing in common differ in T-3987 by {far[1]:.1f} dB and {far[2]:.2f} (middle of all such pairs)")
    for p in marks: n = sum(B[u][0] for u in B if u[0] == p); k = [u for u in K if u[0] == p]; d = {i: np.median([abs(A[u][i] - B[u][i]) for u in k]) if k else np.nan for i in (1, 2)}; marks[p]["two numbers"] = mark(all(d[i] < far[i] for i in d), bool(k)); print(f"   {p:12s} {n:3d} recordings with numbers, {len(k)} hydrophones in the comparison" + (f", old and new differ by {d[1]:.1f} dB and {d[2]:.2f}" if k else "") + f": {marks[p]['two numbers']}")
    return ok


if LOT:
    R = [r for r in table("recordings") if not r["error"]]; G = group(table("lines"), "recording"); print("Recordings drawn by lot: lines, lines with time turned round, clean recordings")
    for p in [p for p in ORDER if p in {r["place"] for r in R}] + ["all"]: q = [[sum(x["sense"] == s for x in G[r["recording"]]) for s in ("1", "-1")] for r in R if p in ("all", r["place"])]; print(f"   {p:12s} {len(q):3d} recordings: {sum(a for a, _ in q):5d} {sum(b for _, b in q):5d}   clean {sum(a >= LINES and b <= TURNED * a for a, b in q):2d}   " + " ".join(f"{a}/{b}" for a, b in (q if p != "all" else [])))
elif __name__ == "__main__":
    R = [r for r in table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; marks = {p: {} for p in ORDER if p in set(place.values()) | {r["place"] for r in table("stretches")}}; print(f"{len(R)} recordings, {sum(float(r['seconds']) for r in R) / 3600:.0f} hours; {len(table('stretches'))} stretches of four minutes with calls\n")
    clean, one = find(R, table("lines"), marks); two = take_out(marks, clean, place); three = distance(marks, clean, place); four = waves(marks, clean, place); five = ground(marks, sys.argv[2])
    print("\nTHE TABLE\n" + f"{'':12s} " + " ".join(f"{k:12s}" for k in ("find", "take out", "distance", "waves", "two numbers"))); [print(f"{p:12s} " + " ".join(f"{m.get(k, 'too little'):12s}" for k in ("find", "take out", "distance", "waves", "two numbers"))) for p, m in marks.items()]
