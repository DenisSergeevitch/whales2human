"""Post hoc after a second review (26 December 2026), not deciding. Replaces part 3 of after_review.py, which was wrong.

1. The planned score without the 105-minute surfacing of sw05_199b, taken out before the expected values are computed.
2. The count "36 of 46 surfacings shorter than expected": what it rests on.
3. What could this test detect? Marks placed at random among first surface minutes, marked stays shortened by a known amount.
4. Where the circles drawn at the surface land, and the overlap with slow clicks on the climb of the dive just ended.
5. The development tags again, only minutes that the drawing covers.

python3 -I second_review.py --data DIR --out second_review.txt"""
import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from blind import tables, thesis
import explore as X
import recount as C
import surface as S

R = S.R
spec = importlib.util.spec_from_file_location("climbrule", os.path.join(HERE, "..", "slow-click-hunt-over", "rule.py"))
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)      # T-2258 climbing minutes
LONG = 40                                                                  # minutes: "long stay" in parts 2 and 5


def weights(M):
    """Row k holds the weights whose product with the minutes left gives the planned expected value of moment k (rule 5)."""
    W = np.zeros((len(M), len(M)))
    for k, m in enumerate(M):
        s, d = abs(M[:, 2] - m[2]) / S.SINCE, abs(M[:, 3] - m[3]) / S.DUR
        ok = (M[:, 0] != m[0]) & (s <= 1) & (d <= 1) & (~(M[:, 5] != m[5]) | np.isnan(M[:, 5]) | np.isnan(m[5]))
        far = np.where(ok, s + d, np.inf)
        for o in np.unique(M[ok, 0]):
            j = np.flatnonzero((M[:, 0] == o) & ok)
            W[k, j[far[j].argmin()]] = 1
    return W


def expect(M, how=np.mean):
    return np.array([how(M[w > 0, 7]) if w.any() else np.nan for w in weights(M)])


def first(M, on):
    j = np.flatnonzero(on)
    return j[np.unique(M[j, 0], return_index=True)[1]]


def without(M, on, gone):
    """Take whole surfacings out of the moments, before any expected value."""
    keep = ~np.isin(M[:, 0], gone)
    return M[keep], on[keep]


def long_stays(M, limit=LONG):
    return [k for k in np.unique(M[:, 0]) if (M[M[:, 0] == k, 7] + M[M[:, 0] == k, 2]).max() > limit]


def lines(name, D, out, how=np.mean, sign=False):
    """The planned roll and the roll among first surface minutes."""
    for label, only in (("", False), ("  rolled among first minutes only", True)):
        Y = {}
        for w, (M, on) in D.items():
            base = expect(M, how)
            q = M[:, 2] == 0 if only else np.ones(len(M), bool)
            M, base, on = M[q].copy(), base[q], on[q]
            if sign:
                M[:, 7], base = 1 - np.sign(base - M[:, 7]), np.where(np.isnan(base), np.nan, 1.)
            Y[w] = M, base, on
        s = R.score(Y)
        R.line(label or name, s, out)
        if not only:
            verdict = R.verdict(s)
    return verdict


def shorter(D, how=np.mean, marked=True):
    a = b = c = 0
    for M, on in D.values():
        base = expect(M, how)
        j = first(M, on) if marked else np.flatnonzero(~on & (M[:, 2] == 0))
        j = j[~np.isnan(base[j])]
        a += (M[j, 7] < base[j]).sum(); b += (M[j, 7] > base[j]).sum(); c += len(j)
    return f"{a} shorter, {b} longer, {c - a - b} equal, of {c}"


def second_program(data, gone):
    """Seen and expected without one surfacing by the functions of recount.py, which reads the minute table itself."""
    mt, each = C.table(f"{data}/Manuscript_mtab_etab.Rd"), {}
    for w, o in thesis.read(f"{data}/p106.svg").items():
        g = mt[mt["Tag_ID"] == w].sort_values("sfromtot", kind="stable")
        placed, info = thesis.tag(o, dict(t=g["sfromtot"].to_numpy(float), z=g["depth_first"].to_numpy(float), heard=np.ones(len(g), bool)))
        rows = C.surface_rows(g, list(placed["slow"]), np.concatenate(o["line"])[:, 0].max() - info["shift"], w)
        rows = [m for m in rows if (w, m["surf"]) != gone]
        C.expect(rows)
        c = C.cases(rows, [m["mark"] for m in rows])
        if c:
            each[w] = len(c), sum(m["left"] for m in c), sum(m["exp"] for m in c)
    n, seen, exp = np.sum(list(each.values()), 0)
    return f"cases {n:.0f}, seen {seen:.0f}, expected {exp:.1f}, whales sooner {sum(e > s for _, s, e in each.values())} of {len(each)}"


