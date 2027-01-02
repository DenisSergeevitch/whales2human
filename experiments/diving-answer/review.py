"""Corrections asked for in review of #4416, written after the score. Public files only. Rules as in plan.md, except where a line says so.
  uv run --no-project --with numpy python -I review.py score S19A.csv retag_context.csv calls.csv
  uv run --no-project --with numpy python -I review.py power S19A.csv retag_context.csv        about 7 minutes on 3 processors
calls.csv is experiments/dive-call-labels/calls.csv (T-3036)."""
import csv, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
import numpy as np
IC = ["ICI%d" % i for i in range(1, 41)]
MONTH = {"מרץ": "03", "מאי": "05"}

def load(table, context):
    ctx = {int(r["row"]): r for r in csv.DictReader(open(context))}
    own, oth, every, date = defaultdict(list), defaultdict(list), defaultdict(set), {}
    for k, r in enumerate(csv.DictReader(open(table, encoding="utf-8-sig")), 2):
        t, tag, f = float(r["TsTo"]), r["Tag"], float(r["Focal"] or -1); every[tag].add(t)
        d, m, y = r["Date"].split("-"); date[tag] = "-".join((y, MONTH.get(m, m), d))
        c = (t, int(float(r["nClicks"] or 0)), np.array([float(r[i] or 0) for i in IC]), k, r["Name"].strip().upper())
        if f == 1: own[tag].append(c)
        elif f == 0: oth[tag].append(c)
    use = {t: [c for c in v if c[3] in ctx and ctx[c[3]]["dual_credit"] == "0" and ctx[c[3]]["motion"] == "ok"] for t, v in own.items()}
    tags = sorted(t for t in use if use[t]); X, O, LO, HI = [], [], [], []
    for i, tag in enumerate(tags):
        A = sorted(every[tag]); cut = [0] + [j for j in range(1, len(A)) if A[j] - A[j - 1] > 60] + [len(A)]
        for a, b in zip(cut, cut[1:]): LO.append(A[a] + i * 1e6); HI.append(A[b - 1] + i * 1e6)
        for c in use[tag]: X.append((c[0] + i * 1e6, c[4] if c[4] not in ("", "NAN", "UNKNOWN", "UNK", "0") else "tag " + tag, float(ctx[c[3]]["vertical_ms"]) > .2, tag, date[tag], c[3]))
        W = own[tag]; seen = set()
        for c in oth[tag]:
            near = [w for w in W if abs(w[0] - c[0]) < 2]; gap = min((abs(w[0] - c[0]) for w in near), default=9.)
            like = min((np.abs(w[2] - c[2]).max() for w in near if w[1] == c[1]), default=9.)      # greatest difference of any gap to a wearer call of as many clicks
            twin = "start" if gap < .001 else "gaps" if like < .01 else "repeat" if c[0] in seen else ""
            if not twin: seen.add(c[0])
            O.append((c[0] + i * 1e6, twin, gap, like, any(w[1] == c[1] and abs(w[0] - c[0]) < .3 for w in W)))
    G = dict(lo=np.array(LO), hi=np.array(HI), x=np.array([r[0] for r in X]), down=np.array([r[2] for r in X]), who=np.array([r[1] for r in X]), tag=np.array([r[3] for r in X]), date=np.array([r[4] for r in X]), row=np.array([r[5] for r in X]), O=O, wear=np.sort([c[0] + i * 1e6 for i, t in enumerate(tags) for c in own[t]]))
    G["ox"] = np.array([o[0] for o in O if not o[1]]); G["os"] = np.searchsorted(G["lo"], G["ox"], "right") - 1; G["xs"] = np.searchsorted(G["lo"], G["x"], "right") - 1
    return G

def turn(ox, os, G, g, pad):
    """every stretch turned round by its own amount, on a circle from its first to its last marked call plus pad"""
    L = (G["hi"] - G["lo"])[os] + pad + 1e-9; a = G["lo"][os]
    return a + (ox - a + g.random(len(G["lo"]))[os] * L) % L

def near(o, wear, h):
    i = np.searchsorted(wear, o); return np.minimum(np.abs(o - wear[np.clip(i, 0, len(wear) - 1)]), np.abs(o - wear[np.clip(i - 1, 0, None)])) < h

