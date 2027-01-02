#!/usr/bin/env python3
"""Risso's dolphins and 'longer sequences have shorter parts': which sounds are in the table?

  python3 -I score.py synth               made-up dolphins only, no data
  python3 -I score.py counts FILE.xlsx    counts only, no intervals compared
  python3 -I score.py gate   FILE.xlsx    rebuilds the published number
  python3 -I score.py score  FILE.xlsx    the planned score
Needs numpy. The rules are in plan.md.
"""
import sys, re, zipfile, collections
import xml.etree.ElementTree as ET
import numpy as np

CUT = 0.016          # s, cut of the paper
DUR_TOL = 0.2        # s, run group against listed duration
OFF_TOL = 0.15       # s, clock agreement inside one stretch
JUMP = 9.7           # s, silences over 10 s are missing from the click table
COST = 2.5           # price of a new stretch, in matched sounds
PLACE = 10           # first intervals compared at the same place
MINRUN = 20          # run length for the same-place test
MINTAG = 15          # runs per dolphin for the same-place test
SEED = 20261224


# ---------- reading ----------
def sheets(path):
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns + 'si'):
            shared.append(''.join(t.text or '' for t in si.iter(ns + 't')))
    out = []
    for name in ('xl/worksheets/sheet1.xml', 'xl/worksheets/sheet2.xml'):
        rows = []
        for _, el in ET.iterparse(z.open(name)):
            if el.tag == ns + 'row':
                r = {}
                for c in el.iter(ns + 'c'):
                    v = c.find(ns + 'v')
                    if v is None:
                        continue
                    col = re.match('[A-Z]+', c.get('r')).group()
                    r[col] = shared[int(v.text)] if c.get('t') == 's' else v.text
                if r:
                    rows.append(r)
                el.clear()
        out.append(rows[1:])
    return out


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def load(path):
    a, b = sheets(path)
    clicks = collections.OrderedDict()
    for r in b:
        clicks.setdefault(int(num(r['A'])), []).append(num(r['B']))
    clicks = collections.OrderedDict((k, np.array(v)) for k, v in clicks.items())
    seen, sounds, raw = set(), collections.defaultdict(list), 0
    for r in a:
        raw += 1
        key = tuple(r.get(c, '') for c in 'ABCDEFG')
        if key in seen:
            continue
        seen.add(key)
        t, d = num(r.get('B')), num(r.get('C'))
        if t == t and d == d:
            sounds[int(num(r['A']))].append((t, d, 'buzz' if num(r['D']) == 1 else 'burst'))
    return clicks, {k: sorted(v) for k, v in sounds.items()}, raw, len(seen)


# ---------- runs and the published model ----------
def runs_of(x):
    """start and end index of every run of intervals below the cut"""
    f = np.concatenate([[0], (x < CUT).astype(int), [0]])
    d = np.diff(f)
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def mixed_slope(y, x, g):
    """ML fit of y ~ x + (1|g): slope and Wald standard error"""
    _, g = np.unique(g, return_inverse=True)
    n = np.bincount(g).astype(float)
    X = np.column_stack([np.ones_like(x), x])
    N = len(y)
    XX, Xy, yy = X.T @ X, X.T @ y, y @ y
    sX = np.column_stack([np.bincount(g, X[:, 0]), np.bincount(g, X[:, 1])])
    sy = np.bincount(g, y)

    def fit(lr):
        r = np.exp(lr)
        w = r / (1 + n * r)
        A = XX - (sX * w[:, None]).T @ sX
        b = Xy - (sX * w[:, None]).T @ sy
        c = yy - np.sum(w * sy * sy)
        beta = np.linalg.solve(A, b)
        s2 = (c - b @ beta) / N
        return N * np.log(s2) + np.sum(np.log1p(n * r)), beta, s2 * np.linalg.inv(A)
    lo, hi = -10., 6.
    phi = (np.sqrt(5) - 1) / 2
    for _ in range(60):
        a, b = hi - phi * (hi - lo), lo + phi * (hi - lo)
        if fit(a)[0] < fit(b)[0]:
            hi = b
        else:
            lo = a
    _, beta, V = fit((lo + hi) / 2)
    return beta[1], np.sqrt(V[1, 1])


