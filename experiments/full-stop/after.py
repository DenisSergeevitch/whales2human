#!/usr/bin/env python3
"""Counted after the answer: why the two low marks differ, whether the kinds of end are mixed up, and what stands around the rows. Nothing here changes the answer.

    python3 after.py ROWS.csv PAIRS.csv ROWS-3086.csv PAIRS-3086.csv TOGETHER.csv PARTS.csv ENDS.csv CLEAN.csv > after.txt
    python3 after.py together KEEP > TOGETHER.csv                    these two need what hear.py has kept
    python3 after.py parts KEEP > PARTS.csv

The files with 3086 in their names come from near.py, too, with the voices of T-3086. ENDS.csv comes from ends.py, CLEAN.csv from clean.py.
TOGETHER.csv: pairs of rows that sound at the same time, drawn as in near.py, but without the rows of the table of T-3250 that repeat a louder one. both: for how many seconds. inside: clicks of the one that lie inside the other, the smaller of the two numbers. level: dB over the noise of the fainter one. paces: the larger pace divided by the smaller one, each the middle gap of its row while both sound. alike, clear: with our voice; alike_3086, clear_3086: with the voice of T-3086, which ends at a delay of 6.6 ms and not at 13.2. clear is the product of the two clearnesses.
PARTS.csv: the same likeness for the single parts of our voice. alike and clear are sums over the pairs (up to 60 of a kind from each stretch, up to 8 rows for halves), the likeness is the one divided by the other.
The ranges here are from 4,000 draws of encounters. Those of `left` and of "is anybody heard at all" have longer arms, as in score.py."""
import collections, csv, glob, pathlib, pickle, sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import score as S
STEPS = (.6, 1, 1.5, 2, 3, 5, 10, 20, 30)                                # s


def together(keep):
    import near as N, voice as V
    w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow("deployment stretch both inside level paces alike clear alike_3086 clear_3086".split())

    def pace(r, first, last): t = r["t"]; g = np.diff(t); q = g[(t[1:] >= first - .15) & (t[:-1] <= last + .15)]; return float(np.median(q if len(q) > 1 else g))
    for f in sorted(glob.glob(keep + "/*.pkl")):
        Q = [r for r in N.usable(pickle.load(open(f, "rb"))["rows"]) if r["level"] >= N.LOUD]; G = []
        for i, a in enumerate(Q):
            for b in Q[i + 1:]:
                both = min(a["t"][-1], b["t"][-1]) - b["t"][0]
                if both <= N.BOTH or N.shadow(a, b): continue
                x, y = (tuple(map(N.old, r["letters"])) for r in (a, b)); inside = min(((b["t"] >= a["t"][0]) & (b["t"] <= a["t"][-1])).sum(), ((a["t"] >= b["t"][0]) & (a["t"] <= b["t"][-1])).sum())
                p, q = (pace(r, b["t"][0], min(a["t"][-1], b["t"][-1])) for r in (a, b)); G.append([f"{both:.2f}", inside, f"{min(a['level'], b['level']):.1f}", f"{max(p, q) / min(p, q):.2f}", *(f"{v:.4f}" for v in (V.alike(a["v"], b["v"]), a["clear"] * b["clear"], V.alike(x, y), V.clear(x) * V.clear(y)))])
        name = pathlib.Path(f).stem
        for i in sorted(np.random.default_rng(1).permutation(len(G))[:60]): w.writerow([name.rsplit("_", 3)[0], name, *G[i]])


PARTS = {"all": (("outline", 1.6, 13.2), ("wave", .1, 13.2)), "outline at 1.6 to 6.6 ms": (("outline", 1.6, 6.6),), "outline at 6.6 to 13.2 ms": (("outline", 6.6, 13.2),), "wave at .1 to 1.6 ms, the pitch": (("wave", .1, 1.6),), "wave at 1.6 to 6.6 ms": (("wave", 1.6, 6.6),), "wave at 6.6 to 13.2 ms": (("wave", 6.6, 13.2),)}


