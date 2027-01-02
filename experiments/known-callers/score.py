"""What do known ways of calling look like in the project's own timing measures? (plan.md)

python3 -I experiments/known-callers/score.py INPUTS --test          checks on made-up numbers
python3 -I experiments/known-callers/score.py INPUTS --counts        structure only, no score
python3 -I experiments/known-callers/score.py INPUTS --worlds KIND --n 100 [--first 0]
python3 -I experiments/known-callers/score.py INPUTS --score         the planned score

INPUTS holds the folders named in input.sha256, plus S19A/ and S01/ for the shape of made-up
whales. Standard library only.
"""
import argparse, bisect, collections, importlib.util, json, math, multiprocessing as mp, os
import random, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import readers


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


JOIN = module("wearer_join", os.path.join(UP, "wearer_join.py"))          # T-737, unchanged
OWN = module("own_cycle", os.path.join(UP, "own_cycle.py"))               # T-465, unchanged
NEAR = module("near_counts", os.path.join(UP, "answer-or-together", "score.py"))  # T-2357
U = JOIN.U
CODA = 1.008         # s, median coda of the S19A tags used by T-2357; checked by --counts
FOCAL_MAX, BOOT, POLITE = 200, 1000, 0.7
LEVEL, RULE = 0.95, 0.98     # intervals shown, intervals used by the label