def published(stream):
    """the paper's recipe on one stream of intervals"""
    R = runs_of(stream)
    dur = np.concatenate([stream[a:b] for a, b in R])
    seq = np.repeat(np.arange(len(R)), [b - a for a, b in R])
    ln = np.repeat([b - a for a, b in R], [b - a for a, b in R])
    dur = np.where(dur == 0, dur[dur != 0].mean(), dur)
    k = ln > 1
    y, x = np.log(dur[k]), np.log(ln[k])
    z = lambda v: (v - v.mean()) / v.std(ddof=1)
    s, se = mixed_slope(z(y), z(x), seq[k])
    return s, s - 1.96 * se, s + 1.96 * se, int(k.sum()), len(np.unique(seq[k]))


# ---------- laying the listed sounds over the click stream ----------
def align(x, sounds):
    """Class-blind. For each sound the runs it covers, or [].
    The click table has no clock and leaves out silences over 10 s, so the difference between listed time
    and summed time is constant in a stretch and jumps up by 10 s or more between stretches."""
    tau = np.concatenate([[0], np.cumsum(x)])
    R = [(a, b) for a, b in runs_of(x) if b - a >= 2]
    if not R or not sounds:
        return [[] for _ in sounds], R
    S = np.array([tau[a] for a, b in R])
    E = np.array([tau[b] for a, b in R])
    cand = []
    for t, d, _ in sounds:
        last = np.searchsorted(S, S + d + DUR_TOL, 'right') - 1
        # last run that still ends inside the listed duration
        ok = []
        for i, j in enumerate(last):
            while j > i and E[j] - S[i] > d + DUR_TOL:
                j -= 1
            if abs(E[j] - S[i] - d) <= DUR_TOL:
                ok.append((i, j))
        cand.append(ok)
    O = np.unique(np.round([t - S[i] for (t, d, _), c in zip(sounds, cand) for i, j in c], 1))
    if not len(O):
        return [[] for _ in sounds], R
    prev = np.searchsorted(O, O - JUMP, 'right')          # states an upward jump may come from
    V = np.zeros(len(O))
    back = []
    for k, ((t, d, _), c) in enumerate(zip(sounds, cand)):
        if k:
            pm = np.maximum.accumulate(V)
            pi = np.maximum.accumulate(np.where(V == pm, np.arange(len(O)), 0))
            j = np.where(prev > 0, pm[np.maximum(prev - 1, 0)] - COST, -1e9)
            jmp = j > V
            back.append(np.where(jmp, pi[np.maximum(prev - 1, 0)], np.arange(len(O))))
            V = np.where(jmp, j, V)
        m = np.zeros(len(O), bool)
        for i, _j in c:
            o = t - S[i]
            m[np.searchsorted(O, o - OFF_TOL):np.searchsorted(O, o + OFF_TOL, 'right')] = True
        V = V + m
    s = int(np.argmax(V))
    path = [s]
    for b in reversed(back):
        s = int(b[s])
        path.append(s)
    path.reverse()
    used, out = set(), []
    for (t, d, _), c, s in zip(sounds, cand, path):
        best = [(abs(t - S[i] - O[s]), i, j) for i, j in c if abs(t - S[i] - O[s]) <= OFF_TOL]
        cover = []
        if best:
            _, i, j = min(best)
            cover = [r for r in range(i, j + 1) if r not in used]
            used.update(cover)
        out.append(cover)
    return out, R


def coverage(tags, sounds, rng=None):
    """intervals of the published table that lie in listed buzzes, in listed bursts, in neither"""
    rows = {}
    for t in tags:
        L = sounds.get(t, [])
        if rng is not None:                                # decoy: each sound at a wrong time
            L = sorted((a + rng.choice([-1, 1]) * rng.uniform(3, 8), d, c) for a, d, c in L)
        cov, R = align(tags[t], L)
        n = collections.Counter()
        for (a, d, c), rr in zip(L, cov):
            n['listed ' + c] += 1
            n['placed ' + c] += bool(rr)
            n[c] += sum(R[r][1] - R[r][0] for r in rr)
        n['all'] = sum(b - a for a, b in R)
        rows[t] = n
    return rows


