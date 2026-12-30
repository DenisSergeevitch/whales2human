#!/usr/bin/env python3
"""The count of plan.md: version 3 of the echo tools against the mended version 4 (vote) and against version 4 (beside), on the same recordings.

    python3 count_here.py LIST FOLDER        LIST: test.csv. FOLDER/mended and FOLDER/four: the tables of read_both.py; FOLDER/mended/weather.csv

Every range is drawn by weeks of a recorder, 10,000 times: a whale may stay some days, and a week of a recorder holds the same whales, the same sea, the same noise. 95 of 100 draws lie in it.
"""
import csv, datetime as dt, gzip, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata

SURE, BEAT, SHARE, FALSE, LOST, MORE, CHANCE = .15, .5, 50., 10., 3., 1., .01      # a line is confirmed (louder_too.py); share; of 100, but for the first two and the last
RUNS, LOTS, TAILS = 10000, 100000, 3


def table(f): f = pathlib.Path(f); return list(csv.DictReader(gzip.open(f, "rt") if f.name.endswith(".gz") else open(f))) if f.exists() else []
def group(R, key): o = defaultdict(list); [o[key(r)].append(r) for r in R]; return o
def parts(r): s, d, t = r["recording"].rsplit("_", 2); return s, d
def week(r): s, d = parts(r); return s, dt.datetime.strptime(d, "%Y%m%d").strftime("%G-%V")
def number(x): return float(x) if x not in ("", None) else np.nan
ALSO = [True]                       # does "twice" count, too?
def sure(r, k="follow"): return number(r[k]) >= SURE and not (ALSO[0] and number(r[dict(follow="twice", wrong="wrong_twice")[k]]) > BEAT)


class Units:
    """Sums over weeks of a recorder, and draws of these weeks. K: all weeks that count, also those without a case."""
    def __init__(s, K, *F):
        i = {k: n for n, k in enumerate(K)}; s.a = np.zeros((len(K), len(F)))
        for j, (R, f) in enumerate(F):
            for r in R: s.a[i[week(r)], j] += f(r)
        s.all = s.a.sum(0); s.draws = (np.random.default_rng(0).multinomial(len(K), np.full(len(K), 1 / len(K)), RUNS) @ s.a).T
    def get(s, f): return (float(f(s.all)), *map(float, np.nanquantile(f(s.draws), (.025, .975))))


def of(i, j): return lambda x: 100 * x[i] / np.maximum(x[j], 1e-9)
def say(q, sign=False): f = "+.1f" if sign else ".1f"; return f"{q[0]:{f}} ({q[1]:{f}} to {q[2]:{f}})"
def yes(*q): return "yes" if all(q) else "no"
def halves(R, k="follow"): return [dict(recording=a, mid=b) for a, b in {(r["recording"], r["mid"]) for r in R if sure(r, k)}]
def one(r): return 1.


def equal(L, K):
    """Both at the same reliability: the limit of the new one is raised until as large a share of its lines is confirmed as of the old one's. Then: half-minutes with a confirmed line. The limit stands only at the end of a group of lines with one score. Chosen anew in every draw."""
    i = {k: n for n, k in enumerate(K)}; o = sorted((r for r in L if r["finder"] == "new"), key=lambda r: -float(r["score"])); S = np.array([float(r["score"]) for r in o]); y = np.array([sure(r) for r in o], float); u = np.array([i[week(r)] for r in o]); ends = np.append(S[1:] != S[:-1], True)
    first = np.zeros(len(o)); seen = set()
    for n, r in enumerate(o):
        k = (r["recording"], r["mid"])
        if y[n] and k not in seen: seen.add(k); first[n] = 1                                  # the first confirmed line of its half-minute: with it the half-minute is found
    A = Units(K, ([r for r in L if r["finder"] == "old"], sure), ([r for r in L if r["finder"] == "old"], one), (halves([r for r in L if r["finder"] == "old"]), one)).a
    def two(n):
        a = n @ A; w = n[u]; c, m, f = np.cumsum(w * y), np.cumsum(w), np.cumsum(w * first); ok = ends & (m >= 20) & (c >= a[0] / max(a[1], 1e-9) * m - 1e-9); k = np.flatnonzero(ok); return a[2], f[k[-1]] if len(k) else 0., S[k[-1]] if len(k) else np.nan
    v = two(np.ones(len(K))); g = np.random.default_rng(0); D = [two(n) for n in g.multinomial(len(K), np.full(len(K), 1 / len(K)), 4000)]; d = lambda q: 100 * (q[1] / max(q[0], 1e-9) - 1); return v, (d(v), *map(float, np.quantile([d(q) for q in D], (.025, .975))))