def parts(keep):
    import near as N, voice as V
    grid = np.arange(*V.OUTLINE, V.GRID); total = collections.defaultdict(lambda: np.zeros(3))

    def split(T, fs):
        """the parts of a voice, made as in voice.py"""
        T = np.asarray(T, "f8"); a = np.fft.irfft(np.abs(np.fft.rfft(T, 2 * len(T))) ** 2)[:len(T)]; a = a / a[0]; i, j = int((V.OUTLINE[0] - 1e-4) * fs), int((V.OUTLINE[1] + 1e-4) * fs); A = a[i:j]; X = np.fft.fft(np.r_[A, np.zeros(len(A))]); m = len(X); X[m // 2 + 1:] = 0; X[1:m // 2] *= 2
        e = np.abs(np.fft.ifft(X))[:len(A)]; k = np.hanning(9); e = np.interp(grid, np.arange(i, j) / fs, np.convolve(e, k / k.sum(), "same")); o = {}
        for name, P in PARTS.items():
            v = [(lambda q: V.unit(q - q.mean()))(e[(grid >= x / 1e3) & (grid < y / 1e3)]) if what == "outline" else V.unit(a[int(x / 1e3 * fs):int(y / 1e3 * fs)]) for what, x, y in P]; o[name] = np.concatenate(v) / np.sqrt(len(v))
        return o
    for f in sorted(glob.glob(keep + "/*.pkl")):
        A = [r for r in N.usable(pickle.load(open(f, "rb"))["rows"]) if r["level"] >= N.LOUD]; G = collections.defaultdict(list); lot = np.random.default_rng(1)
        for i, a in enumerate(A):
            for j in range(i + 1, len(A)):
                b = A[j]; lag = b["t"][0] - a["t"][-1]
                if N.APART[0] <= lag < N.APART[1]: G["minutes apart"].append((i, j))
                elif .6 <= lag < 3: G["next to each other, .6 to 3 s"].append((i, j))
                elif lag < 0 and min(a["t"][-1], b["t"][-1]) - b["t"][0] > N.BOTH and not N.shadow(a, b): G["at the same time"].append((i, j))
        G = {k: [v[q] for q in sorted(lot.permutation(len(v))[:60])] for k, v in G.items()}; W = {i: [split(x, A[i]["fs"]) for x in A[i]["voice"]] for i in {i for v in G.values() for p in v for i in p}}; half = [[split(q, r["fs"]) for v in r["halves"] for q in v] for r in [r for r in A if r["halves"] and None not in r["halves"]][:8]]
        for name in PARTS:
            d = lambda x, y: float(x[name] @ y[name]); c = lambda w: max(0., d(*w))
            for k, v in G.items():
                for i, j in v: total[name, k] += (d(W[i][0], W[j][1]) + d(W[i][1], W[j][0])) / 2, np.sqrt(c(W[i]) * c(W[j])), 1
            for h in half: total[name, "halves of one row"] += (d(h[0], h[3]) + d(h[1], h[2])) / 2, np.sqrt(c(h[:2]) * c(h[2:])), 1
    w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow("part rows pairs alike clear".split())
    for (name, k), v in total.items(): w.writerow([name, k, int(v[2]), f"{v[0]:.3f}", f"{v[1]:.3f}"])


def means(slow, pace, low):
    """own rows after and before slow ends, after and before ends at full pace: the four numbers whose quotient is `left`"""
    P = collections.defaultdict(lambda: np.zeros(6))
    for j, V in ((0, slow), (3, pace)):
        for r in V: P[r["place"]][j:j + 3] += S.own(r, "after", low), S.own(r, "before", low), 1
    P = np.array([p for p in P.values() if p[2] and p[5]]); w = P[:, 2] * P[:, 5] / (P[:, 2] + P[:, 5]); return [float((w * P[:, j] / P[:, k]).sum() / w.sum()) for j, k in ((0, 2), (1, 2), (3, 5), (4, 5))]


def spread(P, stat, rng, draws=4000):
    """value and 95% range of stat over draws of encounters; P: one row of sums for each encounter"""
    P = np.array(P); X = stat(rng.multinomial(len(P), np.ones(len(P)) / len(P), draws) @ P); return (float(stat(P.sum(0)[None])[0]), *np.nanpercentile(X, [2.5, 97.5]))


def told(v): return f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f})"