def label_verdict(rows, decoy):
    tot = sum(rows.values(), collections.Counter())
    dec = sum(decoy.values(), collections.Counter())
    bz, bu, de = tot['buzz'] / tot['all'], tot['burst'] / tot['all'], dec['buzz'] / dec['all']
    big = [r for r in rows.values() if r['all'] >= 1000]
    most = sum(r['buzz'] > 5 * r['burst'] for r in big)
    v = 'undecided'
    if bz >= .70 and bu <= .10 and de <= .15 and most >= 2 / 3 * len(big):
        v = 'hunting buzzes'
    elif bu >= .30 and de <= .15:
        v = 'the label holds'
    return v, bz, bu, de, most, len(big)


# ---------- same place in the run ----------
def place_slopes(tags):
    out = {}
    for t, x in tags.items():
        early, whole, n = [], [], []
        for a, b in runs_of(x):
            if b - a < MINRUN or a < 3 or np.any(x[a - 3:a] < CUT) or np.any(x[a:b] == 0):
                continue
            y = np.log(x[a:b])
            early.append(y[:PLACE].mean())
            whole.append(y.mean())
            n.append(np.log(b - a))
        if len(n) >= MINTAG:
            n = np.array(n)
            n = n - n.mean()
            out[t] = (n @ np.array(whole) / (n @ n), n @ np.array(early) / (n @ n), len(n))
    return out


T975 = {2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201}


def ci(v):
    v = np.array(v)
    h = T975[len(v) - 1] * v.std(ddof=1) / np.sqrt(len(v))
    return v.mean(), v.mean() - h, v.mean() + h


def place_verdict(P):
    if len(P) < 4:
        return 'undecided', None, None
    w, e = ci([p[0] for p in P.values()]), ci([p[1] for p in P.values()])
    if w[2] >= 0:
        v = 'not shown inside dolphins'
    elif e[2] < 0:
        v = 'faster from the start'
    elif e[1] > w[0] / 2:
        v = 'one course is enough'
    else:
        v = 'undecided'
    return v, w, e


# ---------- made-up dolphins ----------
COUNTS = [50, 18, 96, 35, 24, 85, 19]   # buzzes per made-up dolphin, close to the usable runs in the real table