def find(F, keep, vote):
    L, R = ([r for r in table(F / f"islands-{k}.csv.gz") if r["recording"] in keep] for k in ("said", "recordings")); R = [r for r in R if not r["error"]]; K = sorted({week(r) for r in R}); old, new = ([r for r in L if r["finder"] == f] for f in ("old", "new"))
    print(f"  {len(R)} recordings, {len(K)} weeks of a recorder")
    U = Units(K, *((halves(q, k), one) for q in (old, new) for k in ("follow", "wrong"))); net = U.get(lambda x: 100 * ((x[2] - x[3]) / np.maximum(x[0] - x[1], 1e-9) - 1))
    print(f"   half-minutes with a confirmed line: old {U.all[0]:.0f}, new {U.all[2]:.0f}; the same at a delay 73 ms later: old {U.all[1]:.0f}, new {U.all[3]:.0f}; more, less those: {say(net, True)} of 100")
    V = Units(K, *(q for R_ in (old, new) for q in ((R_, sure), (R_, one)))); a, b, d = V.get(of(0, 1)), V.get(of(2, 3)), V.get(lambda x: of(2, 3)(x) - of(0, 1)(x)); print(f"   lines confirmed: old {V.all[0]:.0f} of {V.all[1]:.0f} = {say(a)}, new {V.all[2]:.0f} of {V.all[3]:.0f} = {say(b)}, difference {say(d, True)}")
    W = Units(K, *((R, lambda r, k=k: number(r[k])) for k in ("lines_old", "shaken_old", "lines_new", "shaken_new"))); s = W.get(of(3, 2)); print(f"   all sounds shaken by up to 40 ms ({'the mended one' if vote else 'version 4: 20 ms'}): old {W.all[1]:.0f} of {W.all[0]:.0f}, new {W.all[3]:.0f} of {W.all[2]:.0f} = {say(s)}")
    n = Units(K, (R, lambda r: r["recording"] in {q["recording"] for q in old if sure(q)}), (R, lambda r: r["recording"] in {q["recording"] for q in new if sure(q)})).all; print(f"   recordings with a confirmed line: old {n[0]:.0f}, new {n[1]:.0f}")
    if len(old) < 20: print("   too few old lines for a look at the same reliability"); return "no"
    v, e = equal(L, K); print(f"   the new one made as reliable as the old one (limit {v[2]:.2f}): half-minutes with a confirmed line old {v[0]:.0f}, new {v[1]:.0f}, more: {say(e, True)} of 100")
    return yes(net[1] > 0, b[0] >= SHARE, s[0] <= FALSE, e[1] > 0)


def take_out(F, keep):
    R = [r for r in table(F / "islands-cleaned.csv.gz") if r["recording"] in keep]; print(f"  {len(R)} recordings with three lines or more, one piece of each")
    if not R: return "no"
    K = sorted({week(r) for r in R}); Q = {}
    def two(name, *k):
        s = lambda v: lambda r: sum(number(r[q + v]) for q in k); U = Units(K, (R, s("_old")), (R, s("_new")), (R, s(""))); a, b = U.get(of(0, 2)), U.get(of(1, 2)); d = U.get(lambda x: of(1, 2)(x) - of(0, 2)(x)); print(f"   {name:46s} of {U.all[2]:6.0f}: old {say(a)}, new {say(b)}, difference {say(d, True)}"); return a, b, d
    two("gone at a confirmed line, 18 dB or more", "line_18"); two("gone 40 ms later, 18 dB or more", "later_18"); two("gone at a line not confirmed, 18 dB or more", "doubt_18"); n = two("lost at no line, 18 dB or more", "neither_18"); two("all sounds of 10 to 18 dB", "faint_10", "faint_14")
    for a, x in (("in", "in the places of echoes"), ("any", "anywhere")):
        for b in ("loud", "faint"): two(f"strange {b} clicks laid {x}, lost", f"laid_{a}_{b}")
    U = Units(K, *((R, lambda r, k=k: number(r[k])) for q in ("line_18", "later_18") for k in (q + "_old", q + "_new", q))); net = U.get(lambda q: 100 * ((q[1] - q[0]) / np.maximum(q[2], 1e-9) - (q[4] - q[3]) / np.maximum(q[5], 1e-9))); print(f"   more gone at a confirmed line, less what is more gone 40 ms later: {say(net, True)}")
    return yes(net[1] > 0, n[1][0] <= LOST, n[2][2] <= MORE)


def alone(ms, H): z = min(430., .8 * H); t = 1.5 * ms; return (4 * H * z - t * t) / (2 * t) / 1e3
def distance(F, keep):
    D = {r["deployment"]: float(r["depth_m"]) - 20 for r in table(pathlib.Path(__file__).resolve().parent / "recorders.csv")}
    for f in ("old", "new"):
        d = np.array([1.53 * alone(float(r["ms"]), D[r["recording"][2:].rsplit("_", 2)[0]]) ** .48 for r in table(F / "islands-said.csv.gz") if r["recording"] in keep and r["finder"] == f and sure(r) and alone(float(r["ms"]), D[r["recording"][2:].rsplit("_", 2)[0]]) > 0])
        if len(d): print(f"   {f}: {len(d)} confirmed lines, distance {np.median(d):.1f} km in the middle, 80 of 100 between {np.quantile(d, .1):.1f} and {np.quantile(d, .9):.1f} km; {100 * np.mean(d > 3):.0f} of 100 over 3 km")


