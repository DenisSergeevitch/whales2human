#!/usr/bin/env python3
"""The count of plan.md: one microphone against four. One verdict for each step, and every place by itself.

    python3 count_four.py FOLDER                FOLDER: the tables of read_four.py and weather.csv

Every range is drawn by days of a recorder, 10,000 times, because recordings of one day hold the same whales.
"""
import csv, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata

LINES, TURNED, HALF = 5, .2, 3                                    # lines in a clean recording; lines turned round for each of them; lines that a half needs to vouch for the other half
FALSE, FALSE_HIGH, TRUE, TRUE_LOW, WRONG = .10, .15, .60, .50, .15          # step 1
GONE, GONE_LOW, LATE, LOST, LOST_HIGH, LOUD, FAINT = .80, .70, .30, .03, .05, .95, .90          # step 2
NEAR = (2 / 3, 3 / 2)                                             # step 3: the middle of one microphone over four
TAILS, POWER, CHANCE = 5, .51, .01                                # step 4
SAME, HEARD = .95, .90                                            # all four cleaned
ASKED = ("BLE", "SAV", "WIL")                                     # the places whose recorders stand deep enough for whales far below the surface
WAYS = ("locked", "faint", "new", "late")
RUNS, LOTS = 10000, 100000


def table(folder, name): return list(csv.DictReader(open(pathlib.Path(folder) / f"{name}.csv")))
def group(R, key): o = defaultdict(list); [o[key(r)].append(r) for r in R]; return o
def rec(r): return r["recorder"], r["stamp"]
def day(r): return r["recorder"], r["stamp"][:8]
def place(r): return r["recorder"][:3]


def share(R, hit, cases, runs=RUNS):
    """hit(r) of cases(r), summed. -> share, its range over days, hits, cases, recordings, days"""
    G = list(group(R, day).values()); a = np.array([[sum(hit(r) for r in g), sum(cases(r) for r in g)] for g in G], float).reshape(-1, 2)
    if not len(a) or not a[:, 1].sum(): return np.nan, np.nan, np.nan, 0, 0, len(R), len(a)
    i = np.random.default_rng(0).integers(0, len(a), (runs, len(a))); s = a[i].sum(1); return a[:, 0].sum() / a[:, 1].sum(), *np.nanquantile(s[:, 0] / np.maximum(s[:, 1], 1e-9), (.025, .975)), int(a[:, 0].sum()), int(a[:, 1].sum()), len({rec(r) for r in R}), len(a)


def say(s): return f"{s[3]} of {s[4]} = {100 * s[0]:.1f} of 100 ({100 * s[1]:.1f} to {100 * s[2]:.1f}), {s[5]} recordings, {s[6]} days"
def ok(*q): return "yes" if all(q) else "no"
def of(name): return lambda r: float(r[name])


def middle(a): a = np.sort(a); k = len(a) // 5; return float(np.mean(a[k:len(a) - k]))
def within(v, g): r = np.zeros(len(v)); [r.__setitem__(g == x, rankdata(v[g == x]) / ((g == x).sum() + 1) - .5) for x in np.unique(g)]; return r
def tie(x, y, g): a, b = within(x, g), within(y, g); return float((a * b).sum() / max(np.sqrt((a * a).sum() * (b * b).sum()), 1e-12))


class Tables:
    def __init__(s, folder):
        s.recordings = [r for r in table(folder, "recordings") if not r["error"]]; s.clean = {rec(r) for r in s.recordings if int(r["lines_twice"]) >= LINES and int(r["turned_twice"]) <= TURNED * int(r["lines_twice"])}
        s.lines, s.back, s.minutes, s.tails, s.cleaned, s.four = (table(folder, k) for k in ("lines", "back", "minutes", "tails", "cleaned", "all_four")); s.length = {rec(r): float(r["seconds"]) for r in s.recordings}; s.weather = {r["call"]: r for r in table(folder, "weather")} if (pathlib.Path(folder) / "weather.csv").exists() else {}


def halves(d, look):
    """Lines and lines turned round in each half of a recording that the other half vouches for."""
    n = defaultdict(lambda: np.zeros((2, 2), int))
    for k, R in enumerate((d.lines, d.back)):
        for r in R:
            if r["look"] == look: n[rec(r)][int(float(r["mid"]) >= d.length[rec(r)] / 2), k] += 1
    return [dict(recorder=q[0], stamp=q[1], lines=int(v[i, 0]), turned=int(v[i, 1])) for q, v in sorted(n.items()) for i in (0, 1) if v[1 - i, 0] >= HALF and v[1 - i, 1] <= TURNED * v[1 - i, 0]]