def tick(s):
    return int(round(s * 1e9)) * (U // 10 ** 9)


# ---------------------------------------------------------------- one group in whale time

def cut(calls):
    """calls: [(voice, start, end)] with voice 0 the animal under test. Stop at its 200th call."""
    calls = sorted(calls, key=lambda c: (c[1], c[0]))
    n = 0
    for i, c in enumerate(calls):
        n += c[0] == 0
        if n == FOCAL_MAX:
            return calls[:i + 1]
    return calls


def group_calls(g, scale, shift_from=None, rng=None):
    """The animal with most calls is voice 0 (ties: first label). With shift_from the other
    voices come from another group, whose start is laid on this group's start."""
    v = g["voices"]
    focal = max(v, key=lambda k: (len(v[k]), -list(v).index(k)))
    out = [(0, s, e) for s, e in v[focal]]
    src, skip = (g, focal) if shift_from is None else (shift_from, None)
    if shift_from is not None:
        w = src["voices"]
        skip = max(w, key=lambda k: (len(w[k]), -list(w).index(k)))
    oth = [(i + 1, s, e) for i, k in enumerate(src["voices"]) if k != skip for s, e in src["voices"][k]]
    if shift_from is not None:
        d = min(s for _, s, _ in out) - min(s for _, s, _ in oth) + rng.uniform(0, 10) / scale
        oth = [(i, s + d, e + d) for i, s, e in oth]
    return cut([(i, s * scale, e * scale) for i, s, e in out + oth])


# ---------------------------------------------------------------- the three measures

def rows_of(calls, tag, line0):
    out = []
    for k, (v, s, e) in enumerate(calls):
        a, b = tick(s), tick(e)
        out.append(dict(line=line0 + k, tag=tag, n=2, gaps=[b - a], start=a, clicks=[a, b], last=b,
                        complete=True, end=b, focal=int(v == 0), date=tag, ipi=None))
    return out


def newton(P, p, lam=1.0):
    """The objective of both programs. P: [(group, [(x, count)], x of the event)]. Returns beta and
    each group's gradient and Hessian there, for the group bootstrap."""
    beta = [0.0] * p
    for it in range(60):
        parts = {}
        for g, items, x in P:
            G, H = parts.setdefault(g, ([0.0] * p, [[0.0] * p for _ in range(p)]))
            eta = [sum(b * v for b, v in zip(beta, k)) for k, _ in items]
            m = max(eta)
            w = [mu * math.exp(h - m) for h, (_, mu) in zip(eta, items)]
            S = sum(w)
            mean = [sum(a * k[q] for a, (k, _) in zip(w, items)) / S for q in range(p)]
            for q in range(p):
                G[q] += x[q] - mean[q]
                for r in range(q, p):
                    c = sum(a * k[q] * k[r] for a, (k, _) in zip(w, items)) / S - mean[q] * mean[r]
                    H[q][r] += c
                    if r != q:
                        H[r][q] += c
        step = JOIN.solve([[sum(h[a][b] for _, h in parts.values()) + (lam if a == b else 0) for b in range(p)]
                           for a in range(p)],
                          [sum(g[a] for g, _ in parts.values()) - lam * beta[a] for a in range(p)])
        beta = [b + s for b, s in zip(beta, step)]
        if max(map(abs, step)) < 1e-9:
            break
    return beta, parts


def bootstrap(beta, parts, groups, draws, lam=1.0):
    """Groups drawn with replacement, one Newton step each. draws: list of Counters of groups."""
    p, out = len(beta), []
    for c in draws:
        use = [(n, parts[g]) for g, n in c.items() if g in parts]
        A = [[sum(n * h[a][b] for n, (_, h) in use) + (lam if a == b else 0) for b in range(p)] for a in range(p)]
        b = [sum(n * g[a] for n, (g, _) in use) - lam * beta[a] for a in range(p)]
        out.append(beta[0] + max(-3, min(3, JOIN.solve(A, b)[0])))
    return out


def interval(xs, level=None):
    xs = sorted(xs)
    a = (1 - (level or LEVEL)) / 2
    return xs[int(a * len(xs))], xs[min(len(xs) - 1, int((1 - a) * len(xs)))]


def measure(sets, seed="b", detail=False):
    """sets: {group: calls in whale seconds}. The three measures with group bootstraps."""
    rows, line = [], 0
    for g, calls in sets.items():
        rows += rows_of(calls, g, line)
        line += len(calls)
    dates = {g: g for g in sets}
    res = {}
    # T-737: other's first click in the last second
    ivs, why, ctx, _ = JOIN.build(rows, dates, set())
    D = JOIN.design(ivs, JOIN.risk_sets(ivs), {t: JOIN.tag_lists(c["group"], set()) for t, c in ctx.items()})
    beta, parts = newton(JOIN.proj(D, JOIN.FULL), 5)
    rng = random.Random(seed)
    names = sorted(sets)
    draws = [collections.Counter(rng.choice(names) for _ in names) for _ in range(BOOT)]
    xs = bootstrap(beta, parts, names, draws)
    res["join"] = tuple(map(math.exp, (beta[0],) + interval(xs)))
    rule = {"join": [math.exp(x) for x in xs]}
    res["starts"] = len(D)
    # T-465: other's end in the last two seconds
    ivs, _, ctx = OWN.build(rows, dates, set())
    oth = {t: OWN.ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1) for t, c in ctx.items()}
    P = [(g, list(collections.Counter(X).items()), X[k]) for g, X, k in OWN.design(ivs, OWN.risk_sets(ivs), oth, own)]
    beta, parts = newton(P, 3)
    lo, hi = interval(bootstrap(beta, parts, names, draws))
    res["pause"] = tuple(map(math.exp, (beta[0], lo, hi)))
    # T-2357: starts within 0.15 s, 0.15 to 1 s before, 0.15 to 1 s after
    per = {}
    for g, calls in sets.items():
        cs = [NEAR.Coda(g, "w" if v == 0 else "o%d" % v, s, e, 0.0, 2, [], [], None) for v, s, e in calls]
        O, N = [0] * 3, [0.0] * 3
        for c, a, b in NEAR.clusters(cs):
            o, n = NEAR.counts([x.start - a for x in c if x.voice == "w"],
                               [x.start - a for x in c if x.voice != "w"], b - a, NEAR.L0)
            O, N = [x + y for x, y in zip(O, o)], [x + y for x, y in zip(N, n)]
        per[g] = O, N
    for i, k in enumerate(("near", "before", "after")):
        r = lambda c: (sum(n * per[g][0][i] for g, n in c.items()) /
                       max(1e-9, sum(n * per[g][1][i] for g, n in c.items())))
        rule[k] = [r(c) for c in draws]
        res[k] = (r(collections.Counter(names)),) + interval(rule[k])
        res[k + " counts"] = (sum(per[g][0][i] for g in names), sum(per[g][1][i] for g in names))
    res["label"] = label(res, rule, RULE)
    res["labels"] = [label(res, rule, q) for q in (0.95, 0.98, 0.99)]
    if detail:
        res["groups"] = {g: (per[g][0][0], round(per[g][1][0], 1)) for g in names}
    return res


