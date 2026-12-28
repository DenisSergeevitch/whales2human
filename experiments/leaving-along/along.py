"""When a tagged sperm whale calls as it comes up, does another whale leave the surface with it later? Rules: plan.md beside this file.

python3 -I along.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS            counts and power. Calls and joint departures are never set against each other
python3 -I along.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS --score    the planned test and its checks            needs numpy. No random numbers
"""
import csv, importlib.util, os, re, sys
from math import comb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sizing", os.path.join(HERE, "..", "photo-departures", "sizing.py"))    # T-2699: clocks, cameras, loading
s = importlib.util.module_from_spec(spec); sys.modules["sizing"] = s; spec.loader.exec_module(s)
ALONE = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC"}      # codes of a dive, T-2531
TAIL, ADULT = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF"), {"A", "AA", "AC", "CA"}
BAD = "sw133b"                                     # no caller labels, and its pressure record breaks at the surface (T-1710)
DEEP, TOGETHER, BOAT, BEFORE, AFTER = 200, 120, 1800, 600, 60


class World:
    def __init__(self, photographs, codas, dives, deployments):
        self.D, _ = s.load(photographs, codas, dives, deployments); D = self.D
        self.call = {(d, own): np.sort([c for c, f in D[d]["codas"] if f or not own]) for d in D for own in (True, False)}
        self.photo = {d: [] for d in D}; self.company = {d: [] for d in D}
        for d in D:
            D[d]["photo"] = []
        for r in s.sheet(photographs):
            if r["day"] in D:
                self.photo[r["day"]].append(r["s"]); named = r["whale"] not in ("", "0")
                if named and r["whale"] not in D[r["day"]]["wearer"]:
                    self.company[r["day"]].append(r["s"])
                if named and r["cls"] in ADULT and (r["part"] in ALONE or TAIL.search(r["part"])):
                    D[r["day"]]["photo"].append(r)
        lifts = {d: s.departures(D, d) for d in D}
        self.others = {d: [t for w, t in lifts[d] if w not in D[d]["wearer"]] for d in D}
        self.own = {d: [y for w, t in lifts[d] if w in D[d]["wearer"] for y in t] for d in D}
        rows = {}
        for r in csv.DictReader(open(dives)):
            t = "sw" + r["tag"].split("_")[1]
            if t in s.ZERO and t != BAD:
                rows.setdefault(t, []).append((s.ZERO[t] + float(r["start_s"]), s.ZERO[t] + float(r["end_s"]), float(r["max_depth_m"])))
        self.leave = []                            # departures of tagged whales: day, second, second at which the last of them had come up
        for d in sorted(D):
            G = []
            for x, up in sorted((a, max([e for _, e, _ in rows[t] if e <= a - AFTER], default=None)) for t in rows if s.day(t) == d for a, _, z in rows[t] if z >= DEEP and any(e <= a - AFTER for _, e, _ in rows[t])):
                if G and x - G[-1][0] <= TOGETHER:
                    G[-1][1] = max(G[-1][1], up)
                else:
                    G.append([x, up])
            self.leave += [(d, x, up) for x, up in G if any(a <= up - BEFORE and up + AFTER <= b for a, b in D[d]["span"])]

    def seen(self, T, d, x, back):
        return any(x - back < y <= x for y in T[d])

    def cases(self, boat=BOAT, company=False):
        """Departures with the boat there: any photograph in the time before, or the tail of a tagged whale as it leaves."""
        there = lambda d, x: self.seen(self.photo, d, x, boat) or any(abs(x - y) <= 20 for y in self.own[d])
        return [c for c in self.leave if there(c[0], c[1]) and (not company or self.seen(self.company, c[0], c[1], boat))]

    def cue(self, c, own=True, span=None):
        d, x, up = c; a, b = span(x, up) if span else (up - BEFORE, up + AFTER); k = self.call[d, own]
        return bool(((k >= a) & (k <= b)).any())

    def joint(self, c, tol=TOGETHER):
        return any(abs(c[1] - y) <= tol for t in self.others[c[0]] for y in t)


def strata(C, cue, joint, whole=False):
    """Day by day: departures, joint ones, ones with a call."""
    B = {}
    for c, k, j in zip(C, cue, joint):
        v = B.setdefault("all" if whole else c[0], [0, 0, 0]); v[0] += 1; v[1] += j; v[2] += k
    return list(B.values())


def spread(B, odds=1.0):
    """Chance of every number of joint departures with a call, each day's joint ones dealt out among its departures."""
    p, low = np.ones(1), 0
    for n, j, k in B:
        q = np.arange(max(0, j + k - n), min(j, k) + 1); w = np.array([comb(k, int(i)) * comb(n - k, j - int(i)) * float(odds) ** float(i - q[0]) for i in q]); p = np.convolve(p, w / w.sum()); low += int(q[0])
    return np.arange(low, low + len(p)), p


