#!/usr/bin/env python3
"""Votes and verdicts of plan.md from calls.csv, looks.csv, ways.csv, hearing.csv, leaving.csv and around.csv. Needs scipy.

    python3 score.py --count [calls.csv]    how many encounters can vote, nothing about echoes
    python3 score.py                        the count
"""
import csv, pathlib, sys
import numpy as np
from scipy.stats import beta, fisher_exact

HERE = pathlib.Path(__file__).parent
CLEAN, OPEN, RISE, OVER = -24., .50, 5., 4.
APART, LOOKS = 6 * 3600., 3
BAR = 2 / 3
FROM, TO = -240., 120.                                         # s: a whale that leaves the surface from 4 min before to 2 min after the call counts
SHIFTS = [360. * k for k in range(-9, 10)]                      # s: the same window at other times, for the third count
PLACES = {r["deployment"]: r for r in csv.DictReader(open(HERE / "deployments.csv"))} | {"dep01_s6": dict(place="S6", depth_m=685, dives_seen=.66)}       # the last one is the practice recorder
DEPTH, DIVES = [{d: float(r[k]) for d, r in PLACES.items()} for k in ("depth_m", "dives_seen")]
TEXT = ("deployment", "file", "kind", "gaps")


def load(path):
    R = [{k: v if k in TEXT else float(v) if v not in ("", "None") else None for k, v in r.items()} for r in csv.DictReader(open(path))]
    return sorted(R, key=lambda r: (r["deployment"], r["clock"]))


def key(r): return f"{r['file']}@{r['start']:.4f}"


def strong(r, k="loud"): return r[k] >= max(4, .8 * r["clicks"] - 1e-9)


def readable(r, clean=CLEAN): return r["clutter"] is not None and r["clutter"] <= clean and (r["open"] >= OPEN or strong(r))


def heard(r): return strong(r) or (r["ms"] is not None and r["rise"] >= RISE and r["db"] >= r["clutter"] + OVER)


def delay(r): return r["loud_ms"] if strong(r) else r["ms"]


def fooled(r): return strong(r, "loud_back") or (r["back_ms"] is not None and r["back_rise"] >= RISE and r["back_db"] >= r["top"] + OVER)


def encounters(R):
    """Number them: calls of any kind less than 6 h apart at one recorder."""
    n, last = -1, None
    for r in R:
        if last is None or last["deployment"] != r["deployment"] or r["clock"] - last["clock"] >= APART: n += 1
        r["encounter"] = n; last = r
    return R


def ballots(R, clean=CLEAN, looks=LOOKS):
    """For each encounter and kind the cleanest readable calls, the cleanest first."""
    B = {}
    for r in R:
        if readable(r, clean): B.setdefault((r["encounter"], r["kind"]), []).append(r)
    return {k: sorted(v, key=lambda r: (r["clutter"], r["clock"]))[:looks] for k, v in B.items()}


def votes(R, eye=None, **a):
    """The cleanest call of each kind in each encounter that the blind look took for a call."""
    V = {}
    for k, C in ballots(R, **a).items():
        for r in C:
            if eye is None or eye.get(key(r)) == "call": V[k] = r; break
    return V


def limits(k, n): return (beta.ppf(.025, k, n - k + 1) if k else 0., beta.ppf(.975, k + 1, n - k) if k < n else 1.) if n else (0., 1.)


def compare(name, V, f):
    (a, n), (b, m) = [(sum(bool(f(r)) for (e, k), r in V.items() if k == q), sum(k == q for e, k in V)) for q in ("fast", "slower")]; p = fisher_exact([[a, n - a], [b, m - b]], "greater")[1] if n and m else 1.
    print(f"{name}: fast {a} of {n} ({limits(a, n)[0]:.0%} to {limits(a, n)[1]:.0%}), slower {b} of {m} ({limits(b, m)[0]:.0%} to {limits(b, m)[1]:.0%}), p = {p:.2g} that fast is not higher"); return a, n, b, m, p


def every(name, C, f, draws=4000):
    """Every call counted. Limits from drawing whole encounters."""
    o = []
    for q in ("fast", "slower"):
        E = {}
        for r in C:
            if r["kind"] == q: v = E.setdefault(r["encounter"], [0, 0]); v[0] += bool(f(r)); v[1] += 1
        a = np.array(list(E.values())) if E else np.zeros((1, 2)); d = a[np.random.default_rng(1).integers(0, len(a), (draws, len(a)))].sum(1); s = d[:, 0] / np.maximum(1, d[:, 1]); o.append(f"{q} {a[:, 0].sum():.0f} of {a[:, 1].sum():.0f} in {len(E)} encounters ({np.quantile(s, .025):.0%} to {np.quantile(s, .975):.0%})")
    print(f"{name}: " + ", ".join(o))


