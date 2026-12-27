"""Independent second count, written from plan.md alone. Run: python -I count2.py > count2.txt

Choices the plan leaves open. The first run (count2_run1.txt) used neither MERGE nor real windows and missed
the plan's worked example on 81019 (61 placed, 13.2 by chance; plan: 73 and 4.2). Both were then set on 81019 only,
but after the first run had already shown the scored tables.
 1. Starts within 10 ms are ONE place (clicks are doubled 3-5 ms apart); the first of them counts.
 2. The window of the second step reaches 20 s beyond the anchors, and to the end of the table where a side has none.
 3. Chance = the copies' own anchors + the other copies that fit once in the windows of the REAL anchors.
"""
import csv, gzip, os
import numpy as np, openpyxl
from scipy.stats import binom

D = os.path.dirname(os.path.abspath(__file__))
WORKED = "81019_23"
SCORED = "83031_34 84015_34 84017_12 87018_34 87019_12 90036_12 90040_34 94002_34 94003_34".split()
SLACK, TOL, TOL2, SILENT, HOLD, REPS, MERGE = 20., .5e-3, 1e-3, .3, .75, 10, .010
EPS = 1e-9


def fits(t, cum, tol):
    """Index matrix (places x clicks) of every place where all clicks lie within tol of the marked time."""
    want = t[:, None] + cum[None, :]
    j = np.clip(np.searchsorted(t, want), 1, len(t) - 1)
    j -= (want - t[j - 1]) < (t[j] - want)              # nearest click
    return j[(np.abs(t[j] - want) <= tol + EPS).all(1)]


def chain(s, slack, allpairs=False, rev=False):
    """Longest run of anchors (in sheet order) with each start >= the one before - slack.
    allpairs: >= the latest of ALL before. rev: the other tie-break."""
    n = len(s)
    if not n: return []
    if allpairs:                                        # state = (length) -> smallest running max
        best = {0: (-np.inf, ())}
        for i in range(n):
            for L in sorted(best, reverse=True):
                m, c = best[L]
                if s[i] >= m - slack and max(m, s[i]) < best.get(L + 1, (np.inf,))[0]:
                    best[L + 1] = (max(m, s[i]), c + (i,))
        return list(best[max(best)][1])
    L, p = [1] * n, [-1] * n
    for i in range(n):
        for k in (range(i) if not rev else range(i - 1, -1, -1)):
            if s[i] >= s[k] - slack and L[k] + 1 > L[i]: L[i], p[i] = L[k] + 1, k
    i = int(np.argmax(L)) if not rev else n - 1 - int(np.argmax(L[::-1]))
    out = []
    while i >= 0: out.append(i); i = p[i]
    return out[::-1]


def merge(t, f, X):
    """Places whose starts follow within X are one place; keep the first."""
    return f if len(f) < 2 else f[np.r_[True, np.diff(t[f[:, 0]]) > X]]


def pre(t, cums):
    return [(fits(t, c, TOL), fits(t, c, TOL2)) for c in cums]


def anchors(t, P, X=MERGE, **kw):
    one = [(i, f[0]) for i, (a, _) in enumerate(P) if len(f := merge(t, a, X)) == 1]
    return {one[k][0]: one[k][1] for k in chain([t[f[0]] for _, f in one], SLACK, **kw)}


def fill(t, P, anch, skip, slack=SLACK, X=MERGE, both=False):
    """Codas not in skip that fit once within 1 ms between the anchors around them."""
    got, ks = {}, sorted(anch)
    for i, (_, f) in enumerate(P):
        if i in skip: continue
        lo = max((k for k in ks if k < i), default=None); hi = min((k for k in ks if k > i), default=None)
        if both and (lo is None or hi is None): continue
        a = t[anch[lo][0]] - slack if lo is not None else -np.inf
        b = t[anch[hi][0]] + slack if hi is not None else np.inf
        f = merge(t, f[(t[f[:, 0]] >= a) & (t[f[:, 0]] <= b)], X)
        if len(f) == 1: got[i] = f[0]
    return got


def place(t, P, slack=SLACK, X=MERGE, both=False, **kw):
    an = anchors(t, P, X, **kw)
    return an | fill(t, P, an, an, slack, X, both), an


def by_chance(t, copies, an, literal=False, slack=SLACK, X=MERGE, both=False, **kw):
    if literal: return np.mean([len(place(t, P, slack, X, both, **kw)[0]) for P in copies])
    return np.mean([len(o := anchors(t, P, X, **kw)) + len(fill(t, P, an, set(an) | set(o), slack, X, both)) for P in copies])


def alter(g, rng):
    d = rng.uniform(.012, .030, len(g)); s = rng.choice([-1, 1], len(g))
    return np.where(g + s * d < .005, g + d, g + s * d)     # no gap may go to zero or below


