"""After a call by a tagged sperm whale, do the other whales leave the surface less often? Rules: plan.md beside this file.

python3 -I leave.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS            counts and power. Never reads the second of a departure inside its two hours
python3 -I leave.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS --score    the planned test and its checks            needs numpy
"""
import csv, importlib.util, os, re, sys
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sizing", os.path.join(HERE, "..", "photo-departures", "sizing.py"))    # T-2699: clocks, cameras, loading
s = importlib.util.module_from_spec(spec); sys.modules["sizing"] = s; spec.loader.exec_module(s)
ALONE = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC"}      # codes of a dive, T-2531
TAIL, ADULT = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF"), {"A", "AA", "AC", "CA"}
# tags without a table of codas: second 0 on the camera clock, whale (T-2858). Their wearers count as listeners
MORE = {"sw061a": (s.hms("9:56:43") - 3, "5719"), "sw061c": (s.hms("11:19:46") + 3833.84, "5712"), "sw090c": (s.hms("10:14:00") - 3, "6058")}
WIN, BLOCK, JOINT, LEFT, STEP, N = 300, 7200, 120, 600, 5, 100_000


class World:
    def __init__(self, photographs, codas, dives, deployments):
        self.D, _ = s.load(photographs, codas, dives, deployments); D = self.D
        name = lambda r: "sw" + r["tag"].split("_")[1]; rows = [(name(r), float(r["start_s"]), float(r["end_s"]), float(r["max_depth_m"])) for r in csv.DictReader(open(dives))]
        self.down = {d: np.array(sorted((s.ZERO[t] + a, s.ZERO[t] + b) for t, a, b, _ in rows if t in s.ZERO and s.day(t) == d)) for d in D}
        self.call = {(d, own): np.sort([c for c, f in D[d]["codas"] if f or not own]) for d in D for own in (True, False)}
        for t, (_, w) in MORE.items():
            D[s.day(t)]["wearer"].add(w)
        for d in D:
            D[d]["photo"] = []
        for r in s.sheet(photographs):
            if r["day"] in D and r["cls"] in ADULT and (r["part"] in ALONE or TAIL.search(r["part"])):
                D[r["day"]]["photo"].append(dict(r, whale="?" if r["whale"] in ("", "0") else r["whale"]))
        self.events = []
        for d in sorted(D):
            tags = [(MORE[t][0] + a, w[1]) for t, a, _, z in rows for k, w in MORE.items() if t == k and s.day(t) == d and z >= 200]
            near = lambda x, T: any(abs(x - y) <= JOINT for y in T); st = list(self.down[d][:, 0])
            P = [(t, w) for w, t in s.departures(D, d) if w not in D[d]["wearer"] and not (w == "?" and any(near(x, [y for y, _ in tags]) for x in t))]   # a nameless tail near such a dive may be that wearer
            G = []
            for t, w in sorted(P + [([x], w) for x, w in tags], key=lambda v: v[0][0]):
                if G and t[0] - G[-1][0][0][0] <= JOINT:
                    G[-1].append((t, w))
                else:
                    G.append([(t, w)])
            for g in G:
                t = next((t for t, _ in g if len(t) == 1), g[0][0]); who = {w for _, w in g}
                if all(self.record(d, x) and not near(x, st) for x in t):
                    self.events.append(dict(day=d, t=t, who=who, tagged=bool(who & {w for _, w in tags}), named=bool(who - {"?"})))

    def record(self, d, x):
        return any(a + WIN <= x <= b for a, b in self.D[d]["span"])

    def state(self, d, x):
        """How many whales with a table of codas are down, and has one left in the last 10 minutes?"""
        x = np.asarray(x, float)[..., None]; a, b = self.down[d].T
        return ((x >= a) & (x <= b)).sum(-1), ((x >= a) & (x - a < LEFT)).any(-1)

    def hit(self, d, x, win=WIN, own=True, after=False):
        c = self.call[d, own]; x = np.asarray(x, float)
        return (np.searchsorted(c, x + win, "right") - np.searchsorted(c, x, "right") if after else np.searchsorted(c, x, "right") - np.searchsorted(c, x - win, "right")) > 0

    def alike(self, e, block=BLOCK, state=True):
        """Seconds of the same two hours that count as alike."""
        d, t = e["day"], e["t"][0]; k = t // block; g = np.arange(k * block, (k + 1) * block, STEP); ok = np.zeros(len(g), bool)
        for a, b in self.D[d]["span"]:
            ok |= (g >= a + WIN) & (g <= b)
        ok &= (abs(g[:, None] - self.down[d][:, 0]) > JOINT).all(1)
        if state:
            for u, v in zip(self.state(d, g), self.state(d, t)):
                ok &= u == v
        return g[ok]

    def table(self, E, win=WIN, own=True, after=False, **kw):
        """For every event: is there a call (one value for each possible time, averaged), and the same at all alike seconds."""
        out = []
        for e in E:
            g = self.alike(e, **kw); d = e["day"]; f = lambda x: self.hit(d, x, win, own, after).astype(float)
            if len(g) * STEP >= 60:
                out.append((e, f(e["t"]).mean(), (f(g) + f(g + s.GAP[d])) / 2 if len(e["t"]) == 2 else f(g), g))
        return out