def true_lines(d, look="2", late=False):
    k = "answer_late" if late else "answer"; return [dict(r, yes=int(r[k] == "1")) for r in d.lines if r["look"] == look and rec(r) in d.clean and r[k] != "-1"]


def distances(d):
    """Each whale of a clean recording once: the middle of its minutes by one microphone and by four, km"""
    o = []
    for (R, s, w), v in sorted(group([r for r in d.minutes if rec(r) in d.clean and r["alone"] and float(r["alone"]) > 0], lambda r: (*rec(r), r["whale"])).items()): o.append(dict(recorder=R, stamp=s, alone=np.median([float(r["alone"]) for r in v]) / 1e3, four=np.median([float(r["range"]) for r in v]) / 1e3, minutes=len(v)))
    return o


def far(W, runs=RUNS):
    """Rank tie within a recorder and the middle of one over four, each with its range over days"""
    G = list(group(W, day).values()); f = lambda V: (tie(np.array([r["alone"] for r in V]), np.array([r["four"] for r in V]), np.array([r["recorder"] for r in V])), float(np.median([r["alone"] / r["four"] for r in V]))); g = np.random.default_rng(0); D = np.array([f([r for i in g.integers(0, len(G), len(G)) for r in G[i]]) for _ in range(runs)]); a = f(W); return a[0], *np.quantile(D[:, 0], (.025, .975)), a[1], *np.quantile(D[:, 1], (.025, .975))


def sea(d, what):
    """-> days: recorder, tail, weather. A day's value is the mean of its recordings."""
    T = group([r for r in d.tails if rec(r) in d.clean and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25 and float(r["ms"]) >= 80], rec); o = defaultdict(list)
    for k, v in T.items():
        w = d.weather.get(f"{k[0]}_{k[1]}")
        if len(v) >= TAILS and w: o[k[0], k[1][:8]].append((middle([np.log(float(r["tail_ms"])) - POWER * np.log(float(r["ms"]) / 200) for r in v]), float(w[what])))
    o = {k: np.mean(v, 0) for k, v in sorted(o.items())}; n = defaultdict(int)
    for k in o: n[k[0]] += 1
    return [(k[0], *v) for k, v in o.items() if n[k[0]] > 1]


def waves(D, lots=LOTS):
    g = np.array([q[0] for q in D]); a, b = np.array([q[1:] for q in D], float).T; r = tie(a, b, g); a, b = within(a, g), within(b, g); R = np.random.default_rng(1); s = np.zeros(lots); K = [np.flatnonzero(g == x) for x in np.unique(g)]
    for k in K: s += np.array([R.permutation(b[k]) @ a[k] for _ in range(lots)])
    return r, (1 + int((s >= (a * b).sum() - 1e-12).sum())) / (1 + lots)


