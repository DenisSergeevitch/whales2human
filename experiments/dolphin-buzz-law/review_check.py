#!/usr/bin/env python3
"""Reviewer's recount, written from the text of plan.md. Nothing is imported from score.py, after.py or check.py.

  python3 -I review_check.py ARRANZ.xlsx      Needs numpy and openpyxl.
Parts 1 to 3 repeat the plan. Parts 4 to 8 are attacks chosen by the reviewer after reading the result.
"""
import sys, math, random
import numpy as np
import openpyxl

LIM = 0.016
wb = openpyxl.load_workbook(sys.argv[1], read_only=True)


def f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return math.nan


rows = [tuple(r[:7]) for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True) if r[0] is not None]
uniq = list(dict.fromkeys(tuple(map(str, r)) for r in rows))
timed = [r for r in uniq if f(r[1]) == f(r[1])]
LIST = {}
for r in timed:                                  # time, duration, is buzz, time since last click
    LIST.setdefault(int(r[0]), []).append((f(r[1]), f(r[2]), r[3] == '1', f(r[4])))
for v in LIST.values():
    v.sort()
GAPS = {}
for a, b in ((r[0], r[1]) for r in wb.worksheets[1].iter_rows(min_row=2, values_only=True) if r[0] is not None):
    GAPS.setdefault(int(a), []).append(f(b))
GAPS = {t: np.array(v) for t, v in GAPS.items()}
TAGS = [t for t in GAPS if t != 14]


def pieces(x, least=2):
    out, i = [], 0
    while i < len(x):
        if x[i] < LIM:
            j = i
            while j < len(x) and x[j] < LIM:
                j += 1
            if j - i >= least:
                out.append((i, j))
            i = j
        else:
            i += 1
    return out


# ---- 1. published recipe: random level per piece, by EM-free profile over the variance ratio on a fine grid
def recipe(streams):
    x = np.concatenate(streams)
    P = pieces(x, 1)                             # pieces run on across tags, as in the published program
    fast = np.concatenate([x[a:b] for a, b in P])
    fill = fast[fast > 0].mean()
    P = [(a, b) for a, b in P if b - a > 1]
    ys = [np.log(np.where(x[a:b] == 0, fill, x[a:b])) for a, b in P]
    n = np.array([len(y) for y in ys], float)
    ally = np.concatenate(ys)
    lx = np.repeat(np.log(n), n.astype(int))
    my, sy, mx, sx = ally.mean(), ally.std(ddof=1), lx.mean(), lx.std(ddof=1)
    m = np.array([(y.mean() - my) / sy for y in ys])
    within = sum((((y - my) / sy - k) ** 2).sum() for y, k in zip(ys, m))
    u = (np.log(n) - mx) / sx                    # length is constant in a piece, so piece means are enough
    N = n.sum()

    def at(r):
        w = n / (1 + n * r)
        ub, mb = (w @ u) / w.sum(), (w @ m) / w.sum()
        sxx = w @ (u - ub) ** 2
        b = (w @ ((u - ub) * (m - mb))) / sxx
        s2 = (within + w @ (m - mb - b * (u - ub)) ** 2) / N
        return N * math.log(s2) + np.log1p(n * r).sum(), b, math.sqrt(s2 / sxx)
    lo, hi = 1e-4, 100.
    for _ in range(6):
        g = np.geomspace(lo, hi, 60)
        k = int(np.argmin([at(r)[0] for r in g]))
        lo, hi = g[max(0, k - 1)], g[min(59, k + 1)]
    _, b, se = at(math.sqrt(lo * hi))
    return b, b - 1.96 * se, b + 1.96 * se, int(N), len(n)


# ---- 2. labels over the clicks
def lay(x, L):
    """for each sound the pieces it takes. Path over clock differences, my own state grid of 0.05 s."""
    c = np.concatenate([[0], np.cumsum(x)])
    P = pieces(x)
    if not P or not L:
        return P, [()] * len(L), [None] * len(L)
    s, e = c[[a for a, _ in P]], c[[b for _, b in P]]
    fits = []
    for t, d, *_ in L:
        q = []
        for i in range(len(P)):
            if s[i] > t + 1:
                break
            j = int(np.searchsorted(e, s[i] + d))
            js = [k for k in (j - 1, j) if i <= k < len(P)]
            js = [k for k in js if abs(e[k] - s[i] - d) <= .2 + 1e-9]
            if js:
                k = min(js, key=lambda k: abs(e[k] - s[i] - d))
                q.append((t - s[i], i, k))
        fits.append(q)
    top = max(t for t, *_ in L) + 2
    st = np.arange(-1, top, .05)
    val, back, lag = np.zeros(len(st)), [], int(round(9.7 / .05))
    for q in fits:
        run = np.maximum.accumulate(val)
        new = val > np.concatenate([[-1e9], run[:-1]])
        idx = np.maximum.accumulate(np.where(new, np.arange(len(st)), 0))
        jump = np.full(len(st), -1e9)
        jump[lag:] = run[:-lag] - 2.5
        src = np.arange(len(st))
        g = jump > val
        src[g] = idx[np.nonzero(g)[0] - lag]
        val = np.where(g, jump, val)
        back.append(src)
        hit = np.zeros(len(st), bool)
        for o, *_ in q:
            k0 = max(0, int((o + 1) / .05) - 5)
            hit[k0:k0 + 12] |= np.abs(st[k0:k0 + 12] - o) <= .15 + 1e-9
        val = val + hit
    k = int(np.argmax(val))
    way = []
    for b in reversed(back):
        way.append(k)
        k = int(b[k])
    way.reverse()
    taken, out, first = set(), [], []
    for q, k in zip(fits, way):
        near = [(abs(o - st[k]), i, j) for o, i, j in q if abs(o - st[k]) <= .15 + 1e-9]
        if near:
            _, i, j = min(near)
            mine = tuple(p for p in range(i, j + 1) if p not in taken)
            taken.update(mine)
            out.append(mine)
            first.append(P[i][0])
        else:
            out.append(())
            first.append(None)
    return P, out, first