def power(D, cut, tries=500, rolls=20000, seed=1):
    """Share of tries in which the planned rule gives HELD, and in which all whales go sooner. Marks keep their number and order along
    the list of first minutes and start at a random place. Every marked stay loses `cut` minutes but keeps at least one."""
    rng, held, every = np.random.default_rng(seed), 0, 0
    for _ in range(tries):
        Y = {}
        for w, (M, on, W, ok) in D.items():
            q = np.flatnonzero(M[:, 2] == 0)
            now = np.zeros(len(M), bool); now[q] = np.roll(on[q], rng.integers(0, len(q)))
            N = M.copy(); hit = np.isin(M[:, 0], M[now, 0]); N[hit, 7] = np.maximum(1, M[hit, 7] - cut)
            Y[w] = N, np.where(ok, W @ N[:, 7], np.nan), now
        s = R.score(Y, 1)
        if s["sooner"] == s["whales"] == R.WHALES:
            every += 1
            held += R.verdict(R.score(Y, rolls)) == "HELD"
    return f"  {cut:>2} min shorter: all five whales sooner in {every} of {tries} tries, HELD in {held}"


def circles(data, T):
    """Circles drawn at 10 m or less: in which row does the placement put them? Also the surfacings that begin within 60 s of one."""
    tot, all_, near = dict(dropped=0, climb=0, other_deep=0, first=0, later=0), 0, {}
    for w, o in thesis.read(f"{data}/p106.svg").items():
        t, z, D = T[w]["t"], T[w]["z"], R.dives(T[w]["t"], T[w]["z"])
        _, info = thesis.tag(o, T[w])
        begins, near[w], placed = np.array([b for a, b in D]), set(), []
        for x, y in o["slow"]:
            p = thesis.settle(T[w], [x - info["shift"]], [y], o["column"])
            placed += list(p)
            if y > R.SURFACE:
                continue
            all_ += 1
            if not len(p):
                tot["dropped"] += 1
                continue
            i = np.searchsorted(t, p[0], side="right") - 1
            tot["first" if i in begins else "later" if z[i] <= R.SURFACE else "climb" if i + 1 in begins else "other_deep"] += 1
            near[w] |= set(begins[abs(t[begins] - p[0]) <= 60].tolist())
        assert np.array_equal(np.sort(placed), T[w]["slow"])
    return tot, all_, near


