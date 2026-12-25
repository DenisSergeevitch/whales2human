#!/usr/bin/env python3
"""Checks chosen AFTER the planned score. python3 -I after.py FILE.xlsx   Needs numpy.

A. Labels laid over the clicks in another way: every piece is asked for the listed sound it falls into, whatever its
   length, so a sound with missed clicks still counts. Own search, own decoys, also tried on made-up dolphins.
B. Same place in the piece: other lengths, the difference, only pieces that begin inside a listed buzz.
D. How many gaps could be burst pulses at the very most, without laying anything over anything.
E. The published recipe on single dolphins. Tag 10 has 261 listed buzzes and no listed burst pulse.
F. Does the difference of B tell a course from a steady link? Made-up dolphins.
C. One course taken from the real pieces, stopped at the real lengths dealt out anew, through the published recipe.
"""
import sys, os, collections, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('score', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score.py'))
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)
STEP, EDGE, PRICE = .1, .15, 3.


def lay(x, L):
    """class of listed sound for every piece of 2+ gaps: 'buzz', 'burst' or None"""
    tau = np.concatenate([[0], np.cumsum(x)])
    R = [(a, b) for a, b in m.runs_of(x) if b - a >= 2]
    if not L or not R:
        return [None] * len(R), R
    G = int((max(t + d for t, d, _ in L) + 5) / STEP) + 1
    grid = np.zeros(G, np.int8)
    for t, d, c in L:
        grid[max(0, int((t - EDGE) / STEP)):int((t + d + EDGE) / STEP) + 1] = 1 if c == 'buzz' else 2
    V, back = np.zeros(G), []
    J = int(m.JUMP / STEP)
    prev = None
    for a, b in R:
        p = int(round((tau[a] + tau[b]) / 2 / STEP))
        w = min(b - a, 100) / 100
        # state = clock position of the piece; staying means moving by the summed time
        if prev is None:
            N, bk = np.zeros(G), np.arange(G)
        else:
            s = p - prev
            N = np.full(G, -1e9)
            N[s:] = V[:G - s] if s else V
            bk = np.arange(G) - s
            pm = np.maximum.accumulate(V)
            pi = np.maximum.accumulate(np.where(V == pm, np.arange(G), 0))
            k = s + J
            if k < G:
                alt = np.full(G, -1e9)
                alt[k:] = pm[:G - k] - PRICE
                q = alt > N
                N = np.where(q, alt, N)
                src = np.zeros(G, int)
                src[k:] = pi[:G - k]
                bk = np.where(q, src, bk)
        N = N + w * (grid > 0)
        back.append(bk.astype(np.int32))
        V, prev = N, p
    s = int(np.argmax(V))
    out = []
    for bk in reversed(back):
        out.append({0: None, 1: 'buzz', 2: 'burst'}[int(grid[s])] if 0 <= s < G else None)
        s = int(bk[s])
    return out[::-1], R


def shares(tags, sounds, rng=None):
    n = collections.Counter()
    per = {}
    for t, x in tags.items():
        L = sounds.get(t, [])
        if rng is not None:
            L = sorted((a + rng.choice([-1, 1]) * rng.uniform(3, 8), d, c) for a, d, c in L)
        lab, R = lay(x, L)
        c = collections.Counter()
        for (a, b), l in zip(R, lab):
            c[l or 'none'] += int(b - a)
        per[t] = c
        n.update(c)
    a = sum(n.values())
    return n['buzz'] / a, n['burst'] / a, n['none'] / a, per


def slopes(x, first, minrun, ok=None):
    e, w, n = [], [], []
    for a, b in m.runs_of(x):
        if b - a < minrun or a < 3 or np.any(x[a - 3:a] < m.CUT) or np.any(x[a:b] == 0) or (ok is not None and (a, b) not in ok):
            continue
        y = np.log(x[a:b])
        e.append(y[:first].mean()); w.append(y.mean()); n.append(np.log(b - a))
    if len(n) < m.MINTAG:
        return None
    n = np.array(n) - np.mean(n)
    return n @ np.array(w) / (n @ n), n @ np.array(e) / (n @ n), len(n)