def shares(rng=None):
    tot = bz = bu = 0
    big = most = 0
    keep = {}
    for t in TAGS:
        L = LIST.get(t, [])
        if rng:
            L = sorted((a + rng.choice((-1, 1)) * rng.uniform(3, 8), *r) for a, *r in L)
        P, got, first = lay(GAPS[t], L)
        n = lambda m: sum(P[p][1] - P[p][0] for p in m)
        a = sum(j - i for i, j in P)
        b = sum(n(m) for l, m in zip(L, got) if l[2])
        u = sum(n(m) for l, m in zip(L, got) if not l[2])
        tot += a; bz += b; bu += u
        if a >= 1000:
            big += 1; most += b > 5 * u
        keep[t] = (L, first)
    return bz / tot, bu / tot, most, big, keep


# ---- 3. same place
TQ = {3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365}


def mean_ci(v):
    v = np.array(v)
    h = TQ[len(v) - 1] * v.std(ddof=1) / len(v) ** .5
    return '%+.3f (%+.3f to %+.3f)' % (v.mean(), v.mean() - h, v.mean() + h)


def fresh(x):
    return [(a, b) for a, b in pieces(x, 20) if a >= 3 and x[a - 3:a].min() >= LIM and x[a:b].min() > 0]


def slope(n, y):
    n = np.log(np.array(n, float))
    return np.polyfit(n, np.array(y), 1)[0]


