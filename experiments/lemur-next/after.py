"""Checks chosen AFTER the score of lemur_next.py.   python3 -I after.py TABLES [part ...]"""
import collections
import importlib.util
import random
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("lemur_next", Path(__file__).resolve().parent / "lemur_next.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
deps, _ = L.load(sys.argv[1])
dsi = L.friends(sys.argv[1])
PARTS = sys.argv[2:] or ["counts", "settings", "distance", "mood", "order", "friends", "limits", "review"]
groups = [L.Group(deps, g) for g in L.CLASS]
arrs = [g.arrays() for g in groups]
block = np.concatenate([g.block for g in groups])
line = lambda name, o, t, b: print("  %-70s %+6.2f%% (%+.2f to %+.2f)  %d steps" % ((name,) + tuple(100 * v for v in L.gain(o, t, b)) + (len(o),)), flush=True)


def both(gs, as_):
    r = [L.errors(g, L.stack([a]))[:2] for g, a in zip(gs, as_)]
    return np.concatenate([x[0][0] for x in r]), np.concatenate([x[1][0] for x in r])


if "counts" in PARTS:
    print("1. A blunter eye that needs no forecast: are some names followed by some others more often than the own forecast deals?")
    rng = np.random.default_rng(1)

    def uneven(grp, arr, P):
        """Sum over ordered pairs of (seen - expected)^2 / expected, expected from the own forecast P of each step."""
        seen, exp = np.zeros((grp.G, grp.G)), np.zeros((grp.G, grp.G))
        np.add.at(seen, (arr[1], arr[2]), 1)
        np.add.at(exp, arr[1], P)
        return ((seen - exp) ** 2 / np.maximum(exp, 0.5)).sum(), seen, exp

    def total(as_):
        out = 0.0
        for g, a in zip(groups, as_):
            W, z, off = L.fit(g.G, *[v[None] for v in a[:4]], np.ones((1, len(g.use))), False)
            out += uneven(g, a, L.chances(z[0] @ W[0, 0].T + off[0, 0]))[0]
        return out
    seen = total(arrs)
    asks = [L.own_model(g, a) for g, a in zip(groups, arrs)]
    null = [total([g.arrays(L.deal(g, rng, k)) for g, k in zip(groups, asks)]) for _ in range(500)]
    print("  unevenness %.1f, without a link %.1f (95%% up to %.1f), p %.3f" % (seen, np.mean(null), np.quantile(null, .95), (1 + sum(n >= seen for n in null)) / 501))
    for spread in (0.25, 0.5):
        hit = np.mean([total([g.arrays(L.deal(g, rng, L.world(g, rng, dsi, pair=spread))) for g in groups]) > np.quantile(null, .95) for _ in range(200)])
        print("  a planted link of spread %.2f is noticed in %.0f%% of 200 tables" % (spread, 100 * hit), flush=True)

if "settings" in PARTS:
    print("2. Other settings of the forecast")
    keep = L.SD_OWN, L.SD_SLOPE, L.SD_PAIR
    for name, v in (("pair numbers pulled harder to zero (0.25)", (1.5, 1.0, 0.25)), ("and harder still (0.1)", (1.5, 1.0, 0.1)), ("pair numbers freer (1.0)", (1.5, 1.0, 1.0)),
                    ("own forecast pulled harder (0.5, slope 0.3)", (0.5, 0.3, 0.5)), ("both pulled harder (0.5, 0.3, pairs 0.25)", (0.5, 0.3, 0.25))):
        L.SD_OWN, L.SD_SLOPE, L.SD_PAIR = v
        o, t = both(groups, arrs)
        line(name, o, t, block)
        blind = np.concatenate([1 - 1 / a[0].sum(1) for a in arrs])
        print("      own forecast against blind guessing %+.1f%%" % (100 * (1 - o.sum() / blind.sum())))
    L.SD_OWN, L.SD_SLOPE, L.SD_PAIR = keep
    b0, g0 = L.BLOCK, L.GUARD
    for b, g in ((3, 2), (10, 2), (5, 0)):
        L.BLOCK, L.GUARD = b, g
        d2, _ = L.load(sys.argv[1])
        gs = [L.Group(d2, x) for x in L.CLASS]
        o, t = both(gs, [x.arrays() for x in gs])
        line("blocks of %d, %d neighbours kept out" % (b, g), o, t, np.concatenate([x.block for x in gs]))
    L.BLOCK, L.GUARD = b0, g0
    as_ = []
    for g, a in zip(groups, arrs):                       # hindsight: only those that did leave that time
        m = a[0].copy()
        for n, s in enumerate(g.use):
            came = [g.names.index(r[0]) for r in s["d"]["rows"]]
            m[n] &= np.isin(np.arange(g.G), came)
        as_.append((m,) + a[1:])
    o, t = both(groups, as_)
    k = np.concatenate([a[0].sum(1) > 1 for a in as_])
    line("choice only among those that did follow (hindsight)", o[k], t[k], block[k])

if "distance" in PARTS:
    print("3. The nearest goes first? 31 departures with every distance noted; distances dealt anew among the followers")
    rng = np.random.default_rng(2)
    full = L.clean(deps)
    cases = [[[1, 3, 5, 10, 20].index(r[3]) for r in d["rows"][1:]] for d in full]
    stat = lambda cs: sum((c[0] == min(c)) / c.count(min(c)) for c in cs)
    seen = stat(cases)
    null = np.array([stat([list(rng.permutation(c)) for c in cases]) for _ in range(20000)])
    print("  nearest first %.1f of %d, dealt anew %.1f, p %.5f" % (seen, len(cases), null.mean(), (1 + (null >= seen - 1e-9).sum()) / 20001))
    for g in L.CLASS:
        cs = [c for c, d in zip(cases, full) if d["g"] == g]
        print("    group %s: %.1f of %d, blind %.1f" % (g, stat(cs), len(cs), sum(1 / len(c) for c in cs)))
    print("  mean class of distance (0 to 4) by place in the row:", {k + 1: round(float(np.mean([c[k] for c in cases if len(c) > k])), 2) for k in range(7)})

if "mood" in PARTS:
    print("4. Same order of two animals in neighbouring departures: is 62% for two females more than chance? Departures of a group put in random order")
    rng = np.random.default_rng(3)
    num = {d["e"]: d["i"] for d in deps}
    for name, who in (("two females", L.female), ("all adults", L.adult), ("everybody", L.anyone)):
        by = collections.defaultdict(dict)
        for j in L.joint(deps, 1, 300, who):
            by[j["a"], j["b"]][num[j["cluster"]]] = j["sign"]
        size = {g: sum(d["g"] == g for d in deps) for g in L.CLASS}

        def lag1(order):
            same = n = 0
            for (a, _), v in by.items():
                o = order[a[0]]
                w = {o[i]: s for i, s in v.items()}
                for i, s in w.items():
                    if i + 1 in w:
                        n += 1; same += s == w[i + 1]
            return same / n, n
        seen, n = lag1({g: np.arange(k) for g, k in size.items()})
        null = np.array([lag1({g: rng.permutation(k) for g, k in size.items()})[0] for _ in range(4000)])
        print("  %-12s %.1f%% of %d, random order %.1f%% (95%% up to %.1f%%), p %.4f" % (name, 100 * seen, n, 100 * null.mean(), 100 * np.quantile(null, .95), (1 + (null >= seen).sum()) / 4001))

if "order" in PARTS:
    print("5. Part 1 again: p of the rows shown beside the test (blocks reversed by a coin, two-sided)")
    rng = random.Random(4)
    for name, who, n in (("all adults", L.adult, 2000), ("everybody", L.anyone, 1000)):
        js = L.joint(deps, 1, 300, who)
        print("  T-2531, %s: %.1f%%, p %.4f" % (name, 100 * L.LEAD.share(L.LEAD.record(js))["est"], L.LEAD.chance_record(js, lambda j: True, rng, n)), flush=True)
    js = L.joint(deps, 1, 300, L.female)
    for out in (("J.ca",), ("J.ge",), ("J.ca", "J.ge")):
        k = [j for j in js if not set(out) & {j["a"], j["b"]}]
        s = L.LEAD.share(L.LEAD.record(k))
        print("  two females without %s: %.1f%% of %d (%.1f to %.1f)" % (" and ".join(out), 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))

if "friends" in PARTS:
    print("6. The paper's friendship effect on our steps, all data at once: log odds for each root of the index")

    def slope(as_):
        """One slope for all groups on top of each animal's own eagerness; range from the curvature of the fit,
        steps taken as independent (review_check.py leaves out blocks instead)."""
        num, den, parts = 0.0, 0.0, []
        for g, a in zip(groups, as_):
            X, lam = L.features(g, a, "friend", dsi)
            w = np.ones(len(a[0]))
            b = L.newton(X, a[0], a[2], w, lam)
            p = L.chances(X @ b + np.where(a[0], 0.0, -np.inf))
            m = np.einsum("ng,ngp->np", p, X)
            H = np.einsum("ngp,ng,ngq->pq", X, p, X, optimize=True) - m.T @ m + np.diag(lam)
            parts.append((b[-1], 1 / np.linalg.inv(H)[-1, -1]))
        num = sum(b * i for b, i in parts); den = sum(i for _, i in parts)
        return num / den, den ** -0.5, [round(float(b), 2) for b, _ in parts]
    b, se, each = slope(arrs)
    print("  slope %+.3f (%+.3f to %+.3f); groups A, B, F, J: %s" % (b, b - 1.96 * se, b + 1.96 * se, each))
    print("  root of the index: half of the pairs below %.2f, largest %.2f" % (np.median(np.concatenate([np.sqrt(v[np.triu_indices(len(v), 1)]) for v in dsi.values()])), max(np.sqrt(v).max() for v in dsi.values())))

if "limits" in PARTS:
    print("7. How strong a link would still give a gain as low as ours (-1.35% or less)? 200 made-up tables each")
    rng = np.random.default_rng(5)
    for name, w in (("no link", {}), ("spread 0.25", dict(pair=0.25)), ("spread 0.35", dict(pair=0.35)), ("spread 0.5", dict(pair=0.5)),
                    ("draws friends, 0.25 for each root of the index", dict(friend=0.25)), ("draws friends, 0.5", dict(friend=0.5))):
        O, T = np.zeros(200), np.zeros(200)
        for g in groups:
            for s in range(0, 200, 25):
                o, t, _ = L.errors(g, L.stack([g.arrays(L.deal(g, rng, L.world(g, rng, dsi, eager=0.6, **w))) for _ in range(25)]))
                O[s:s + 25] += o.sum(1); T[s:s + 25] += t.sum(1)
        x = 1 - T / O
        print("  %-48s mean gain %+.2f%%, as low as ours in %.1f%%" % (name, 100 * x.mean(), 100 * (x <= -0.0135).mean()), flush=True)

if "review" in PARTS:
    print("8. Added after the review. T-2531's rule with the departures next to a block also kept out of the record")
    male = lambda g, w: L.CLASS[g][w] == "m"
    place = {d["e"]: d["i"] for d in deps}
    ends = {b: (min(d["i"] for d in deps if d["block"] == b), max(d["i"] for d in deps if d["block"] == b)) for b in {d["block"] for d in deps}}

    def marks(js, guard):
        """Right, wrong or tie (1, 0, 0.5) for every joint departure, with its block."""
        out = []
        for b, (lo, hi) in sorted(ends.items()):
            won, n = collections.Counter(), collections.Counter()
            for j in js:
                if j["day"][0] == b[0] and not lo - guard <= place[j["cluster"]] <= hi + guard:
                    won[j["a"]] += j["sign"]; won[j["b"]] -= j["sign"]; n[j["a"]] += 1; n[j["b"]] += 1
            for j in js:
                if j["day"] == b:
                    d = won[j["a"]] / (n[j["a"]] + 2) - won[j["b"]] / (n[j["b"]] + 2)
                    out.append((b, 0.5 if abs(d) < 1e-12 else float((d > 0) == (j["sign"] > 0))))
        return out
    sets = {name: L.joint(deps, 1, 300, who) for name, who in (("two females", L.female), ("two males", male), ("all adults", L.adult))}
    for g in (0, 2, 5):
        got = {name: marks(js, g) for name, js in sets.items()}
        got["females and males, no mixed pair"] = got["two females"] + got["two males"]
        for name, m in got.items():
            s = L.LEAD.share(m)
            print("  %d kept out, %-33s %.1f%% of %d (%.1f to %.1f)" % (g, name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))
    by = collections.defaultdict(dict)
    for j in sets["two females"]:
        by[j["a"], j["b"]][place[j["cluster"]]] = j["sign"]
    for g in L.CLASS:
        v = [w[i] == w[i + 1] for (a, _), w in by.items() if a[0] == g for i in w if i + 1 in w]
        print("  two females, same order in neighbouring departures, group %s: %d of %d" % (g, sum(v), len(v)))