def main():
    clicks, sounds, _, _ = m.load(sys.argv[1])
    keep = collections.OrderedDict((t, x) for t, x in clicks.items() if t != 14)
    rng = np.random.default_rng(m.SEED + 1)
    print('A. Made-up dolphins, share of gaps in buzzes / burst pulses / neither, then decoys')
    for b in ('absent', 'present'):
        T, S = m.world(rng, 0, b)
        print('  bursts', b, '%.2f %.2f %.2f' % shares(T, S)[:3], '| decoys %.2f %.2f %.2f' % shares(T, S, rng)[:3])
    T, S = m.world(rng, 0, 'present')
    S = {t: [(a, d, 'burst') for a, d, c in L] for t, L in S.items()}
    print('  every sound named burst', '%.2f %.2f %.2f' % shares(T, S)[:3])
    r = shares(keep, sounds)
    print('  REAL %.3f %.3f %.3f' % r[:3])
    for t, c in r[3].items():
        print('   tag', t, dict(c))
    D = np.array([shares(keep, sounds, rng)[:3] for _ in range(10)])
    print('  decoys, mean of 10: %.3f %.3f %.3f, highest buzz share %.3f' % (*D.mean(0), D[:, 0].max()))
    r14 = shares({14: clicks[14]}, {14: sounds[14]})
    print('  the copy laid on the sounds of tag 14: %.3f %.3f %.3f' % r14[:3])

    print('B. mean over dolphins (95%)')
    inb = {}
    for t, x in keep.items():
        lab, R = lay(x, sounds.get(t, []))
        inb[t] = {q for q, l in zip(R, lab) if l == 'buzz'}
    for first, minrun, only in ((10, 20, 0), (5, 20, 0), (20, 40, 0), (10, 30, 0), (10, 50, 0), (10, 20, 1)):
        P = [p for p in (slopes(x, first, minrun, inb[t] if only else None) for t, x in keep.items()) if p]
        w, e = m.ci([p[0] for p in P]), m.ci([p[1] for p in P])
        d = m.ci([p[1] - p[0] for p in P])
        print('  first %d of %d+%s: whole %+.3f (%+.3f to %+.3f), same place %+.3f (%+.3f to %+.3f), difference %+.3f (%+.3f to %+.3f), dolphins %d, pieces %d'
              % ((first, minrun, ', in listed buzzes' if only else '') + w + e + d + (len(P), sum(p[2] for p in P))))

    print('C. One course for all, taken from the pieces of 2+ gaps')
    X = np.concatenate(list(keep.values()))
    R = [(a, b) for a, b in m.runs_of(X) if b - a > 1]
    Y = [np.log(np.where(X[a:b] == 0, 0.0035, X[a:b])) for a, b in R]
    n = np.array([len(y) for y in Y])
    long = [y for y in Y if len(y) >= 200]
    course = np.array([np.mean([y[k] for y in long if len(y) > k]) for k in range(200)])
    course = np.concatenate([course, np.full(max(n), course[-50:].mean())])
    lev = np.array([(y - course[:len(y)]).mean() for y in Y if len(y) >= 20])
    sd = np.concatenate([np.diff(y) for y in long]).std() / np.sqrt(2)
    print('  course from %d pieces of 200+ gaps: gap 1 %.1f ms, 10 %.1f, 50 %.1f, later %.1f'
          % (len(long), *(1000 * np.exp(course[[0, 9, 49, -1]]))))
    s = []
    for _ in range(50):
        l = rng.permutation(n)
        st = []
        for k in l:
            st += [.1, *np.minimum(np.exp(course[:k] + rng.choice(lev) - lev.mean() + rng.normal(0, sd, k)), .01599)]
        s.append(m.published(np.array(st))[:3])
    s = np.array(s)
    print('  published recipe on 50 such tables: slope %.3f (%.3f to %.3f), interval below 0 in %d of 50'
          % (s[:, 0].mean(), s[:, 0].min(), s[:, 0].max(), (s[:, 2] < 0).sum()))

    print('D. Ceiling for burst pulses')
    lo = hi = tot = sb = sp_ = 0
    for t, x in keep.items():
        p = [(x[a:b].sum(), b - a) for a, b in m.runs_of(x) if b - a > 1]
        left = sum(d + .1 for _, d, c in sounds.get(t, []) if c == 'burst')      # +0.1 s for rounding
        sb += left; sp_ += sum(q for q, _ in p); tot += sum(k for _, k in p)
        g = 0
        for q, k in sorted(p, key=lambda v: v[0] / v[1]):                          # fill with the fastest pieces first
            if left <= 0:
                break
            g += k * (min(1, left / q) if q > 0 else 1); left -= q
        hi += g
    nb = sum(c == 'burst' for t in keep for _, _, c in sounds.get(t, []))
    nz = sum(c == 'buzz' for t in keep for _, _, c in sounds.get(t, []))
    print('  listed burst pulses %d, %.0f s with rounding; pieces %.0f s, %d gaps; listed buzzes %d' % (nb, sb, sp_, tot, nz))
    print('  at most %.0f gaps, %.1f%%, if every listed burst pulse were there and were the fastest pieces' % (hi, 100 * hi / tot))
    print('  with 45 clicks each, the average of the source study: %.1f%%' % (100 * nb * 44 / tot))

    print('E. Published recipe by dolphin')
    for t, x in keep.items():
        if sum(b - a > 1 for a, b in m.runs_of(x)) >= 50:
            print('  tag %d: %.3f (%.3f to %.3f), %d gaps in %d pieces' % ((t,) + m.published(x)))

    print('F. Difference between same place and whole piece, 100 made-up samples each, mean (2.5 to 97.5%)')
    for link, course_ in ((0., True), (-.2, True), (-.2, False)):
        d = []
        for _ in range(100):
            T, _s = m.world(rng, link, course=course_)
            P = list(m.place_slopes(T).values())
            d.append(np.mean([p[1] - p[0] for p in P]))
        print('  link %.1f, %s: %+.3f (%+.3f to %+.3f)' % (link, 'one course' if course_ else 'steady', np.mean(d), *np.percentile(d, [2.5, 97.5])))


if __name__ == '__main__':
    main()