SCORES = ["4 s after (gate 1)", "10 s after minus 10 s before (gate 2)", "4 s before", "4 to 10 s after", "4 to 10 s before"]
def counts(x, o):
    o = np.sort(o); f = lambda z, side: np.searchsorted(o, x + z, side)
    a4, a10, a0, b0, b4, b10 = f(4, "right"), f(10, "right"), f(0, "right"), f(0, "left"), f(-4, "left"), f(-10, "left")
    return np.stack([a4 - a0, (a10 - a0) - (b0 - b10), b0 - b4, a10 - a4, b4 - b10])

def panel(G, m=None, weight="both"):
    """whales with 5 calls of both kinds: matrix that gives diving minus other calls, and the weights"""
    m = np.ones(len(G["x"]), bool) if m is None else m; A, v, k = [], [], []
    for w in sorted(set(G["who"])):
        d, o = m & G["down"] & (G["who"] == w), m & ~G["down"] & (G["who"] == w); a, b = d.sum(), o.sum()
        if a >= 5 and b >= 5: A.append(d / a - o / b); v.append(a * b / (a + b) if weight == "both" else a + b if weight == "all" else 1); k.append(w)
    v = np.sqrt(np.array(v, float)); return np.array(A), v / v.sum(), k

def gate(Y, A, v):
    """Y: calls of others per cue, the first row as recorded, the rest turned round"""
    S = Y @ A.T; e = S[0] - S[1:].mean(0); t = S[1:] @ v; m = e @ v; lo = (m - e * v) / (1 - v)
    p = (1 + (t >= S[0] @ v - 1e-12).sum()) / len(S); two = (1 + (np.abs(t - t.mean()) >= abs(m) - 1e-12).sum()) / len(S)
    return dict(m=m, p=p, two=two, e=e, lo=lo, equal=e.mean(), ok=bool(p <= .05 and lo.min() > 0 and e.mean() > 0))

def stack(G, ox, os, g, pad, n, x=None, zone=0.):
    x = G["x"] if x is None else x; keep = lambda o: o[~near(o, G["wear"], zone)] if zone else o
    return np.stack([counts(x, keep(ox))] + [counts(x, keep(turn(ox, os, G, g, pad))) for _ in range(n)]).astype(float)

def show(G, Y, A, v, k, which=range(5), indent="  "):
    g = np.random.default_rng(2)
    for i in which:
        r = gate(Y[:, i], A, v); j = g.integers(0, len(k), (10000, len(k))); b = (r["e"][j] * v[j]).sum(1) / v[j].sum(1)
        print("%s%-38s %+.3f (whales drawn %+.3f to %+.3f) p %.3f two-sided %.3f, above 0 in %d of %d whales, without each whale %+.3f to %+.3f" % (indent, SCORES[i], r["m"], *np.percentile(b, [2.5, 97.5]), r["p"], r["two"], (r["e"] > 0).sum(), len(k), r["lo"].min(), r["lo"].max()))

def by_date(G, E, n=4000):
    """whole dates drawn anew with all their tags; whales, the rule of 5 calls and the weights worked out again in every draw. E: excess per cue"""
    ds = sorted(set(G["date"])); g = np.random.default_rng(3); T = {}
    for i, d in enumerate(ds):
        for w in set(G["who"][G["date"] == d]):
            for q in (0, 1): m = (G["date"] == d) & (G["who"] == w) & (G["down"] == bool(q)); T.setdefault((w, q), np.zeros((len(ds), 6)))[i] = np.r_[m.sum(), E[:, m].sum(1)]
    ws = sorted({w for w, _ in T}); z = np.zeros((len(ds), 6)); D, N = (np.stack([T.get((w, q), z) for w in ws]) for q in (1, 0)); out, k = [], []
    for _ in range(n):
        c = np.bincount(g.integers(0, len(ds), len(ds)), minlength=len(ds)); a, b = np.einsum("wdk,d->wk", D, c), np.einsum("wdk,d->wk", N, c)
        ok = (a[:, 0] >= 5) & (b[:, 0] >= 5); a, b = a[ok], b[ok]; v = np.sqrt(a[:, 0] * b[:, 0] / (a[:, 0] + b[:, 0])); k.append(ok.sum())
        out.append((v[:, None] * (a[:, 1:] / a[:, :1] - b[:, 1:] / b[:, :1])).sum(0) / v.sum())
    return np.percentile(out, [2.5, 97.5], axis=0), np.percentile(k, [2.5, 97.5])