def label(res, draws, level):
    """The planned rule. T-737's ratio and T-2357's `before` must agree on the direction, then
    T-2357's near starts tell joining from answering."""
    if res["near counts"][1] < 5 or res["starts"] < 100:
        return "too few"
    side = {}
    for k in ("join", "before", "near"):
        lo, hi = interval(draws[k], level)
        side[k] = 1 if lo > 1 else -1 if hi < 1 else 0
    if side["join"] == side["before"] == 1:
        return "together" if side["near"] == 1 else "quick answers"
    if side["join"] == side["before"] == -1 and side["near"] < 1:
        return "in turn"
    return "no sign"


def show(name, r):
    f = lambda k: "%.2f (%.2f to %.2f)" % r[k]
    print(f"{name}: starts {r['starts']} | join {f('join')} | near {f('near')}, {r['near counts'][0]} of "
          f"{r['near counts'][1]:.1f} | before {f('before')} | after {f('after')} | pause {f('pause')} | "
          f"{r['label'].upper()}", flush=True)


# ---------------------------------------------------------------- made-up whales

def shape(root):
    """T-2357's planted worlds use the clusters, active times, gaps and coda lengths of S19A."""
    data, _ = NEAR.load(root)
    kept = {}
    for t, cs in data.items():
        c = NEAR.clusters(NEAR.screen(cs)[0])
        if c:
            kept[t] = c
    return NEAR.prepare(kept)


def made_up(rng, jobs, pools, kind, p):
    """{date: calls}. none, busy: no link; quick: T-2357's answers to a start; together: starts drawn
    together; turn: answers to an END, and nobody starts into a call."""
    out = collections.defaultdict(list)
    for tag, a, b, voices in jobs:
        ids = {v: 0 if v == "w" else i + 1 for i, (v, _, _) in enumerate(voices)}
        if kind in ("none", "quick", "together"):
            w = NEAR.plant(rng, (tag, a, b, voices), pools, {"quick": "answer"}.get(kind, "together"),
                           0.15 if kind == "quick" else 0.0, 1.0, 0 if kind == "none" else p, 0 if kind == "none" else p)
        else:
            w = own_world(rng, (tag, a, b, voices), pools, kind, p)
        out[tag] += [(ids[v], s, e) for v, s, e in w]
    return {t: sorted(c, key=lambda x: (x[1], x[0])) for t, c in out.items()}


def own_world(rng, job, pools, kind, p):
    tag, a, b, voices = job
    edge, busy, turn = a, [], kind.endswith("turn")
    while edge < b:                       # busy minutes: 15 to 60 s in which all call faster or slower
        n = rng.uniform(15, 60)
        busy.append((edge, rng.choice((0.6, 1.6)) if kind.startswith("busy") else 1.0))
        edge += n
    speed = lambda t: busy[max(0, bisect.bisect_right(busy, (t, 9)) - 1)][1]
    st8 = {}
    for v, s, e in voices:
        s, e = (min(max(x + rng.uniform(-5, 5), a), b) for x in (s, e))
        st8[v] = dict(role="w" if v == "w" else "o", hi=max(s, e), lo=min(s, e), own=min(s, e), ans=math.inf, busy=-math.inf)
    out, end = [], -math.inf
    while True:
        t, v = min((min(q["own"], q["ans"]), v) for v, q in st8.items())
        if t == math.inf:
            return out
        q = st8[v]
        if t > q["hi"]:
            q["own"], q["ans"] = (math.inf if q["own"] == t else q["own"]), math.inf
            continue
        if t < q["busy"]:                 # still calling: the answer is lost
            q["ans"] = math.inf
            continue
        if turn and t < end and rng.random() < POLITE:    # somebody is calling: wait for the end
            q["own"], q["ans"] = end + 0.1 + rng.expovariate(1 / 1.0), math.inf
            continue
        gaps, durs, _ = pools[tag, q["role"]]
        d = rng.choice(durs)
        out.append((v, t, t + d))
        q["own"], q["ans"] = t + max(rng.choice(gaps) * speed(t), d + 0.05), math.inf
        end, q["busy"] = max(end, t + d), t + d
        if turn:
            for u, r in st8.items():
                if u != v and r["lo"] <= t <= r["hi"] and rng.random() < p:
                    r["ans"] = min(r["ans"], t + d + 0.1 + rng.expovariate(1 / 0.8))


CTX = {}


def world(args):
    kind, p, k = args
    jobs, pools = CTX["shape"]
    r = measure(made_up(random.Random(f"{kind}-{p}-{k}"), jobs, pools, kind, p), seed=str(k))
    return {x: r[x] for x in ("join", "near", "pause", "before", "after", "starts", "label", "labels", "near counts")}