def main(folder):
    d = Tables(folder); C = [r for r in d.recordings if rec(r) in d.clean]; places = sorted({place(r) for r in d.recordings}); inside = lambda R, p: [r for r in R if place(r) == p]; votes = {}
    print(f"{len(d.recordings)} recordings, {len(C)} clean: " + ", ".join(f"{p} {len(inside(C, p))} of {len(inside(d.recordings, p))}" for p in places))
    print("\n1 FIND"); H = halves(d, "2"); a = share(H, of("turned"), of("lines")); T = [r for r in true_lines(d) if place(r) in ASKED]; b = share(T, of("yes"), lambda r: 1); c = share([r for r in true_lines(d, late=True) if place(r) in ASKED], of("yes"), lambda r: 1)
    votes["1 find"] = ok(a[0] <= FALSE, a[2] <= FALSE_HIGH, b[0] >= TRUE, b[1] >= TRUE_LOW, c[0] <= WRONG)
    print("false, time turned round:", say(a)); print("  one look only:", say(share(halves(d, "1"), of("turned"), of("lines")))); print("true, straight above their click, Blake, Savannah, Wilmington:", say(b)); print("  at a delay 100 ms longer:", say(c)); print("  one look only:", say(share([r for r in true_lines(d, "1") if place(r) in ASKED], of("yes"), lambda r: 1)))
    for p in places: print(f"  {p}: false {say(share(inside(H, p), of('turned'), of('lines')))} | true {say(share(inside(true_lines(d), p), of('yes'), lambda r: 1))} | 100 ms longer {say(share(inside(true_lines(d, late=True), p), of('yes'), lambda r: 1))}")
    M = [r for r in d.minutes if float(r["ms"]) >= 26]; print("whale-minutes that four microphones know, found by one:", say(share(M, of("found_twice"), lambda r: 1)), "| one look", say(share(M, of("found"), lambda r: 1)))
    for lo, hi in ((1, 1), (2, 3), (4, 6), (7, 99)): print(f"  {lo} to {hi} whales at once:", say(share([r for r in M if lo <= int(r["whales"]) <= hi], of("found_twice"), lambda r: 1)))
    print("\n2 TAKE OUT"); Q = d.cleaned; S = {(k, w): share(Q, of(f"{k}_{w}"), of(k)) for k in ("lines", "echoes", "echoes_on", "straight", "others") for w in WAYS}; L = {k: share(Q, of(k + "_stay"), of(k)) for k in ("loud_in", "loud_any", "faint_in", "faint_any")}
    for k, n in (("lines", "lines gone"), ("echoes", "echoes off the list (four microphones say echo)"), ("echoes_on", "  those on a line that one microphone found"), ("straight", "straight clicks lost"), ("others", "clicks that the judge does not know, lost")):
        for w in WAYS: print(f"{n}, {w}:", say(S[k, w]))
    more = share(Q, lambda r: float(r["echoes_new"]) - float(r["echoes_faint"]), of("echoes")); print("echoes, new less faint:", say(more))
    for k, v in L.items(): print("strange clicks laid in,", k.replace("_", " ") + ", still listed:", say(v))
    votes["2 take out"] = ok(S["lines", "new"][0] >= GONE, S["lines", "new"][1] >= GONE_LOW, S["lines", "late"][0] <= LATE, more[1] > 0, S["straight", "new"][0] <= LOST, S["straight", "new"][2] <= LOST_HIGH, L["loud_in"][0] >= LOUD, L["faint_in"][0] >= FAINT)
    for p in places: V = inside(Q, p); print(f"  {p}: lines {say(share(V, of('lines_new'), of('lines')))} | echoes {say(share(V, of('echoes_new'), of('echoes')))} | straight lost {say(share(V, of('straight_new'), of('straight')))}")
    print("\n3 DISTANCE"); W = [r for r in distances(d) if place(r) in ASKED]; e = far(W); votes["3 distance"] = ok(e[1] > 0, NEAR[0] <= e[3] <= NEAR[1]); print(f"one microphone against four, {len(W)} whales of {len({rec(r) for r in W})} recordings, {len({day(r) for r in W})} days: rank tie {e[0]:+.2f} ({e[1]:+.2f} to {e[2]:+.2f}), middle of one over four {e[3]:.2f} ({e[4]:.2f} to {e[5]:.2f}); within a factor of 1.5: {100 * np.mean([2 / 3 <= r['alone'] / r['four'] <= 1.5 for r in W]):.0f} of 100")
    for p in places:
        V = inside(distances(d), p)
        if len(V) >= 5: print(f"  {p}: {len(V)} whales, {tie(np.array([r['alone'] for r in V]), np.array([r['four'] for r in V]), np.array([r['recorder'] for r in V])):+.2f}, {np.median([r['alone'] / r['four'] for r in V]):.2f}")
    print("\n4 WAVES")
    if d.weather:
        for k in ("height", "wind"):
            D = sea(d, k); r, p = waves(D); print(f"tail against {k}: {r:+.2f}, chance {p:.5f}, {len(D)} days: " + ", ".join(f"{x} {sum(q[0] == x for q in D)}" for x in sorted({q[0] for q in D}))); votes.setdefault("4 waves", ok(r > 0, p <= CHANCE))
        for x in sorted({q[0] for q in sea(d, "height")}): V = [q for q in sea(d, "height") if q[0] != x]; print(f"  without {x}: {waves(V, 10000)[0]:+.2f}, chance {waves(V, 10000)[1]:.4f}") if len(V) > 3 else None
    print("\nALL FOUR CLEANED"); F = d.four; a, b = share(F, of("within_1"), of("straight_after")), share(F, of("straight_after"), of("straight")); votes["all four"] = ok(a[0] >= SAME, b[0] >= HEARD); print("clicks that come from the same direction (1 degree):", say(a)); print("  within 3 degrees:", say(share(F, of("within_3"), of("straight_after")))); print("straight clicks still heard:", say(b)); print("echoes still heard:", say(share(F, of("echoes_after"), of("echoes")))); print("whales followed before and after:", sum(int(r["whales"]) for r in F), sum(int(r["whales_after"]) for r in F))
    print("\n5 GROUND cannot be read here (plan)\n\nVERDICTS"); [print(f"{k}: {v}") for k, v in votes.items()]


if __name__ == "__main__": main(sys.argv[1])