def world(rng, link=0., bursts='absent', nbuzz=COUNTS, tagsd=.1, course=True):
    """link 0: every buzz runs down the same course and stops at a random click.
    link b: the whole buzz is faster by b per unit of log length, give or take tagsd between dolphins.
    course False: the intervals do not change along a buzz."""
    tags, sounds = collections.OrderedDict(), {}
    for t, nb in enumerate(nbuzz):
        ev = [('buzz',)] * nb + [('burst',)] * max(3, nb // 4)
        rng.shuffle(ev)
        lk = link + rng.normal(0, tagsd) * (link != 0)
        lev, iv, T, L = rng.normal(0, .15), [], 0., []
        for (c,) in ev:
            for q in rng.lognormal(np.log(.14), .3, rng.integers(20, 400)):
                q = max(q, .02)
                iv.append(q)
                T += q
            if rng.random() < .1:                          # long silence, missing from the table
                T += rng.uniform(12, 300)
            if c == 'buzz':
                n = int(np.clip(rng.lognormal(5.0, .8), 8, 900))
                k = np.arange(n)
                y = np.log(.0032 + .009 * np.exp(-k / 25) * course) + lev + rng.normal(0, .15) + rng.normal(0, .12, n)
                y += lk * (np.log(n) - 5)
            else:
                n = int(np.clip(rng.lognormal(3.3, .8), 5, 300))
                y = np.full(n, np.log(.005)) + rng.normal(0, .25) + rng.normal(0, .12, n)
            q = np.minimum(np.exp(y), .0155 if c == 'burst' else 1)
            L.append((round(T, 1), round(q.sum(), 1), c))
            T += q.sum()
            if c == 'buzz' or bursts == 'present':
                if n > 60 and rng.random() < .3:           # a missed stretch cuts the sound in two
                    i = rng.integers(20, n - 20)
                    q[i] = .05
                    T += .05
                iv += list(q)
            else:                                          # the gap between two clicks spans the unlisted burst
                iv[-1] += q.sum()
        tags[t], sounds[t] = np.array(iv), L
    return tags, sounds


def synth(n=200):
    rng = np.random.default_rng(SEED)
    print('published recipe and same-place rule, %d made-up samples of %d dolphins each' % (n, len(COUNTS)))
    print('planted link | recipe interval below 0 | median recipe slope | verdicts of the same-place rule')
    for link, course in ((0., True), (0., False), (-.1, True), (-.2, True), (-.3, True), (-.2, False)):
        low, sl, V = 0, [], collections.Counter()
        for _ in range(n):
            tags, _s = world(rng, link, course=course)
            p = published(np.concatenate(list(tags.values())))
            low += p[2] < 0
            sl.append(p[0])
            V[place_verdict(place_slopes(tags))[0]] += 1
        print('%5.1f, %s | %.2f | %+.2f | %s' % (link, 'speeds up along the buzz' if course else 'steady buzz', low / n, np.median(sl), dict(V)))
    print('placing the sounds: 40 samples each')
    for b in ('absent', 'present', 'only'):
        V, sh, pl = collections.Counter(), [], collections.Counter()
        for _ in range(40):
            tags, sounds = world(rng, 0, 'absent' if b == 'absent' else 'present')
            if b == 'only':                                # planted artefact: the table holds bursts under wrong names
                sounds = {t: [(a, d, 'burst') for a, d, c in L] for t, L in sounds.items()}
            c = coverage(tags, sounds)
            pl.update(sum(c.values(), collections.Counter()))
            r = label_verdict(c, coverage(tags, sounds, rng))
            V[r[0]] += 1
            sh.append(r[1:4])
        print(b, 'share in buzzes %.2f, in bursts %.2f, decoys %.2f' % tuple(np.mean(sh, 0)),
              '| placed: buzzes %.2f, bursts %.2f |' % tuple(pl['placed ' + c] / max(1, pl['listed ' + c]) for c in ('buzz', 'burst')), dict(V))


def main():
    mode = sys.argv[1]
    if mode == 'synth':
        return synth()
    clicks, sounds, raw, uniq = load(sys.argv[2])
    print('sound rows', raw, 'distinct', uniq, '| intervals', sum(map(len, clicks.values())), 'dolphins', len(clicks))
    a, b = clicks[13], clicks[14]
    m = min(len(a), len(b))
    diff = np.where(a[:m] != b[:m])[0]
    print('tags 13 and 14: lengths', len(a), len(b), 'identical up to row', diff[0] if len(diff) else m)
    if mode == 'counts':
        for t, x in clicks.items():
            R = runs_of(x)
            f = [r for r in R if r[1] - r[0] >= MINRUN and r[0] >= 3 and not np.any(x[r[0] - 3:r[0]] < CUT)]
            print('tag', t, 'intervals', len(x), 'fast', int((x < CUT).sum()), 'runs of 2+', sum(q - p > 1 for p, q in R),
                  'fresh runs of 20+', len(f), 'listed', dict(collections.Counter(c for _, _, c in sounds.get(t, []))))
        return
    print('published recipe, all 12: slope %.3f (%.3f to %.3f), %d intervals in %d sequences'
          % published(np.concatenate(list(clicks.values()))))
    if mode == 'gate':
        return
    keep = collections.OrderedDict((t, x) for t, x in clicks.items() if t != 14)
    print('without the copy (tag 14): slope %.3f (%.3f to %.3f), %d intervals in %d sequences'
          % published(np.concatenate(list(keep.values()))))
    rng = np.random.default_rng(SEED)
    rows = coverage(keep, sounds)
    decs = [coverage(keep, sounds, rng) for _ in range(20)]
    decoy = {i: sum(d.values(), collections.Counter()) for i, d in enumerate(decs)}
    for t, n in rows.items():
        print('tag', t, dict(n))
    print('TEST 1: %s. In buzzes %.3f, in bursts %.3f, decoy buzzes %.3f, dolphins mostly buzz %d of %d' % label_verdict(rows, decoy))
    P = place_slopes(keep)
    for t, p in P.items():
        print('tag %d: whole run %+.3f, first %d intervals %+.3f, runs %d' % (t, p[0], PLACE, p[1], p[2]))
    v, w, e = place_verdict(P)
    print('TEST 2: %s. Whole run %s, same place %s' % (v, w, e))


if __name__ == '__main__':
    main()