def score(table, context, calls):
    G = load(table, context); N = 10000; g = np.random.default_rng(1); A, v, k = panel(G); d = G["down"]
    print("1. WHAT IS COUNTED")
    print("usable wearer calls %d, diving %d, on %d tags and %d dates; in the %d whales of the score %d and %d" % (len(d), d.sum(), len(set(G["tag"])), len(set(G["date"])), len(k), np.isin(G["who"], k).sum(), (d & np.isin(G["who"], k)).sum()))
    have = np.isin(np.arange(len(G["lo"])), G["os"]); print("stretches of calling %d; with a call of another whale %d; the other %d hold %d usable wearer calls, %d of them diving" % (len(have), have.sum(), (~have).sum(), (~have[G["xs"]]).sum(), (d & ~have[G["xs"]]).sum()))
    c = Counter(o[1] for o in G["O"]); print("calls of others on these tags %d: left out %d with the start of a wearer call, %d with its clicks and gaps, %d second rows of one start" % (len(G["O"]), c["start"], c["gaps"], c["repeat"]))
    lab = {int(r["row"]): r["label"] for r in csv.DictReader(open(calls)) if r["how"] == "tag" and r["row"]}; mine = set(G["row"][d].tolist()); theirs = {r for r, l in lab.items() if l == "diving"}
    print("diving calls here %d, in T-3036 %d, in both %d; labels of T-3036: %s" % (len(mine), len(theirs), len(mine & theirs), dict(Counter(lab.values())))); miss = mine - theirs
    print("the %d diving calls that only we count, by tag: %s" % (len(miss), dict(Counter(G["tag"][np.isin(G["row"], list(miss))].tolist()))))
    y = np.sort(G["wear"]); n = np.searchsorted(y, G["x"][d], "right"); z = y[np.clip(n, 0, len(y) - 1)] - G["x"][d]; z = z[(z > 0) & (z <= 60)]
    print("wait from a diving call to the wearer's next call, where it comes within 60 s: middle %.1f s, middle half %.1f to %.1f s, %d calls" % (np.median(z), *np.percentile(z, [25, 75]), len(z)))
    print("weights, root of n1*n2/(n1+n2):", ", ".join("%s %.2f" % z for z in zip(k, v)))
    print("\n2. BOTH READINGS OF THE CIRCLE. The programs added 4 s after the last call of a stretch; the plan did not say so")
    Y = {p: stack(G, G["ox"], G["os"], g, p, N) for p in (4., 0.)}
    for p in Y: print(" circle %s" % ("with 4 s added (as scored)" if p else "from the first to the last call")); show(G, Y[p], A, v, k)
    print("\n3. OTHER WEIGHTS, 4 s added")
    for n, w in (("root of all usable calls, as the plan reads", "all"), ("every whale alike", "one")): print(" " + n); show(G, Y[4.], *panel(G, weight=w), which=(0, 1))
    print("\n4. SHARED DATES")
    for p in Y:
        q, n = by_date(G, Y[p][0] - Y[p][1:].mean(0)); print(" whole dates drawn, %s: " % ("4 s added" if p else "nothing added") + "; ".join("%s %+.3f to %+.3f" % (SCORES[i], *q[:, i]) for i in range(5)) + "; whales in a draw %d to %d" % tuple(n))
    n = Counter(G["tag"].tolist()); best = {max((n[t], t) for t in set(G["tag"][G["date"] == x]))[1] for x in set(G["date"])}
    print(" one view, the tag with most usable calls on each date"); one = np.isin(G["tag"], list(best))
    for p in Y: print("  %s" % ("4 s added" if p else "nothing added")); show(G, Y[p], *panel(G, one), which=(0, 1, 2), indent="   ")
    for i in (0, 1, 2):
        z = {x: gate(Y[4.][:, i], *panel(G, G["date"] != x)[:2]) for x in sorted(set(G["date"]))}; print(" %s without each date %+.3f to %+.3f; without 2015-04-01 %+.3f p %.3f" % (SCORES[i], min(r["m"] for r in z.values()), max(r["m"] for r in z.values()), z["2015-04-01"]["m"], z["2015-04-01"]["p"]))
    r = gate(Y[0.][:, 1], *panel(G, G["date"] != "2015-04-01")[:2]); print(" gate 2, nothing added, without 2015-04-01 %+.3f p %.3f" % (r["m"], r["p"]))
    print("\n5. 4 TO 10 s AFTER: OVERLAP AND DUPLICATES (exploratory, looked at after the score)")
    for h in (.3, .6, 1.):
        far = ~near(G["ox"], G["wear"], h); print(" calls of others that start within %.1f s of any wearer call left out: %d of %d" % (h, (~far).sum(), len(far)))
        print("  left out before turning"); show(G, stack(G, G["ox"][far], G["os"][far], g, 4., 2000), A, v, k, which=(0, 1, 3, 4), indent="   ")
        print("  left out as recorded and again after every turn"); show(G, stack(G, G["ox"], G["os"], g, 4., 2000, zone=h), A, v, k, which=(0, 1, 3, 4), indent="   ")
    U = [o for o in G["O"] if not o[1]]
    for name, bad in [("as many clicks as a wearer call within 2 s, every gap within %d ms" % ms, np.array([o[3] < ms / 1000 for o in U])) for ms in (20, 50)] + [("as many clicks as a wearer call that starts within 0.3 s", np.array([o[4] for o in U]))]:
        print(" possible duplicates left out, %s: %d" % (name, bad.sum())); show(G, stack(G, G["ox"][~bad], G["os"][~bad], g, 4., 2000), A, v, k, which=(0, 1, 3, 4), indent="   ")