def main():
    print('', end='', flush=True)
    print('1. rows %d, distinct %d, without a time %d (the plan says two); timed buzzes %d, burst pulses %d'
          % (len(rows), len(uniq), len(uniq) - len(timed), sum(q[2] for v in LIST.values() for q in v), sum(not q[2] for v in LIST.values() for q in v)))
    print('   recipe, 12 tags: %.3f (%.3f to %.3f), %d gaps, %d pieces' % recipe(list(GAPS.values())))
    print('   recipe, 11 tags: %.3f (%.3f to %.3f), %d gaps, %d pieces' % recipe([GAPS[t] for t in TAGS]))
    b, u, most, big, keep = shares()
    rng = random.Random(7)
    dec = [shares(rng)[0] for _ in range(20)]
    print('2. test 1: in buzzes %.3f, in burst pulses %.3f, decoy buzzes %.3f, mostly buzz %d of %d' % (b, u, np.mean(dec), most, big))
    W, E = [], []
    for t in TAGS:
        F = fresh(GAPS[t])
        if len(F) < 15:
            continue
        x, n = GAPS[t], [b - a for a, b in F]
        W.append(slope(n, [np.log(x[a:b]).mean() for a, b in F]))
        E.append(slope(n, [np.log(x[a:a + 10]).mean() for a, b in F]))
        print('   tag %2d: pieces %d, whole %+.3f, first ten %+.3f' % (t, len(F), W[-1], E[-1]))
    print('3. test 2: whole %s, first ten %s, half of whole %+.3f' % (mean_ci(W), mean_ci(E), np.mean(W) / 2))

    print('4. burst pulses and regular clicks. The list has a column "time since last click", which the plan does not use')
    far = sum(not q[2] and q[3] >= 10 for t in TAGS for q in LIST.get(t, []))
    allb = sum(not q[2] for t in TAGS for q in LIST.get(t, []))
    n = near = 0
    for t, (L, first) in keep.items():
        x = GAPS[t]
        for l, i in zip(L, first):
            if i is not None and not l[2] and l[3] >= 10:
                n += 1
                back, k, reg = 0., i - 1, 0          # regular gaps (50 ms to 1 s) in the 10 s before the place chosen
                while k >= 0 and back + x[k] < 10:
                    back += x[k]; reg += .05 <= x[k] <= 1; k -= 1
                near += reg >= 5
    print('   listed burst pulses %d, with no regular click for 10 s or more %d; of those placed %d, on a spot with 5+ regular gaps in the 10 s before %d'
          % (allb, far, n, near))

    print('5. how much of the listed fast clicking is in the pieces at all')
    lb = sum(q[1] for t in TAGS for q in LIST.get(t, []) if q[2])
    lc = [q[1] for t in TAGS for q in LIST.get(t, []) if not q[2]]
    ps = [(GAPS[t][a:b].sum(), b - a) for t in TAGS for a, b in pieces(GAPS[t])]
    print('   listed buzzes %.0f s, listed burst pulses %.0f s (mean %.2f s), pieces %.0f s; mean piece %.0f gaps, source study 359 clicks per buzz'
          % (lb, sum(lc), np.mean(lc), sum(p for p, _ in ps), np.mean([k for _, k in ps])))
    for name, extra in (('durations as listed', 0.), ('+0.1 s each', .1), ('0.83 s each, the mean printed in the 2016 paper', None)):
        hi = tot = 0
        for t in TAGS:
            left = sum((q[1] + extra) if extra is not None else .83 for q in LIST.get(t, []) if not q[2])
            for d, k in sorted(((GAPS[t][a:b].sum(), b - a) for a, b in pieces(GAPS[t])), key=lambda v: v[0] / v[1]):
                tot += k
                if left > 0:
                    hi += k * (min(1, left / d) if d > 0 else 1); left -= d
        print('   ceiling, %s: %.1f%%' % (name, 100 * hi / tot))
    for t in TAGS:
        L = LIST.get(t, [])
        if sum(b - a for a, b in pieces(GAPS[t])) >= 1000:
            print('   tag %2d: listed buzzes %d, burst pulses %d, published recipe %.3f (%.3f to %.3f), %d gaps, %d pieces'
                  % ((t, sum(q[2] for q in L), sum(not q[2] for q in L)) + recipe([GAPS[t]])))

    print('6. missed clicks: a gap at least 1.6 times the median of the 10 gaps around it, inside pieces of 20+')
    lens, miss = [], []
    W2, E2 = [], []
    for t in TAGS:
        x, n, w, e = GAPS[t], [], [], []
        for a, b in fresh(x):
            y = x[a:b]
            med = np.array([np.median(np.delete(y[max(0, i - 5):i + 6], min(i, 5))) for i in range(len(y))])
            r = y / med
            lens.append(b - a); miss.append((r >= 1.6).mean())
            z = np.log(np.where(r >= 1.6, med, y))
            n.append(b - a); w.append(z.mean()); e.append(z[:10].mean())
        if len(n) >= 15:
            W2.append(slope(n, w)); E2.append(slope(n, e))
    lens, miss = np.array(lens), np.array(miss)
    for lo, hi in ((20, 50), (50, 100), (100, 200), (200, 10000)):
        k = (lens >= lo) & (lens < hi)
        print('   pieces of %d to %d gaps: %d, share of such gaps %.3f' % (lo, hi - 1, k.sum(), miss[k].mean()))
    print('   test 2 with those gaps set to the local median: whole %s, first ten %s' % (mean_ci(W2), mean_ci(E2)))

    print('8. slopes that one course gives for the real lengths, no noise and no link: course = mean log gap at each place, fresh pieces of 200+')
    F = [(t, a, b) for t in TAGS for a, b in fresh(GAPS[t])]
    long = [np.log(GAPS[t][a:b]) for t, a, b in F if b - a >= 200]
    top = max(b - a for _, a, b in F)
    co = np.array([np.mean([y[k] for y in long if len(y) > k]) if k < 200 else 0 for k in range(top)])
    co[200:] = co[150:200].mean()
    exp = []
    for t in TAGS:
        n = [b - a for q, a, b in F if q == t]
        if len(n) >= 15:
            exp.append(slope(n, [co[:k].mean() for k in n]))
    print('   %d pieces, gap 1 %.1f ms, 10 %.1f, 50 %.1f, 200 %.1f; expected difference first ten minus whole %+.3f, seen %+.3f; author\'s made-up course %+.2f'
          % (len(long), *(1000 * np.exp(co[[0, 9, 49, 199]])), -np.mean(exp), np.mean(E) - np.mean(W), .317))

    print('7. made-up buzzes with NO course and NO link, clicks missed by a detector, published recipe, 50 samples each')
    r = np.random.default_rng(11)
    for name, a_, b_ in (('no clicks missed', None, None), ('5% missed on average, uneven between buzzes', .5, 9.5), ('10% missed on average, uneven', 1, 9), ('10% missed, the same in all', 'c', .1)):
        S, L = [], []
        for _ in range(50):
            st = []
            for _ in range(600):
                g = np.exp(math.log(.0036) + r.normal(0, .15) + r.normal(0, .1, int(np.clip(r.normal(359, 210), 20, 900))))
                p = 0 if a_ is None else (b_ if a_ == 'c' else r.beta(a_, b_))
                keep_ = r.random(len(g)) >= p
                T = np.cumsum(g)[keep_]
                if len(T) > 2:
                    st += [np.diff(T), np.array([.1])]
            q = recipe(st)
            S.append(q[0]); L.append(q[2] < 0)
        print('   %s: slope %.3f, "law" in %d of 50' % (name, np.mean(S), sum(L)))


main()