# ---------------------------------------------------------------- waves, as in count4.py of T-4607
def middle(a): a = np.sort(a); k = len(a) // 5; return float(np.mean(a[k:len(a) - k]))
def centred(x, g): x = np.asarray(x, float); o = np.zeros(len(x)); [o.__setitem__(g == k, rankdata(x[g == k]) / ((g == k).sum() + 1) - .5) for k in np.unique(g)]; return o
def tie(x, y, g): a, b = centred(x, g), centred(y, g); return float((a @ b) / max(np.sqrt((a @ a) * (b @ b)), 1e-12))
def lot(x, y, g):
    a, b = centred(x, g), centred(y, g); G = np.random.default_rng(1); s = np.zeros(LOTS)
    for k in np.unique(g): i = np.flatnonzero(g == k); s += G.permuted(np.tile(b[i], (LOTS, 1)), axis=1) @ a[i]
    return (1 + int((s >= a @ b - 1e-12).sum())) / (1 + LOTS)


def waves(F, keep):
    W = {r["call"]: r for r in table(F / "weather.csv")}
    if not W: print("   no weather yet"); return "no"
    good = {(r["recording"], r["finder"], r["mid"], r["ms"]) for r in table(F / "islands-said.csv.gz") if sure(r)}; out = "no"; T = [r for r in table(F / "islands-tails.csv.gz") if r["recording"] in keep and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25]
    for title, only in (("all lines", False), ("confirmed lines only", True)):
        for f in ("old", "new"):
            o = defaultdict(list)
            for k, v in group([r for r in T if r["finder"] == f and (not only or (k_ := (r["recording"], f, r["mid"], r["ms"])) in good)], lambda r: r["recording"]).items():
                if len(v) >= TAILS and k in W: h, p, u = (float(W[k][q]) for q in ("height", "period", "wind")); o[parts(v[0])].append((middle([np.log(float(r["tail_ms"])) - .51 * np.log(float(r["ms"]) / 200) for r in v]), h / p ** 2, h, u))
            n = defaultdict(int); [n.__setitem__(k[0], n[k[0]] + 1) for k in o]; D = {k: np.mean(v, 0) for k, v in sorted(o.items()) if n[k[0]] > 1}
            if len(D) < 5: print(f"   {title}, {f}: {len(D)} days, too few"); continue
            a, g = np.array(list(D.values())), np.array([k[0] for k in D]); q = lot(a[:, 0], a[:, 1], g); print(f"   {title}, {f}: {len(D)} days of {len(set(g))} recorders; steepness {tie(a[:, 0], a[:, 1], g):+.2f}, chance {q:.5f}; height {tie(a[:, 0], a[:, 2], g):+.2f}, chance {lot(a[:, 0], a[:, 2], g):.5f}; wind {tie(a[:, 0], a[:, 3], g):+.2f}")
            if f == "new" and not only: out = yes(q <= CHANCE)
    return out


def main(lst, folder):
    T = table(lst); name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); whales = {name(r) for r in T if r.get("kind", "whales") == "whales"}; quiet = {name(r) for r in T} - whales; votes = {}; M, V = pathlib.Path(folder) / "mended", pathlib.Path(folder) / "four"
    print("1 FIND, version 3 (old) against the mended version 4 (new)"); votes["1 find"] = find(M, whales, True); print(" version 3 (old) against version 4 as it was (new), no vote"); find(V, whales, False)
    if quiet: print(" the quiet recordings: old against the mended one, no vote"); find(M, quiet, True)
    ALSO[0] = False; print(" old against the mended one, a beat may be confirmed, too, no vote"); find(M, whales, True); ALSO[0] = True
    place = {name(r): r["place"] for r in T}
    for p in sorted(set(place.values())): print(f" {p}, old against the mended one"); find(M, {k for k in whales if place[k] == p}, True) if any(place[k] == p for k in whales) else None
    print("\n2 TAKE OUT, version 3 (old) against the mended version 4 (new)"); votes["2 take out"] = take_out(M, whales); print(" version 3 (old) against version 4 as it was (new), no vote"); take_out(V, whales)
    print("\n3 DISTANCE, no vote: nothing here can judge it"); distance(M, whales); print("\n4 WAVES, the tail of the echo against the steepness of the waves (ERA5), days of one recorder against each other"); votes["4 waves"] = waves(M, whales)
    print("\nVERDICTS"); [print(f"{k}: {v}") for k, v in votes.items()]


if __name__ == "__main__": main(*sys.argv[1:3])
