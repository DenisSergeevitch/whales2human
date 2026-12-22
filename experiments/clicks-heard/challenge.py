"""Post hoc challenges to the frozen score. Usage: python3 -I challenge.py retag.csv seeds|rule|clusters|state|callers|far|reference"""
import csv
import os
import random
import statistics as st
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clicks_heard as c

path, mode = sys.argv[1:3]
joins, lone, _ = c.frame(c.load(path))
u = c.usable(joins)
rng = random.Random(7)

if mode == "seeds":
    ups = sorted(c.boot(u, c.rd, 1999, random.Random(s))[1] for s in range(40))
    print("upper interval end over 40 seeds", f"{ups[0]:.3f} to {ups[-1]:.3f}, median {st.median(ups):.3f};",
          "below .15 in", sum(x < .15 for x in ups))
    ds = sorted({j["date"] for j in u})
    v = [c.rd([j for j in u if j["date"] != d]) for d in ds]
    m = sum(v) / len(v)
    se = ((len(v) - 1) / len(v) * sum((x - m) ** 2 for x in v)) ** .5
    print(f"date jackknife SE {se:.3f}, estimate +- 1.96 SE {c.rd(u) - 1.96 * se:+.3f} to {c.rd(u) + 1.96 * se:+.3f}")

if mode == "rule":
    # base rate as observed in the blind arm; how often does the frozen rule say what?
    for effect in (0, .086, .15, .25):
        got, cover = Counter(), 0
        for _ in range(150):
            sh = defaultdict(lambda: rng.gauss(0, .05))
            sim = [dict(j, y=int(rng.random() < min(1, max(0, .075 + sh[j["rec"]] + effect * j["arm"])))) for j in u]
            v = c.verdict(sim, rng, 199, 199)
            got[v[0]] += 1
            cover += v[4] < effect
        print("base .075 effect", effect, dict(got), "| interval wholly below the truth", cover, "of 150")

if mode == "clusters":
    # the 17 + 9 matches: how concentrated, and does the p value survive losing one recording?
    for a in (0, 1):
        print(("blind", "informed")[a], Counter((j["date"], j["X"], j["P"]) for j in u if j["y"] and j["arm"] == a).most_common())
    p = {}
    for r in {j["rec"] for j in u}:
        rest = [j for j in u if j["rec"] != r]
        p[r] = (c.rd(rest), c.permute(rest, 999, rng), len(u) - len(rest))
    for r, v in sorted(p.items(), key=lambda q: -q[1][1])[:5]:
        print("without", r, f"n {v[2]} difference {v[0]:+.3f} p {v[1]:.3f}")

if mode == "state":
    # A cue that B could not hear: A's voice's next coda, started after B did
    recs = c.load(path)
    for name, step in (("coda after B's start, unheard", 1), ("same voice's coda before the cue", -1)):
        g = []
        for j in u:
            L = [z for z in recs[j["rec"]] if z["who"] == j["a"]["who"]]
            i = L.index(j["a"]) + step
            if 0 <= i < len(L) and abs(L[i]["c"][0] - j["a"]["c"][0]) < 60 and L[i]["type"] == j["X"]:
                g.append(j)
        g = c.usable(g)
        print("A kept its type in its", name + ":", f"{c.rd(g):+.3f}", "n", len(g))
    own = lambda j: j["b"]["c"][0] - max(z["c"][-1] for z in recs[j["rec"]] if z["who"] == j["b"]["who"] and z["c"][-1] < j["b"]["c"][0])
    for a in (0, 1):
        print("arm", a, "median silence since B's own last coda", round(st.median(own(j) for j in u if j["arm"] == a), 2))
    cut = st.median(own(j) for j in u)
    g = c.usable([dict(j, s=j["s"] + (own(j) > cut,)) for j in u])
    print("also matched on that silence, halves:", f"{c.rd(g):+.3f}", "p", c.permute(g, 1999, rng), "n", len(g))

if mode in ("callers", "far"):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    def ipi(line):
        r = rows[line - 2]
        v = [float(r[f"IPI{i}"]) for i in range(1, 41) if r[f"IPI{i}"] not in ("", "0.0", "0") and float(r[f"IPI{i}"]) > 0]
        return st.median(v) if v else None
    g = []
    known = 0
    for j in u:
        a, b = ipi(j["a"]["line"]), ipi(j["b"]["line"])
        known += a is not None and b is not None
        if a is not None and b is not None and abs(a - b) > .1:
            g.append(j)
    print("pulse spacing known for both", known, "of", len(u), "| differs by more than 0.1 ms", len(g))
    if mode == "callers":
        for name, h in (("spacing differs", c.usable(g)), ("spacing similar", c.usable([j for j in u if j not in g]))):
            print(f"{name}: difference {c.rd(h):+.3f} blind {sum(j['arm'] == 0 for j in h)} informed {sum(j['arm'] == 1 for j in h)}",
                  "matches", [sum(j["y"] for j in h if j["arm"] == a) for a in (0, 1)], f"p {c.permute(h, 1999, rng):.4f}")
    if mode == "far":
        for cut in (.05, .1, .15, .2, .3):
            h = c.usable([j for j in u if abs(ipi(j["a"]["line"]) - ipi(j["b"]["line"])) > cut])
            b = c.boot(h, c.rd, 1999, rng)
            print(f"cut {cut} ms: {c.rd(h):+.3f} [{b[0]:+.3f}, {b[1]:+.3f}] n {len(h)}")
        h = c.usable(g)
        for (d, r), n in Counter((j["date"], j["rec"][1]) for j in h).most_common(6):
            q = [j for j in h if j["rec"][1] == r]
            z = c.usable([j for j in h if j["rec"][1] != r])
            print(d, r, "n", n, "matches", [f"{sum(j['y'] for j in q if j['arm'] == a)}/{sum(j['arm'] == a for j in q)}" for a in (0, 1)],
                  f"| without it {c.rd(z):+.3f} p {c.permute(z, 1999, rng):.3f}")
        print("informed, by whether A was still clicking", [(k, f"{sum(j['y'] for j in q)}/{len(q)}") for k, q in
              (("unfinished", [j for j in h if j["arm"] == 1 and not j["full"]]), ("finished", [j for j in h if j["full"] and j["arm"] == 1]))])
        x = sorted({(j["b"]["rec"], j["b"]["who"], int(j["b"]["c"][0] // 60)) for j in h if j["y"] and j["arm"]})
        print("informed matches fall in", len(x), "minute x voice blocks")
        # own previous coda closer to the cue in voice than to its own next coda? a sign of swapped credits
        print("B's match nearer in spacing to A's cue than to B's own previous coda:",
              sum(abs(ipi(j["b"]["line"]) - ipi(j["a"]["line"])) < abs(ipi(j["b"]["line"]) - ipi(j["p"]["line"])) for j in h if j["y"] and j["arm"]),
              "of", sum(j["y"] and j["arm"] for j in h))

if mode == "reference":
    # is a gap between arms made by informed joins matching more, or blind joins matching less?
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    def spacing(line):
        v = [float(rows[line - 2][f"IPI{i}"] or 0) for i in range(1, 41)]
        return st.median([x for x in v if x > 0])
    for name, far in (("spacing differs", True), ("spacing similar", False)):
        for a in (0, 1):
            h = [j for j in u if j["arm"] == a and (abs(spacing(j["a"]["line"]) - spacing(j["b"]["line"])) > .1) == far]
            n, y, q = c.excess(h, lone)
            print(name, ("blind", "informed")[a], f"matches {y}/{n}, expected {q:.1f}")