def drawn_only(data):
    """Development tags with sound counted only inside the drawing, as the plan does for the test whales at the end of the curve."""
    A, B, full, cut = X.s148m(f"{data}/Manuscript_mtab_etab.Rd"), X.s160w(f"{data}/2019.Rdata"), {}, {}
    for w, n in (X.OLD | X.NEW).items():
        page, T = X.read(f"{data}/pages/{n}.svg"), (A if w in A else B)[w]
        off, Q = X.tag(page, T)
        if off > 10:
            continue
        marks, x = np.sort(page["marks"]["slow"][:, 0]), np.concatenate(page["trace"])[:, 0]
        if len(marks):
            d = marks[0] - Q["slow"][0]
        else:                                          # no mark on the page: same search for the clock as explore.tag
            y = np.concatenate(page["trace"]); y = y[np.argsort(y[:, 0], kind="stable")]
            day = (T["utc"] + T["t"][0]) % 86400 - T["t"][0]
            d = min(X.shift(T, y[:, 0], y[:, 1], day + k * 86400, 90) for k in (-1, 0, 1))[1]
        full[w] = Q
        cut[w] = dict(Q, heard=Q["heard"] & (Q["t"] + d >= x.min()) & (Q["t"] + d + 60 <= x.max()))
    return full, cut


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T, _ = tables(a.data)
    D = {w: (S.moments(t), R.marked(t, S.moments(t))) for w, t in T.items()}
    for M, on in D.values():
        assert np.allclose(expect(M), S.expected(M), equal_nan=True)       # the weights give the planned expected values
    out = ["Post hoc, 26 December 2026. Chance from 200,000 rolls of marks, seed 1, unless stated.",
           "\n1. Without the 105-minute surfacing of sw05_199b, taken out before the expected values", R.HEAD]
    lines("the planned score, for comparison", D, out)
    M, on = D["sw05_199b"]
    gone = [k for k in np.unique(M[on, 0]) if M[M[:, 0] == k, 7].max() == 105]
    assert len(gone) == 1
    D1 = dict(D, sw05_199b=without(M, on, gone))
    v = lines("without that surfacing", D1, out)
    lines("  same, each case +1 sooner / -1 later", D1, out, sign=True)
    out.append(f"  verdict of the planned rule without it: {v}")
    out.append(f"  second program (recount.py functions): {second_program(a.data, ('sw05_199b', int(gone[0])))}")
    for name, (N, o) in (("with", D["sw05_199b"]), ("without", D1["sw05_199b"])):
        j, e = first(N, o), expect(N)
        out.append(f"  sw05_199b {name} it: seen {', '.join(f'{x:.0f}' for x in N[j, 7])}; expected {', '.join(f'{x:.1f}' for x in e[j])}")

    out.append("\n2. The count of surfacings shorter than expected")
    M, on = D["sw05_196a"]; q = M[:, 2] == 0
    for name, r in (("with a slow click in the first minute", q & on), ("without one", q & ~on)):
        s = np.sort(M[r, 7])
        out.append(f"  sw05_196a, stays {name}: {', '.join(f'{x:.0f}' for x in s)}; median {np.median(s):.0f}")
    D2 = {w: without(M, on, long_stays(M)) for w, (M, on) in D.items()}
    out.append(f"  stays over {LONG} min: " + "; ".join(f"{w} " + ", ".join(f"{(M[M[:, 0] == k, 7] + M[M[:, 0] == k, 2]).max():.0f}" for k in long_stays(M))
                                                       for w, (M, _) in D.items() if long_stays(M)))
    cases = {w: x for w, x in D.items() if x[1].any()}
    out.append(f"  marked, expected = mean of the alike stays (as planned): {shorter(D)}")
    out.append(f"  unmarked first minutes of the same five whales, same expected values: {shorter(cases, marked=False)}")
    out.append(f"  marked, expected = median of the alike stays: {shorter(D, np.median)}")
    out.append(f"  marked, no stay over {LONG} min anywhere: {shorter(D2)}")
    out.append(R.HEAD)
    lines("+1 / -1, expected = median", D, out, np.median, sign=True)
    lines(f"minutes, no stay over {LONG} min", D2, out)
    lines(f"+1 / -1, no stay over {LONG} min", D2, out, sign=True)
    M, on = D["sw05_196a"]; every = np.unique(M[:, 0]); bare = np.setdiff1d(every, M[on, 0])
    out.append(f"  the planned minutes with other limits (the limit is a cut on the outcome); sw05_196a has {len(every)} stays with sound, {len(bare)} without a slow click, "
               f"{len(np.intersect1d(long_stays(M), bare))} of its {len(long_stays(M))} long stays among them")
    for limit in (20, 30, 40, 44, 45, 50, 80):
        Y = {w: without(M, on, long_stays(M, limit)) for w, (M, on) in D.items()}
        s = R.score({w: (M, expect(M), on) for w, (M, on) in Y.items()})
        R.line(f"no stay over {limit} min ({R.verdict(s)})", s, out)

    out.append("\n3. What could this test detect? 500 tries each, 20,000 rolls, seed 1; five whales with their own stays and numbers of marks")
    P = {}
    for w, (M, on) in cases.items():
        W = weights(M); n = W.sum(1); f = np.zeros(len(M), bool); f[first(M, on)] = True
        P[w] = M, f, W / np.maximum(n, 1)[:, None], n > 0
    for cut in (0, 1, 2, 3, 5, 8):
        out.append(power(P, cut))

    out.append("  the marks where they were, every marked stay but the 105-minute one shortened:")
    for cut in (1, 2, 3, 5, 8, 20):
        Y = {}
        for w, (M, f, W, ok) in P.items():
            N = M.copy(); hit = np.isin(M[:, 0], M[f, 0]) & ~((w == "sw05_199b") & np.isin(M[:, 0], gone)); N[hit, 7] = np.maximum(1, M[hit, 7] - cut)
            Y[w] = N, np.where(ok, W @ N[:, 7], np.nan), D[w][1]
        s = R.score(Y)
        out.append(f"  {cut:>2} min: chance {s['p']:.4f}, whales sooner {s['sooner']} of {s['whales']}, sign-flip {s['flips']:.4f}, {R.verdict(s)}")

    tot, n, near = circles(a.data, T)
    out.append(f"\n4. Circles drawn at 10 m or less: {n} of {sum(len(o['slow']) for o in thesis.read(f'{a.data}/p106.svg').values())}")
    out.append(f"  placed in the last climbing minute {tot['climb']}, in the first surface minute {tot['first']}, in a later surface minute {tot['later']}, "
               f"in another row {tot['other_deep']}, not placed {tot['dropped']}")
    c = m = k = 0
    for w, (M, on) in D.items():
        t = T[w]; dv, up = R.dives(t["t"], t["z"]), H.moments(t)
        climb = set(up[H.marked(t, up), 0].astype(int)); row = np.searchsorted(t["t"], t["slow"], side="right") - 1
        for j in first(M, on):
            n_, (x, y) = int(M[j, 0]), dv[int(M[j, 0])]
            c += 1; m += n_ in climb; k += bool(((row > x) & (row < y)).any())
    out.append(f"  cases whose dive just ended has a slow click in a climbing minute (T-2258: 30 m or deeper, risen 18 m or more): {m} of {c}; any slow click in that dive: {k}")
    D3 = {w: (M, on | ((M[:, 2] == 0) & np.isin(M[:, 1], list(near[w])))) for w, (M, on) in D.items()}
    out.append(R.HEAD)
    out.append(f"  verdict of the planned rule, first minutes also marked by a surface circle within 60 s of their start: {lines('surface circle within 60 s of surfacing also marks', D3, out)}")
    new = [f"{w} {M[j, 7]:.0f}" for w, (M, on) in D3.items() for j in first(M, on) if j not in first(*D[w])]
    out.append(f"  added cases (whale, minutes): {', '.join(new)}")

    full, cut = drawn_only(a.data)
    F, G = ({w: (S.moments(t), R.marked(t, S.moments(t))) for w, t in Z.items()} for Z in (full, cut))
    lost = sum(len(M) for M, _ in F.values()) - sum(len(M) for M, _ in G.values())
    out.append(f"\n5. Development: {lost} of {sum(len(M) for M, _ in F.values())} surface minutes lie outside the drawing. "
               f"Marked surface minutes {sum(on.sum() for _, on in F.values())}, first minutes among them {sum((M[on, 2] == 0).sum() for M, on in F.values())}")
    out.append(R.HEAD)

    def dev(name, Z, use=("since", "dur", "clicking")):
        s = R.score({w: (M, S.expected(M, use), on) for w, (M, on) in Z.items()}); R.line(name, s, out)
        return s
    dev("as published (all minutes with sound)", F)
    s = dev("inside the drawing, the rule", G)
    dev("inside the drawing, time up only", G, ("since",))
    dev("inside the drawing, 2016-2017 only", {w: x for w, x in G.items() if w[2:4] != "19"})
    dev("inside the drawing, 2019 only", {w: x for w, x in G.items() if w[2:4] == "19"})
    dev(f"inside the drawing, no stay over {LONG} min", {w: without(M, on, long_stays(M)) for w, (M, on) in G.items()})
    worst = max(s["each"], key=lambda w: s["each"][w][2] - s["each"][w][1])
    out.append(f"  the rule inside the drawing: {R.verdict(s)}; expected minus seen without any one whale at least {s['without']:.1f} (without {worst}: "
               f"{s['each'][worst][1]:.0f} seen against {s['each'][worst][2]:.1f} there)")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