def verdict(V, way, seen):
    """seen: share of Dominica-like dives that this test would notice, for each fast vote."""
    W = lambda r: way.get(key(r), "cannot tell") if heard(r) else "near"
    a, n, b, m, p = compare("goes down for sure", V, lambda r: W(r) == "down"); c = compare("goes down, or deep with its way unknown", V, lambda r: W(r) in ("down", "cannot tell"))[0]
    told = [W(r) for (e, k), r in V.items() if k == "fast" and W(r) in ("down", "level", "up")]; most = limits(c, n)[1] / max(1e-9, sum(seen(r) for (e, k), r in V.items() if k == "fast") / max(1, n))
    print(f"deep fast callers whose way is known: {len(told)}, going down {told.count('down')}, level {told.count('level')}, up {told.count('up')}\nfast callers on the way down at most: {min(1., most):.0%} (bar {BAR:.0%}), when this test notices {limits(c, n)[1] / most:.0%} of them")
    return "carries over" if p <= .05 and told and told.count("down") >= BAR * len(told) else "does not carry over" if most < BAR else "undecided"


def leaves(at, shift=0.):
    """Does one of these moments, in s from the call, lie in the window from 4 min before to 2 min after it?"""
    return any(FROM + shift <= float(x) < TO + shift for x in at.split())


def second(V, rows, column):
    """Is it more often after a fast call that a whale leaves the surface? None if the eye has not looked yet."""
    X = {r["call"]: r.get(column) for r in rows}
    if None in X.values(): return None
    return compare(f"a whale leaves the surface, by {'the eye' if column == 'eye' else 'the program'}", V, lambda r: X[key(r)][:1] in "-0123456789" and leaves(X[key(r)]))[4] <= .05


def third(rows, column="at", near=len(SHIFTS)):
    """One window with the call and its copies at other times: in how many encounters does a whale leave in the one with the call, and by chance? Exact one-sided p."""
    P = np.ones(1); seen = n = 0; chance = 0.
    for r in rows:
        W = [(s, leaves(r[column], s)) for s, x in zip(SHIFTS, r["windows"]) if x == "1" and abs(s) <= near * 360.]
        if 0. not in dict(W) or len(W) < 2: continue
        p = np.mean([y for _, y in W]); P = np.convolve(P, [1 - p, p]); seen += dict(W)[0.]; n += 1; chance += p
    return seen, n, chance, float(P[seen:].sum())


def hearing(path):
    """Share of hunting whales whose echo is heard, less the share fooled with time turned round: at each place with 50 or more, else at all places together."""
    H = {}
    for r in csv.DictReader(open(path)): h = H.setdefault(r["place"], [0, 0]); h[0] += int(r["heard"]) - int(r["fooled"]); h[1] += int(r["readable"])
    a, n = map(sum, zip(*H.values())); return lambda d: H[PLACES[d]["place"]][0] / H[PLACES[d]["place"]][1] if H.get(PLACES[d]["place"], [0, 0])[1] >= 50 else a / n


def notice(path):
    """For one call: the share of dives like those off Dominica that we would see if every such caller dived. Echoes heard from hunting whales, times the dives that fall into our window, times the share of the window that the clicks around the call leave open."""
    share = hearing(path); return lambda r: share(r["deployment"]) * DIVES[r["deployment"]] * r["open"]