def worlds(root, spec, n, first, procs):
    CTX["shape"] = shape(root)
    kind, p = (spec.split(":") + ["0"])[:2]
    with mp.get_context("fork").Pool(procs) as pool:
        res = pool.map(world, [(kind, float(p), k) for k in range(first, first + n)], chunksize=2)
    c = collections.Counter(r["label"] for r in res)
    med = lambda k: "%.2f (%.2f to %.2f)" % ((st.median(r[k][0] for r in res),) + interval([r[k][0] for r in res]))
    side = lambda k: "above 1 in %d, below 1 in %d" % (sum(r[k][1] > 1 for r in res), sum(r[k][2] < 1 for r in res))
    print(f"{spec}: {n} worlds, " + ", ".join(f"{k} {v}" for k, v in c.most_common()) + " | " +
          " | ".join(f"{k} {med(k)}, {side(k)}" for k in ("join", "before", "near", "pause")), flush=True)
    for i, q in enumerate((0.95, 0.98, 0.99)):
        print("     labels at", q, dict(collections.Counter(r["labels"][i] for r in res)), flush=True)


# ---------------------------------------------------------------- the known callers

def scale_of(groups, coda=CODA):
    return coda / st.median(e - s for g in groups for v in g["voices"].values() for s, e in v)


def sets_of(groups, scale):
    return {g["name"]: group_calls(g, scale) for g in groups}


def stranger(args):
    name, k = args
    groups, scale = CTX["groups"][name]
    rng = random.Random(f"strangers-{name}-{k}")
    order = groups[:]
    rng.shuffle(order)
    d = {g["name"]: group_calls(g, scale, order[(i + 1) % len(order)], rng) for i, g in enumerate(order)}
    r = measure(d, seed=str(k))
    return name, r["label"], r["join"][0], r["near"][0], r["pause"][0]


def job(args):
    name, what = args
    groups, scale = CTX["groups"][name]
    if what == "main":
        return args, measure(sets_of(groups, scale), detail=True)
    if what in ("half", "double"):
        return args, measure(sets_of(groups, scale * (0.5 if what == "half" else 2)))
    if what == "beat":        # own start-to-start gap instead of call length
        gap = st.median(b[0] - a[0] for g in groups for v in g["voices"].values() for a, b in zip(v, v[1:]))
        return args, measure(sets_of(groups, CTX["whale gap"] / gap))
    return args, measure({g["name"]: group_calls(g, scale) for g in [groups[int(what)]]})


def load_all(root):
    CTX["groups"], notes = {}, {}
    for k, (f, _) in readers.KINDS.items():
        g, n = f(root)
        CTX["groups"][k] = g, scale_of(g)
        notes[k] = n
    data, _ = NEAR.load(root)
    d = [c.end - c.start for cs in data.values() for c in cs]
    g = []
    for cs in data.values():
        for t, _, _ in NEAR.clusters(NEAR.screen(cs)[0]):
            by = collections.defaultdict(list)
            for c in t:
                by[c.voice].append(c.start)
            g += [y - x for s in by.values() for x, y in zip(s, s[1:]) if y > x]
    CTX["whale gap"] = st.median(g)
    assert round(st.median(d), 3) == CODA
    return notes, st.median(d)


def counts(root):
    notes, coda = load_all(root)
    print(f"whales: median coda {coda:.3f} s, median own start to start {CTX['whale gap']:.2f} s")
    for k, (g, s) in CTX["groups"].items():
        c = sets_of(g, s)
        n = sorted(sum(x[0] == 0 for x in v) for v in c.values())
        o = sorted(sum(x[0] != 0 for x in v) for v in c.values())
        gap = st.median(b[0] - a[0] for x in g for v in x["voices"].values() for a, b in zip(v, v[1:])) * s
        print(f"{k}: {len(g)} groups, one second of theirs = {s:.3f} whale seconds, own start to start {gap:.1f} "
              f"whale s, used calls of the animal under test {sum(n)} ({n[0]} to {n[-1]} per group), of others "
              f"{sum(o)} ({o[0]} to {o[-1]}); {notes[k]}")