def null(T, rng, n=N, weight=1.0):
    """Sum over the events at random alike seconds. weight: how often a whale leaves within the window after a call, against other seconds."""
    x = np.zeros(n)
    for *_, h, _ in T:
        w = np.where(h > 0, weight, 1.0); x += h[np.searchsorted(np.cumsum(w) / w.sum(), rng.random(n), "right").clip(max=len(h) - 1)]
    return x


def low(x, seen):
    return (1 + (x <= seen + 1e-9).sum()) / (len(x) + 1)


def row(name, T, rng):
    x = null(T, rng); seen = sum(v for _, v, *_ in T)
    print(f"  {name:46s}{len(T):4d} departures, with a call {seen:5.1f}, expected {x.mean():5.1f}, p {low(x, seen):.3f} (more: {(1 + (x >= seen - 1e-9).sum()) / (len(x) + 1):.3f})"); return seen


if __name__ == "__main__":
    W, rng = World(*sys.argv[1:5]), np.random.default_rng(20261225); E = W.events; T = W.table(E)
    print(f"departures of whales without a table of codas, none within 2 min of a dive of a whale with one: {len(E)} on {len({e['day'] for e in E})} days")
    print("  by day:", ", ".join(f"{d} {n}" for d, n in sorted(Counter(e["day"] for e in E).items())))
    print(f"  with a name {sum(e['named'] for e in E)}, known by a tag {sum(e['tagged'] for e in E)}, one of two times {sum(len(e['t']) == 2 for e in E)}, joint {sum(len(e['who']) > 1 for e in E)}")
    q = np.array([h.mean() for _, _, h, _ in T]); print(f"  with at least a minute of alike seconds {len(T)}, of them with and without a call among these seconds {((q > 0) & (q < 1)).sum()}. Expected with a call {q.sum():.1f}")
    if "--score" not in sys.argv:
        x = null(T, rng); crit = max((v for v in np.unique(x) if low(x, v) <= .05), default=-1); print(f"  called if at most {crit:g} departures have a call in the 5 min before")
        print("\nplanted: how often a whale leaves in the 5 min after a call, against other seconds     share called FEWER")
        for w, name in ((1, "no effect"), (.115, "x0.115, the best fit to T-1606"), (.017, "x0.017, its low end"), (.457, "x0.457, its high end"), (.28, "x0.28"), (.2, "x0.2")):
            print(f"  {name:40s}{(null(T, rng, weight=w) <= crit + 1e-9).mean():.2f}")
        sys.exit()
    print("\nTHE TEST: a call by a tagged whale in the 5 min before another whale leaves"); seen = row("planned", T, rng); p = low(null(T, rng), seen)
    A = W.table(E, after=True); row("mirror: a call in the 5 min AFTER", A, rng); b = sum(v > u for (_, v, *_), (_, u, *_) in zip(T, A)); a = sum(v < u for (_, v, *_), (_, u, *_) in zip(T, A))
    order = sum(__import__("math").comb(a + b, k) for k in range(b + 1)) / 2 ** (a + b); print(f"  order: a call only before {b}, only after {a}, one-sided p {order:.3f}")
    print("  VERDICT", "NOT SHOWN" if p > .05 else "FEWER, and more calls after than before" if order <= .05 else "FEWER, shared state not excluded")
    print("\nchecks, no decision")
    for w in (60, 120, 600):
        row(f"{w // 60} min", W.table(E, win=w), rng)
    row("any whale's calls", W.table(E, own=False), rng); row("seconds of the two hours, state not alike", W.table(E, state=False), rng); row("the whole day, state alike", W.table(E, block=86400), rng); row("one hour", W.table(E, block=3600), rng)
    for name, f in (("one known time", lambda e: len(e["t"]) == 1), ("with a name", lambda e: e["named"]), ("without the three added tags", lambda e: not e["tagged"]), ("a whale with a table is down", lambda e: W.state(e["day"], e["t"][0])[0] > 0), ("one left 2 to 10 min before", lambda e: W.state(e["day"], e["t"][0])[1]), ("none left in the 10 min before", lambda e: not W.state(e["day"], e["t"][0])[1])):
        row(name, W.table([e for e in E if f(e)]), rng)
    for d in sorted({e["day"] for e in E}):
        row("without " + d, W.table([e for e in E if e["day"] != d]), rng)
    fit = [w for w in np.geomspace(.01, 10, 121) for x in [null(T, rng, 20000, w)] if min((x <= seen + 1e-9).mean(), (x >= seen - 1e-9).mean()) > .025]
    print(f"\nrates of leaving after a call that fit (95%): {min(fit):.2f} to {max(fit):.2f} times the rate at other seconds")