def same_stretches(rows, pairs, rng):
    """how alike rows are in the very same stretches: at the same time, all rows 3 to 10 s from a row of the table, the whale's own included, and minutes apart. A stretch has the same weight in all three: that of its rows at the same time"""
    R, _ = S.load(rows); of = {(r["deployment"], r["file"]): r["encounter"] for r in R}; X = collections.defaultdict(lambda: np.zeros(6))
    for r in csv.DictReader(open(pairs)):
        if r["what"] != "halves" and (r["deployment"], r["file"]) in of: j = 0 if r["what"] == "together" else 4; X[r["deployment"], r["file"], int(r["stretch"])][j:j + 2] += float(r["alike"]), np.sqrt(float(r["clear_1"]) * float(r["clear_2"]))
    for r in R:
        for side in ("before", "after"): q = r[side]; q = q[(q[:, 0] > 3) & (q[:, 0] <= 10)]; X[r["deployment"], r["file"], int(float(r["start"]) // 240)][2:4] += q[:, 1].sum(), np.sqrt(r["clear"] * q[:, 2]).sum()
    G = collections.defaultdict(lambda: np.zeros(6)); n = 0
    for k, v in X.items():
        if v[1] > 0 and v[3] > 0 and v[5] > 0: w = v[1]; G[of[k[:2]]] += v[0], w, v[2] / v[3] * w, w, v[4] / v[5] * w, w; n += 1
    P = list(G.values()); part = lambda j: (lambda Y: Y[:, j] / Y[:, j + 1]); less = lambda i, j: (lambda Y: Y[:, i] / Y[:, i + 1] - Y[:, j] / Y[:, j + 1])
    print(f"    in the {n} stretches that hold all three, {len(P)} encounters: rows at the same time {told(spread(P, part(0), rng))}, all rows 3 to 10 s away {told(spread(P, part(2), rng))}, rows minutes apart {told(spread(P, part(4), rng))}"); print(f"    the first less the second {told(spread(P, less(0, 2), rng))}, the first less the third {told(spread(P, less(0, 4), rng))}")


def without(rows, pairs, apart, rng):
    """the same stretches once more, those with voices from clicks outside the time in which both rows sound (clean.py), and the control"""
    R, _ = S.load(rows); of = {(r["deployment"], r["file"]): r["encounter"] for r in R}; C = list(csv.DictReader(open(apart))); key = lambda r: (r["deployment"], r["file"], int(r["stretch"])); num = lambda r, a, c: np.array([float(r[a]), np.sqrt(float(r[c]))]); X = collections.defaultdict(lambda: np.zeros(8)); K = collections.defaultdict(lambda: np.zeros(4)); T = collections.defaultdict(lambda: np.zeros(4)); n = collections.Counter(r["kind"] for r in C)
    for r in C:
        v = np.r_[num(r, "alike", "clear"), num(r, "alike_apart", "clear_apart")]; e = of.get((r["deployment"], r["file"]), "none"); (T if r["kind"] == "together" else K)[e] += v
        if r["kind"] == "together": X[key(r)][:4] += v
    for r in csv.DictReader(open(pairs)):
        if r["what"] == "minutes" and key(r) in X: X[key(r)][6:8] += float(r["alike"]), np.sqrt(float(r["clear_1"]) * float(r["clear_2"]))
    for r in R:
        k = (r["deployment"], r["file"], int(float(r["start"]) // 240))
        if k in X:
            for side in ("before", "after"): q = r[side]; q = q[(q[:, 0] > 3) & (q[:, 0] <= 10)]; X[k][4:6] += q[:, 1].sum(), np.sqrt(r["clear"] * q[:, 2]).sum()
    G = collections.defaultdict(lambda: np.zeros(8)); m = 0
    for k, v in X.items():
        if min(v[1], v[3], v[5], v[7]) > 0: w = v[1]; G[of[k[:2]]] += v[0], w, v[2], v[3], v[4] / v[5] * w, w, v[6] / v[7] * w, w; m += 1
    part = lambda j: (lambda Y: Y[:, j] / Y[:, j + 1]); less = lambda i, j: (lambda Y: Y[:, i] / Y[:, i + 1] - Y[:, j] / Y[:, j + 1]); P, t, k = list(G.values()), list(T.values()), list(K.values())
    print(f"    Do the clicks of the one stand in the voice of the other? {n['together']} pairs, voices only from clicks outside the time in which both sound: {spread(t, part(2), rng)[0]:.2f} and not {spread(t, part(0), rng)[0]:.2f}, less by {told(spread(t, less(0, 2), rng))}")
    print(f"        the control, {n['control']} pairs of rows 3 to 10 s apart that lose as many clicks: {spread(k, part(2), rng)[0]:.2f} and not {spread(k, part(0), rng)[0]:.2f}, less by {told(spread(k, less(0, 2), rng))}")
    print(f"        in the {m} stretches that hold all kinds, {len(P)} encounters: at the same time {told(spread(P, part(0), rng))}, from these clicks only {told(spread(P, part(2), rng))}, all rows 3 to 10 s away {told(spread(P, part(4), rng))}, minutes apart {told(spread(P, part(6), rng))}"); print(f"        from these clicks only, less all rows 3 to 10 s away {told(spread(P, less(2, 4), rng))}, less rows minutes apart {told(spread(P, less(2, 6), rng))}")


def one_by_one(slow, pace, low, name):
    """what is left without any one of the 20 encounters with most slow ends, and if lots deal out the two kinds of end inside each encounter"""
    before, after = (lambda r: S.own(r, "before", low)), (lambda r: S.own(r, "after", low)); rng = np.random.default_rng(1); o = {}
    for e, _ in collections.Counter(r["place"] for r in slow).most_common(20): o[e[2]] = S.left([r for r in slow if r["place"] != e], [r for r in pace if r["place"] != e], after, before, rng, 1)[0]
    V = sorted(v for v in o.values() if np.isfinite(v)); print(f"    {name}: without any one of 20 encounters {V[0]:.2f} to {V[-1]:.2f}, and {len(o) - len(V)} times no number. Without encounter 77: " + told(S.left([r for r in slow if r["encounter"] != "77"], [r for r in pace if r["encounter"] != "77"], after, before, np.random.default_rng(20261230))))
    P = collections.defaultdict(list); [P[r["place"]].append((after(r), before(r), k)) for k, Q in ((1, slow), (0, pace)) for r in Q]; P = [np.array(v) for v in P.values() if 0 < sum(x[2] for x in v) < len(v)]; T = []
    for _ in range(2000):
        D = np.zeros(4)
        for v in P: k = rng.permutation(v[:, 2]) > 0; n, m = k.sum(), (~k).sum(); D += n * m / (n + m) * np.r_[v[k, :2].mean(0), v[~k, :2].mean(0)]
        T.append(D[0] * D[3] / (D[1] * D[2]) if min(D[1:]) > 0 else np.nan)
    T = np.array(T); g = T[np.isfinite(T)]; print(f"        if lots say which ends are slow: no number in {100 * np.mean(~np.isfinite(T)):.0f} of 100, else 95% of them from {np.percentile(g, 2.5):.2f} to {np.percentile(g, 97.5):.2f}")


def somebody(slow, pace, rng, T=10.):
    """needs no voice: after how many rows does anybody begin a row within T seconds, and before how many"""
    P = collections.defaultdict(lambda: np.zeros(6))
    for j, V in ((0, slow), (3, pace)):
        for r in V: P[r["place"]][j:j + 3] += (r["after"][:, 0] <= T).any(), (r["before"][:, 0] <= T).any(), 1
    P = np.array([p for p in P.values() if p[2] and p[5]]); w = P[:, 2] * P[:, 5] / (P[:, 2] + P[:, 5]); D = np.c_[P[:, 0] / P[:, 2] * w, P[:, 1] / P[:, 2] * w, P[:, 3] / P[:, 5] * w, P[:, 4] / P[:, 5] * w, w]; m = (100 * D.sum(0) / w.sum())[:4]; v = spread(D, lambda X: 100 * ((X[:, 0] - X[:, 1]) - (X[:, 2] - X[:, 3])) / X[:, 4], rng, 10000); W = np.sort(w)[::-1]; c = S.longer(tuple(np.round(W / W[0], 3))); v = v[0], v[0] + c * (v[1] - v[0]), v[0] + c * (v[2] - v[0])
    print(f"    somebody begins a row within {T:.0f} s after {m[0]:.0f}% of the slow ends and {m[2]:.0f}% of the others, and has ended one within {T:.0f} s before {m[1]:.0f}% and {m[3]:.0f}%. After less before, slow ends less the others: {v[0]:+.0f} points ({v[1]:+.0f} to {v[2]:+.0f})")


def main(rows, pairs, rows3, pairs3, both, single, ends, apart):
    for name, a, b in (("OUR VOICE, delays up to 13.2 ms", rows, pairs), ("THE VOICE OF T-3086, delays up to 6.6 ms", rows3, pairs3)):
        R, _ = S.load(a); M = S.marks(b, "gulf"); E = [r for r in R if r["ended"]]; slow, pace = ([r for r in E if r["kind"] == k] for k in ("slow", "pace")); lo, hi = M["minutes"][0], M["together"][0]
        print(f"{name}\n  low marks: {lo:.3f} from rows minutes apart ({M['minutes'][1]} pairs), {hi:.3f} from rows at the same time ({M['together'][1]})"); print("  how alike a row and its neighbours are, by the seconds between them (number of neighbours):")
        for side in ("before", "after"):
            o = []
            for x, y in zip(STEPS, STEPS[1:]):
                Q = [(r["clear"], r[side][(r[side][:, 0] >= x) & (r[side][:, 0] < y)]) for r in R if r["back" if side == "before" else "room"] >= y]; o.append(f"{x:g} to {y:g} s {sum(q[:, 1].sum() for _, q in Q) / sum(np.sqrt(c * q[:, 2]).sum() for c, q in Q):.2f} ({sum(len(q) for _, q in Q)})")
            print(f"    {side:6s} " + ", ".join(o))
        print("  what is left, by the low mark. In brackets own rows after and before slow ends, after and before ends at full pace")
        rng = np.random.default_rng(20261230); o = {low: S.two(slow, pace, low, rng) for low in (lo, hi)}              # the same lots as in score.py
        for low in sorted({0., .1, .2, .28, .29, .3, .32, .34, lo, hi}):
            v, late = o.get(low) or S.two(slow, pace, low, np.random.default_rng(20261230)); m = means(slow, pace, low); print(f"    {low:.3f}{' minutes  ' if low == lo else ' same time' if low == hi else '          '} {v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f}) | " + "{:.3f} and {:.3f}, {:.3f} and {:.3f}".format(*m) + f" | by the rules of the plan: {S.word(v[1:3], late[1:3])}")
        few = [[r for r in V if r["encounter"] != "77"] for V in (slow, pace)]; print("  without encounter 77: " + ", ".join(f"at a mark of {low:.2f} {told(v[0])} {S.word(v[0][1:3], v[1][1:3])}" for low in (lo, .3, .32, hi) for v in [S.two(*few, low, np.random.default_rng(20261230))]))
        print("  how firm the two are"); one_by_one(slow, pace, lo, "first mark"); one_by_one(slow, pace, hi, "second mark"); print("  are the marks right for rows seconds apart?"); same_stretches(a, b, np.random.default_rng(1)); print()
    T = [{k: float(v) if k not in ("deployment", "stretch") else v for k, v in r.items()} for r in csv.DictReader(open(both))]; f = lambda Q: f"{len(Q):4d} pairs, ours {sum(r['alike'] for r in Q) / sum(np.sqrt(r['clear']) for r in Q):.2f}, T-3086 {sum(r['alike_3086'] for r in Q) / sum(np.sqrt(r['clear_3086']) for r in Q):.2f}"
    print(f"ROWS THAT SOUND AT THE SAME TIME, how alike: {f(T)}")
    for x, y in ((.15, .3), (.3, .5), (.5, 1), (1, 99)): print(f"    together for {x:g} to {y:g} s: " + f([r for r in T if x < r["both"] <= y]))
    print("    Could they be one whale, cut in two, or one noise? paces that differ by 15% or more: " + f([r for r in T if r["paces"] >= 1.15])); print("    both rows 28 dB or more: " + f([r for r in T if r["level"] >= 28])); print("    both rows 28 dB or more, and paces that differ by 15% or more: " + f([r for r in T if r["level"] >= 28 and r["paces"] >= 1.15]))
    without(rows, pairs, apart, np.random.default_rng(1))
    Q = {(r["part"], r["rows"]): float(r["alike"]) / float(r["clear"]) for r in csv.DictReader(open(single))}; cols = ("halves of one row", "next to each other, .6 to 3 s", "at the same time", "minutes apart"); print("\nTHE PARTS OF OUR VOICE, how alike: " + " | ".join(cols))
    for name in PARTS: print(f"    {name:34s}" + " | ".join(f"{Q[name, c]:.2f}" for c in cols))
    Q = list(csv.DictReader(open(ends))); print("\nARE THE KINDS OF END MIXED UP? Laid rows with a known end, and the end that was read")
    for name, V in (("all", Q), ("only ends that count as sure", [r for r in Q if r["sure"] == "1"]), ("these with five other rows or more within 10 s", [r for r in Q if r["sure"] == "1" and int(r["near"]) > 4])):
        for k, long in (("slow", "slow end"), ("pace", "end at full pace")): C = collections.Counter(r["read"] for r in V if r["kind"] == k); n = sum(C.values()); print(f"    {name}, laid with {long}, {n}: " + ", ".join(f"{a} {b} ({100 * b / n:.0f}%)" for a, b in C.most_common()))
    R, _ = S.load(rows); rng = np.random.default_rng(1); E = [r for r in R if r["ended"]]; print("\nIS ANYBODY HEARD AT ALL? Rows whose end is sure, no voice needed"); somebody([r for r in E if r["kind"] == "slow"], [r for r in E if r["kind"] == "pace"], rng); q = [[S.many(r, "before") + S.many(r, "after") for r in E if r["kind"] == k] for k in ("slow", "pace")]; n = [int(r["near"]) for r in csv.DictReader(open(ends)) if r["sure"] == "1"]; print(f"    other rows within 10 s before and after: {np.mean(q[0]):.1f} around slow ends and {np.mean(q[1]):.1f} around the others, on the mean. Around the laid rows {np.mean(n):.1f}")
    for name, V in (("rows whose end is sure", [r for r in R if r["ended"]]), ("all rows", R)):
        A, C = ([r for r in V if r["kind"] == k] for k in ("slow", "pace")); print(f"\nROWS OF ANYBODY, {name}: how many end (before) or begin (after) in a second, around {len(A)} slow ends and {len(C)} ends at full pace, and the one divided by the other")
        for side in ("before", "after"):
            for x, y in (list(zip(STEPS, STEPS[1:]))[::-1] if side == "before" else zip(STEPS, STEPS[1:])):
                P = collections.defaultdict(lambda: np.zeros(4))
                for j, G in ((0, A), (2, C)):
                    for r in G:
                        if r["back" if side == "before" else "room"] >= y: q = r[side][:, 0]; P[r["place"]][j:j + 2] += ((q >= x) & (q < y)).sum() / (y - x), 1
                P = np.array([p for p in P.values() if p[1] and p[3]]); w = P[:, 1] * P[:, 3] / (P[:, 1] + P[:, 3]); D = np.c_[P[:, 0] / P[:, 1], P[:, 2] / P[:, 3]] * w[:, None]; s = D.sum(0) / w.sum(); X = rng.multinomial(len(P), np.ones(len(P)) / len(P), 4000) @ D; l, h = np.nanpercentile(X[:, 0] / X[:, 1], [2.5, 97.5]); print(f"    {side:6s} {x:g} to {y:g} s: {s[0]:.2f} and {s[1]:.2f}, {s[0] / s[1]:.2f} ({l:.2f} to {h:.2f})")


if __name__ == "__main__": {"together": together, "parts": parts}[sys.argv[1]](sys.argv[2]) if len(sys.argv) == 3 else main(*sys.argv[1:9])