def whales():
    """Published counts only: T-737's ratio, and T-2357's counts by date from its output file."""
    import re
    per = {}
    for x in open(os.path.join(UP, "answer-or-together", "output.txt")):
        m = re.match(r"  (\S+ sw\w+) L 0.15: near (\d+) / ([\d.]+) = \S+; before (\d+) / ([\d.]+)", x)
        if m:
            per[m.group(1)] = [float(v) for v in m.groups()[1:]]
    names, rng = sorted(per), random.Random("whales")
    draws = [[rng.choice(names) for _ in names] for _ in range(BOOT)]
    r = lambda d, i: sum(per[t][i] for t in d) / sum(per[t][i + 1] for t in d)
    print(f"whales 2014-2016, published: {len(per)} dates | join 2.54 (2.06 to 3.13) | " + " | ".join(
        f"{k} {r(names, i):.2f}, 95% " + "%.2f to %.2f" % interval([r(d, i) for d in draws]) +
        ", 98%% %.2f to %.2f" % interval([r(d, i) for d in draws], 0.98)
        for k, i in (("near", 0), ("before", 2))) + " | pause 0.78 (0.63 to 0.96)")


def score(root, procs, strangers):
    whales()
    load_all(root)
    todo = [(k, w) for w in ("main", "half", "double", "beat") for k in CTX["groups"]]
    todo += [("tree frogs", str(i)) for i in range(4)]
    with mp.get_context("fork").Pool(procs) as pool:
        for (k, w), r in pool.imap(job, todo):
            show(f"{k}, {w}", r)
            if w == "main":
                print("   near by group:", r["groups"])
        res = collections.defaultdict(list)
        for x in pool.imap_unordered(stranger, [(k, i) for k in CTX["groups"] if k != "tree frogs" for i in range(strangers)]):
            res[x[0]].append(x[1:])
    for k, v in res.items():
        print(f"strangers, {k}: {dict(collections.Counter(x[0] for x in v))}, median join "
              f"{st.median(x[1] for x in v):.2f}, near {st.median(x[2] for x in v):.2f}, pause {st.median(x[3] for x in v):.2f}")


# ---------------------------------------------------------------- checks

def test(root):
    rng = random.Random(5)
    jobs, pools = shape(root)
    w = made_up(rng, jobs[:12], pools, "together", 0.3)
    rows = [r for i, (g, c) in enumerate(w.items()) for r in rows_of(c, g, 10 ** 6 * i)]
    dates = {g: g for g in w}
    ivs, _, ctx, _ = JOIN.build(rows, dates, set())
    D = JOIN.design(ivs, JOIN.risk_sets(ivs), {t: JOIN.tag_lists(c["group"], set()) for t, c in ctx.items()})
    assert max(abs(a - b) for a, b in zip(JOIN.fit(D, JOIN.FULL), newton(JOIN.proj(D, JOIN.FULL), 5)[0])) < 1e-8
    ivs, _, ctx = OWN.build(rows, dates, set())
    D = OWN.design(ivs, OWN.risk_sets(ivs), {t: OWN.ends_index(c["group"]) for t, c in ctx.items()},
                   {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1) for t, c in ctx.items()})
    P = [(g, list(collections.Counter(X).items()), X[k]) for g, X, k in D]
    assert max(abs(a - b) for a, b in zip(OWN.fit(D, OWN.FULL), newton(P, 3)[0])) < 1e-8
    # nobody overlaps itself; in a turn world nobody starts into a call
    w = made_up(rng, jobs, pools, "turn", 0.3)
    for c in w.values():
        by = collections.defaultdict(list)
        for v, s, e in c:
            by[v].append((s, e))
        assert all(a[1] <= b[0] for s in by.values() for a, b in zip(s, s[1:]))
    c = [(0, 0.0, 1.0), (1, 5.0, 6.0), (0, 9.0, 10.0)] + [(0, 20.0 + i, 20.5 + i) for i in range(300)]
    assert sum(x[0] == 0 for x in cut(c)) == FOCAL_MAX
    g = dict(name="x", voices={7: [(0, 1), (4, 5), (9, 10)], 8: [(2, 3)]})
    assert group_calls(g, 2.0)[0] == (0, 0, 2) and len(group_calls(g, 2.0)) == 4
    print("tests passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--worlds")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    if a.test:
        test(a.root)
    if a.counts:
        counts(a.root)
    if a.worlds:
        worlds(a.root, a.worlds, a.n, a.first, a.procs)
    if a.score:
        score(a.root, a.procs, 40)