def power(B, odds):
    x, p = spread(B); tail = p[::-1].cumsum()[::-1]; return float(spread(B, odds)[1][tail <= .05].sum())


def row(name, C, cue, joint, whole=False):
    B = strata(C, cue, joint, whole); x, p = spread(B); seen = sum(k and j for k, j in zip(cue, joint)); n, j, k = np.sum(B, 0)
    up, down = p[x >= seen].sum(), p[x <= seen].sum()
    print(f"  {name:<46s}{n:3d} departures, {j:2d} joint, {k:2d} with a call: both {seen:2d}, expected {(x * p).sum():4.1f}, p {up:.3f} (fewer: {down:.3f})")
    return B, seen, up


if __name__ == "__main__":
    W = World(*sys.argv[1:5]); C = W.cases(); cue, joint = [W.cue(c) for c in C], [W.joint(c) for c in C]; B = strata(C, cue, joint)
    print(f"{len(C)} departures of tagged whales on {len(B)} days, {sum(joint)} with another whale, {sum(cue)} after a call while coming up")
    days = {}
    for c, k, j in zip(C, cue, joint):
        v = days.setdefault(c[0], [0, 0, 0]); v[0] += 1; v[1] += j; v[2] += k
    print("by day (departures, joint, with a call): " + ", ".join(f"{d} {n}/{j}/{k}" for d, (n, j, k) in days.items()))
    print(f"days that can tell: {sum(0 < j < n and 0 < k < n for n, j, k in B)} with {sum(n for n, j, k in B if 0 < j < n and 0 < k < n)} departures")
    rest = np.array([c[1] - c[2] for c in C]) / 60; print("minutes from surfacing to leaving, least, quartiles, most: " + " ".join(f"{v:.1f}" for v in np.percentile(rest, [0, 25, 50, 75, 100])))
    print("chance of a yes: " + ", ".join(f"{t} {power(B, o):.2f}" for t, o in (("no link", 1), ("odds x2", 2), ("x4", 4), ("x8.5", 8.5), ("x36", 36))))
    K = W.cases(company=True); print(f"with another named whale photographed in the 30 minutes before: {len(K)} departures, {sum(map(W.joint, K))} joint, {sum(map(W.cue, K))} with a call, chance of a yes at x8.5 {power(strata(K, map(W.cue, K), map(W.joint, K)), 8.5):.2f}")
    if "--score" not in sys.argv:
        sys.exit()
    print("\nSCORE"); B, seen, p = row("planned", C, cue, joint); f = lambda o: spread(B, o)
    odds = np.exp(np.linspace(np.log(1e-3), np.log(1e4), 1401)); fit = [o for o in odds if min(f(o)[1][f(o)[0] >= seen].sum(), f(o)[1][f(o)[0] <= seen].sum()) >= .025]
    print(f"  odds that fit (95%): x{fit[0]:.2f} to x{fit[-1]:.2f}" + (" (the end of the scale)" if fit[-1] > 9999 or fit[0] < .00101 else ""))
    print(f"  joint after a call {seen} of {sum(cue)}, without one {sum(joint) - seen} of {len(C) - sum(cue)}")
    q = row("with another named whale in the 30 min before", K, [W.cue(c) for c in K], [W.joint(c) for c in K])[2]
    print("VERDICT " + (("YES, AND NOT ONLY A MATTER OF COMPANY" if q <= .10 else "YES, NOT SEPARATED FROM COMPANY") if p <= .05 else "NOT SHOWN") + "\n\nCHECKS, none of them decides")
    J = lambda C, **k: [W.joint(c, **k) for c in C]; Q = lambda C, **k: [W.cue(c, **k) for c in C]
    for tol in (60, 300):
        row(f"together within {tol // 60} min", C, cue, J(C, tol=tol))
    A = W.cases(boat=900); row("boat there in the 15 min before", A, Q(A), J(A))
    row("a call of any whale", C, Q(C, own=False), joint)
    row("a call in the 10 min before leaving", C, Q(C, span=lambda x, up: (x - 600, x)), joint)
    row("a call from 1 min after surfacing to leaving", C, Q(C, span=lambda x, up: (up + AFTER, x)), joint)
    row("a call in the 5 min after leaving", C, Q(C, span=lambda x, up: (x, x + 300)), joint)
    row("days not kept apart", C, cue, joint, whole=True)
    S = [c for c in C if c[0] not in s.GAP]; row("without the three days with two cameras", S, Q(S), J(S))
    for d in days:
        if 0 < days[d][1] < days[d][0] and 0 < days[d][2] < days[d][0]:
            S = [c for c in C if c[0] != d]; row("without " + d, S, Q(S), J(S))