def wilson(k, n, z=1.959964):
    if not n: return 0., 1.
    p = k / n; m = p + z*z/2/n; h = z * np.sqrt(p*(1-p)/n + z*z/4/n/n); q = 1 + z*z/n
    return (m - h) / q, (m + h) / q


def read(k, n, chance):
    lo, hi = wilson(k, n)
    if n < 10 or chance > .2 * n: return "NO READING"
    return "USABLE" if lo > .5 else "NOT USABLE" if hi < .5 else "UNDECIDED"


def start(t, src, ix):
    """share of clicks in the first click's source; silent before; whole (that source holds just this coda)."""
    s = src[ix[0]]; held = np.mean(src[ix] == s); own = t[src == s]; t0, t1 = t[ix[0]], t[ix[-1]]
    silent = not ((own >= t0 - SILENT) & (own < t0 - EPS)).any()
    near = own[(own >= t0 - SILENT) & (own <= t1 + SILENT)]
    return held, held >= HOLD and silent, held == 1 and len(near) == len(ix), silent


def direction(d):
    m = np.median(d)
    return m if np.mean(np.abs(d - m) <= .4 + EPS) >= .75 else None


def load(tab):
    with gzip.open(f"{D}/in/{tab}.csv.gz", "rt") as f:
        r = np.array([[float(x) for x in l] for l in list(csv.reader(f))[1:]])
    r = r[np.argsort(r[:, 0], kind="stable")]
    return r[:, 0], r[:, 1], r[:, 2].astype(int)


def selfcheck():
    rng = np.random.default_rng(1)
    cums = [np.r_[0, np.cumsum(rng.uniform(.1, .4, 4))] for _ in range(30)]
    s = np.arange(30) * 25. + 5
    t = np.sort(np.r_[np.concatenate([a + c for a, c in zip(s, cums)]), rng.uniform(0, 800, 500)])
    got, _ = place(t, pre(t, cums))
    assert len(got) == 30 and all(abs(t[got[i][0]] - s[i]) < 1e-6 for i in got)
    assert chain([10, 100, 85, 30, 120], 20) == [0, 1, 2, 4]
    assert abs(wilson(23, 73)[0] - .22) < .005 and abs(wilson(23, 73)[1] - .43) < .005   # plan's worked example