def study(a):
    """A made-up study. Others turned round first. Then every wearer call gets an answer with chance N(.10, .05), and a diving call one more with chance N(q, q/2), drawn per whale and cut to 0..1.
    An answer is an added call, 1 to 8 s later (lognormal, middle 3 s). It stays in the stretch of the call it answers; 'moved' repeats the old error, which put it in the nearest earlier stretch that has calls of others."""
    kind, q, pad, moved, seed = a; G, A, v = GG; g = np.random.default_rng(seed); x, xs = G["x"], G["xs"]; ws, w = np.unique(G["who"], return_inverse=True)
    ox, os = turn(G["ox"], G["os"], G, g, pad), G["os"]; wait = lambda n: np.clip(g.lognormal(np.log(3), .5, n), 1, 8)
    b = np.clip(g.normal(.1, .05, len(ws)), 0, 1)[w]; m = (np.clip(g.normal(q, .5 * q, len(ws)), 0, 1) if q < 1 else np.ones(len(ws)))[w]
    h = np.flatnonzero(g.random(len(x)) < b); new, ns = [x[h] + wait(len(h))], [xs[h]]
    if kind == "answer": h = np.flatnonzero(G["down"] & (g.random(len(x)) < m)); new.append(x[h] + wait(len(h))); ns.append(xs[h])
    if kind == "mood": h = np.flatnonzero(G["down"] & (g.random(len(x)) < 2 * q)); new.append(x[h] + g.choice([-1, 1], len(h)) * wait(len(h))); ns.append(xs[h])
    new, ns = np.concatenate(new), np.concatenate(ns)
    if moved: u = np.unique(G["os"]); ns = u[np.clip(np.searchsorted(G["lo"][u], new, "right") - 1, 0, None)]
    Y = stack(G, np.r_[ox, new], np.r_[os, ns], g, pad, 200); r1, r2 = gate(Y[:, 0], A, v), gate(Y[:, 1], A, v); r3 = gate(Y[:, 1], A, np.ones(len(v)) / len(v))
    return r1["ok"], r1["ok"] and r2["ok"], r3["ok"], r1["m"], r2["m"]

def init(*files):
    global GG
    G = load(*files); A, v, _ = panel(G); GG = (G, A, v)

def power(*files):
    R = 1000; J = [("nothing", 0., 4., 0), ("answer", .1, 4., 0), ("answer", .25, 4., 0), ("answer", .5, 4., 0), ("answer", 1., 4., 0), ("mood", .25, 4., 0), ("nothing", 0., 0., 0), ("answer", .1, 0., 0), ("answer", .25, 0., 0), ("answer", .1, 4., 1), ("answer", .25, 4., 1)]
    print("%d made-up studies a row, 200 turns each. Share that passes.\n%-9s %5s %8s %-22s %7s %10s %13s %12s %12s" % (R, "kind", "q", "circle", "answers in", "gate 1", "both gates", "first design", "mean gate 1", "mean gate 2"))
    with Pool(3, init, files) as pool:
        for i, j in enumerate(J):
            r = np.array(pool.map(study, [j + (10000 * i + s,) for s in range(R)], chunksize=20), float).mean(0)
            print("%-9s %5.2f %8s %-22s %7.3f %10.3f %13.3f %+12.3f %+12.3f" % (j[0], j[1], "+%d s" % j[2], "another stretch (old)" if j[3] else "their own stretch", *r), flush=True)

if __name__ == "__main__": (score if sys.argv[1] == "score" else power)(*sys.argv[2:])