if __name__ == "__main__":
    path = next((a for a in sys.argv[1:] if not a.startswith("-")), HERE / "calls.csv"); R = encounters(load(path))
    if "--count" in sys.argv:
        B = ballots(R); print(len(R), "calls,", sum(readable(r) for r in R), "readable, in", len({r["encounter"] for r in R}), "encounters. Can vote:", {q: sum(k[1] == q for k in B) for q in ("fast", "slower")}); sys.exit()
    J = list(csv.DictReader(open(HERE / "looks.csv"))); eye, saw = {r["call"]: r["eye"] for r in J}, {r["call"]: r["echo"] for r in J}; way = {r["call"]: r["way"] for r in csv.DictReader(open(HERE / "ways.csv"))}
    seen = notice(HERE / "hearing.csv"); V = votes(R, eye)
    print(len(R), "calls,", sum(readable(r) for r in R), "readable, in", len({r["encounter"] for r in R}), "encounters\n"); one = verdict(V, way, seen); print("by the program:", one, "\n")
    print("with the eye's reading of the echoes"); by_eye = {k: dict(r, loud=0., ms=delay(r) or 0., rise=99. if saw[key(r)] == "echo" else -99., db=99.) for k, r in V.items()}; two = verdict(by_eye, way, seen); print("by the eye:", two, "\n\nonly calls that the first look heard itself, each with the same chance wherever it is made"); three = verdict(votes([r for r in R if r["looked"]], eye), way, seen); print("by these calls:", three, "\n\nsecond count"); final = one if one == two else "undecided"
    if final == "does not carry over" and three != final: final = "undecided"
    L = list(csv.DictReader(open(HERE / "leaving.csv"))); again = [second(V, L, "at"), second(V, L, "eye")]
    if final == "does not carry over" and any(again): final = "undecided"
    print("\nVERDICT on fast calls and diving:", final, "\n\nthird count"); T = list(csv.DictReader(open(HERE / "around.csv"))); held = []
    for name, near in (("all windows of two hours", 9), ("the windows up to 20 minutes away", 3)): x, n, chance, p = third(T, near=near); held.append(p <= .05); print(f"{name}: a whale leaves the surface around the call in {x} of {n} encounters, {chance:.1f} by chance, p = {p:.2g}")
    print("\nVERDICT on calls and leaving the surface:", "held" if all(held) else "not held", "\n\nWithout a vote")
    for name, rows, col in (("a fast call", [r for r in T if r["kind"] == "fast"], "at"), ("a slower call", [r for r in T if r["kind"] == "slower"], "at"), ("whales that reach the surface", T, "reach"), ("time turned round", T, "turned")): x, n, chance, p = third(rows, col); print(f"third count, {name}: {x} of {n}, {chance:.1f} by chance, p = {p:.2g}")
    for kind in ("fast", "slower"): X = [[float(x) for x in r["at"].split()] for r in T if r["kind"] == kind and r["windows"][9] == "1"]; print(f"{kind}, {len(X)} encounters: a whale leaves in the four minutes before the call in {sum(any(FROM <= x < 0 for x in y) for y in X)}, in the two minutes after it in {sum(any(0 <= x < TO for x in y) for y in X)}")
    print("by window, minutes from the call to its middle:", " ".join(f"{s / 60 - 1:.0f}:{sum(r['windows'][i] == '1' and leaves(r['at'], s) for r in T)}/{sum(r['windows'][i] == '1' for r in T)}" for i, s in enumerate(SHIFTS)))
    D = [float(x) for r in T if r["windows"][9] == "1" for x in r["at"].split()]; print("whales that leave, by the two minutes that begin so many minutes from the call:", " ".join(f"{a}:{sum(60 * a <= x < 60 * a + 120 for x in D)}" for a in range(-20, 20, 2)))
    deep = lambda r: heard(r); compare("deep, whichever way", V, deep); compare("without the look: deep", votes(R), deep); compare("cleaner calls only (-27 dB): deep", votes(R, eye, clean=-27.), deep)
    compare("a later echo counts as well", V, lambda r: heard(r) or (None not in (r["late_ms"], r["late_clutter"]) and r["late_rise"] >= RISE and r["late_db"] >= r["late_clutter"] + OVER)); compare("time turned round", V, fooled)
    like = lambda r: r["kind"] == "slower" or (r["clicks"] == 5 and r["first4"] >= 250 and max(g := [float(x) for x in r["gaps"].split()]) <= 1.6 * min(g)); compare("fast calls most like 5R1: deep", votes([r for r in R if like(r)], eye), deep)
    A = [r for r in R if readable(r) and eye.get(key(r), "call") == "call"]; W = lambda r: way.get(key(r), "cannot tell") if heard(r) else "no echo"
    five = lambda r: r["kind"] == "fast" and r["clicks"] == 5 and max(g := [float(x) for x in r["gaps"].split()]) <= 2.5 * min(g); compare("fast calls that are quick even fives (T-2597): going down for sure", votes([r for r in R if r["kind"] == "slower" or five(r)], eye), lambda r: W(r) == "down")
    for w in ("down", "level", "up", "cannot tell", "no echo"): C = [r for r in A if W(r) == w]; print(f"  callers {'whose way is unknown' if w == 'cannot tell' else 'without an echo' if w == 'no echo' else 'going ' + w if w != 'level' else 'at one depth'}: {sum(map(five, C))} of {len(C)} readable calls are quick even fives, {sum(r['kind'] == 'fast' for r in C)} start fast, {len({r['encounter'] for r in C})} encounters")
    for name, C in (("every readable call", A), ("only calls that lie in the pieces of the first look", [r for r in A if r["looked"]])):
        every(name + ": deep", C, deep); every(name + ": going down for sure", C, lambda r: W(r) == "down"); every(name + ": deep and going up", C, lambda r: W(r) == "up"); every(name + ": deep and level", C, lambda r: W(r) == "level")
    for name, f in (("place", lambda r: PLACES[r["deployment"]]["place"]), ("season", lambda r: r["deployment"][:5])):
        for x in sorted({f(r) for r in V.values()}): compare(f"  {name} {x}: deep", {k: r for k, r in V.items() if f(r) == x}, deep)