def main():
    selfcheck()
    codas = {}
    for i, r in enumerate(openpyxl.load_workbook(f"{D}/in/s28v.xlsx", read_only=True)["FULL"].iter_rows(values_only=True)):
        if i == 0:
            c, R, n, g = (r.index(x) for x in ("coda#", "REC", "NumClicks", "ICI1")); continue
        if r[n] and r[n] >= 5: codas.setdefault(str(r[R]), []).append((int(r[c]), np.array(r[g:g + int(r[n]) - 1], float)))
    ref = {}
    for r in csv.DictReader(open(f"{D}/in/a.csv")): ref.setdefault(r["tape"], {})[int(r["coda"])] = float(r["start_s"])

    rows, reads, pairs, summary = [], {}, {}, []
    variants = {"chance by literal repeat": dict(literal=True), "no merging of doubled starts": dict(X=0.),
                "first run (no merging, literal chance)": dict(X=0., literal=True), "fill strictly between anchors": dict(slack=0.),
                "fill needs an anchor on both sides, literal chance": dict(both=True, literal=True),
                "chain: slack against all earlier": dict(allpairs=True), "chain: other tie-break": dict(rev=True)}
    other = {v: {} for v in variants}
    pool = [(t, g) for t in codas if t in {x[:5] for x in SCORED + [WORKED]} for _, g in codas[t]]
    for tab in [WORKED] + SCORED:
        tape = tab[:5]; t, dl, src = load(tab); C = codas[tape]
        cum = [np.r_[0, np.cumsum(g)] for _, g in C]
        P = pre(t, cum); got, anch = place(t, P)
        rng = np.random.default_rng([0, int(tape)])
        copies = [pre(t, [np.r_[0, np.cumsum(alter(g, rng))] for _, g in C]) for _ in range(REPS)]
        chance = by_chance(t, copies, anch)
        st = {i: start(t, src, ix) for i, ix in got.items()}
        k, n = sum(v[1] for v in st.values()), len(got); lo, hi = wilson(k, n); rd = read(k, n, chance)
        summary.append((tab, len(C), n, chance, k, lo, hi, rd))
        print(f"\n== {tab}{'  (worked example, not scored)' if tab == WORKED else ''}")
        print(f"marked {len(C)}  placed {n} (anchors {len(anch)})  by chance {chance:.1f}  kept {k} "
              f"({100*k/max(n,1):.0f}%, {100*lo:.0f}-{100*hi:.0f}%)  whole {sum(v[2] for v in st.values())}  -> {rd}")
        print(f"   lost: source holds <75% {sum(v[0] < HOLD for v in st.values())}, "
              f"holds enough but not silent {sum(v[0] >= HOLD and not v[3] for v in st.values())}")
        starts = [t[ix[0]] for ix in got.values()]
        print(f"   placed codas sharing a start with another: {len(starts) - len(set(starts))}")
        for name, kw in variants.items():
            g2, a2 = place(t, P, **{x: v for x, v in kw.items() if x != "literal"}); ch2 = by_chance(t, copies, a2, **kw)
            k2 = sum(start(t, src, ix)[1] for ix in g2.values())
            print(f"   other choice, {name}: placed {len(g2)}, chance {ch2:.1f}, kept {k2} -> {read(k2, len(g2), ch2)}")
            other[name][tab] = read(k2, len(g2), ch2)
        # extra control, not in the plan: real codas of the OTHER tapes keep their rhythm types, the altered copies do not
        oth = [np.r_[0, np.cumsum(g)] for tp, g in pool if tp != tape]
        ex = by_chance(t, [pre(t, [oth[j] for j in rng.choice(len(oth), len(C), replace=False)]) for _ in range(REPS)], anch)
        print(f"   extra control, real codas of other tapes in place of altered copies: {ex:.1f}")
        first = {q: t[src == q][0] for q in set(src)}; kp = [i for i in got if st[i][1]]
        runs = sum(1 + int((np.diff(t[src == q]) > SILENT).sum()) for q in first)
        print(f"   extra: kept starts that are the FIRST click of their source {sum(t[got[i][0]] == first[src[got[i][0]]] for i in kp)} of {k}; "
              f"sources {len(first)}, source starts after 0.3 s of silence {runs}; kept as a share of all marked {100*k/len(C):.0f}%")
        for i, (num, _) in enumerate(C):
            ix = got.get(i)
            rows.append([tab, num] + (["", "", "", ""] if ix is None else
                        [f"{t[ix[0]]:.5f}", f"{np.median(dl[ix]):.3f}", f"{st[i][0]:.3f}", int(st[i][1])]))
        if tab == WORKED: continue
        ok = True
        if tape in ("84015", "90036", "90040"):
            off = np.array([t[got[i][0]] - ref[tape][C[i][0]] for i in got if C[i][0] in ref.get(tape, {})])
            if len(off):
                m = np.median(off); a = np.mean(np.abs(off - m) <= 1); ok = a >= .9
                print(f"   check of times: shared {len(off)}, within 1 s {100*a:.0f}%, median offset {m:.3f} s, "
                      f"spread sd {off.std():.3f}, median abs dev {np.median(np.abs(off-m)):.3f}, "
                      f"range {off.min()-m:.3f} to {off.max()-m:.3f}  -> {'ok' if ok else 'fails: NO READING'}")
            else: print("   check of times: no shared coda, check impossible")
        for v in other.values(): v[tab] = v[tab] if ok else 'NO READING'
        reads[tab] = rd if ok else "NO READING"
        loc = sorted((t[ix[0]], q) for ix in got.values() if (q := direction(dl[ix])) is not None)
        s, q = np.array([x[0] for x in loc]), np.array([x[1] for x in loc])
        dt = np.abs(s[:, None] - s[None, :])[np.triu_indices(len(s), 1)] if len(s) else np.array([])
        dd = np.abs(q[:, None] - q[None, :])[np.triu_indices(len(s), 1)] if len(s) else np.array([])
        near = (dt >= .15) & (dt <= 3)                  # near/far split deliberately not computed
        pairs[tab] = (len(loc), int((near & (dd >= 1 - EPS)).sum()))
        print(f"   located with a direction {len(loc)} of {n}; pairs of starts 0.15-3 s from two directions {pairs[tab][1]}")

    print("\n== AUDIT")
    for tab, r in reads.items(): print(f"   {tab}: {r}")
    def audit(r):
        r = [r[x] for x in SCORED]
        return "DEPENDS ON THE TAPE" if "USABLE" in r else "NOT CODAS ANYWHERE" if r.count("NOT USABLE") >= 2 else "OPEN"
    print("reading:", audit(reads))
    for name, r in other.items(): print(f"   other choice, {name}: {audit(r)}")
    P = sum(v[1] for v in pairs.values())
    print(f"pairs over nine tapes: {P} -> {'TOO FEW PAIRS' if P < 80 else 'enough pairs (>= 80)'}")
    print("\n== power figures of the plan, exact binomial")
    for n in (40, 20, 10):
        x = np.arange(n + 1); L = np.array([wilson(i, n) for i in x])
        f = lambda p: (binom.pmf(x[L[:, 0] > .5], n, p).sum(), binom.pmf(x[L[:, 1] < .5], n, p).sum())
        print(f"n={n}: keep 80% -> USABLE {f(.8)[0]:.2f}; keep 30% -> NOT USABLE {f(.3)[1]:.2f}; keep 50% -> either side {sum(f(.5)):.3f}")
    with open(f"{D}/count2.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("table coda start_s delay_ms held start_kept".split()); w.writerows(rows)


if __name__ == "__main__": main()
