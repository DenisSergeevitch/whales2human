"""T-2919. Factor each scored probability with no new fit at the finer levels."""
from bisect import bisect_left
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

EXP = Path(__file__).resolve().parents[1]
for fn, pin in [
    ('lead_placebo.py', 'a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c'),
    ('lead_placebo_may.py', 'cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8')
]:
    if sha256((EXP/fn).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != pin:
        raise ValueError('Use the T-865 revision of '+fn)
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


def link(a, b):
    # Slots: unit, origin end, elapsed, event, returned duration, tag, cluster.
    return a[6] == b[6] and a[3] and a[4] is not None and a[1]+a[2]+a[4] == b[1]


def features(tg, clean, t, sec):
    h = L.base_x(tg, t)
    d = sec//5
    earlier = L.base_x(tg, t-d)
    on = tg.on
    return h + [
        int(L.count(on, t-sec, t) > 0),
        int(L.count(on, t, t+sec) > 0),
        int(L.count(clean.on, t-sec, t) > 0)
    ] + earlier + [
        int(L.count(on, t-sec, t-d) > 0),
        int(L.count(on, t-2*sec, t-sec-d) > 0),
        int(bisect_left(on, t+d) < bisect_left(on, t+sec))
    ]


class Panel:
    def __init__(self, root, name):
        self.name = name
        if name == 'home':
            L.U = L.SEC = 10**22
            rows, dates = L.load(root)
        else:
            rows, dates = M.load(root, views=name == 'views'), M.DATES
            if name == 'clean':
                rows = [r for r in rows if r.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')]
        L.flag_duplicates(rows, dates)
        rows = [r for r in rows if not r.unit.startswith('screen:')]
        self.iv, _ = L.build_intervals(rows, dates)
        sec = self.sec = L.SEC
        by_unit = defaultdict(list)
        for w in rows:
            by_unit[w.unit].append(w)
        clocks = {u: L.Tag(v) for u, v in by_unit.items()}
        screen = L.screened(rows, by_unit)
        order = []
        by_tag = defaultdict(list)
        for j, w in enumerate(self.iv):
            by_tag[w[5]].append(j)
            order.append(order[-1]+1 if j and link(self.iv[j-1], w) else 0)

        # Each event owns a risk set starting with itself. Mate is a row
        # index, or the case itself when the pair contains one survivor.
        cases, starts, x, clusters, mates, opponents, halves = [], [], [], [], [], [], []
        for i, w in enumerate(self.iv):
            if not w[3]:
                continue
            first = len(x)
            cases.append(i)
            starts.append(first)
            mate, opp = [first, first], [i, i]
            for j in [i]+[k for k in by_tag[w[5]] if k != i]:
                u, end, length, _, _, _, cl = self.iv[j]
                if length < w[2]:
                    continue
                if abs(i-j) == 1 and link(*self.iv[min(i,j):max(i,j)+1]):
                    parity = order[min(i, j)] % 2
                    mate[parity], opp[parity] = len(x), j
                t = end+w[2]
                clusters.append(cl == w[6])
                halves.append(cl[1] % 2)
                x.append(features(clocks[u], screen[u], t, sec))
            mates.append(mate)
            opponents.append(opp)
        self.x = np.array(x, float)
        self.first = np.array(starts)
        self.sets = np.repeat(np.arange(len(cases)), np.diff(starts+[len(x)]))
        self.case = np.array(cases)
        self.same = np.array(clusters)
        self.control = np.array(halves)
        self.mate = np.array(mates)
        self.opp = np.array(opponents)
        self.eligible = self.mate != self.first[:, None]
        self.strict = self.eligible & np.array([
            [self.iv[k][3] and self.iv[k][2] > self.iv[i][2] for k in pair]
            for i, pair in zip(cases, opponents)])
        self.date = np.array([dates[self.iv[i][5]] for i in cases])
        self.unit = np.array([self.iv[i][0] for i in cases])
        self.days = sorted(set(self.date))
        self.gate()

    def gate(self):
        n = len(self.case)
        z = self.x[:, 4]
        observed = int(z[self.first].sum())
        expected = (self.sum(z)/self.sum(np.ones(len(z)))).sum()
        print(self.name, 'waits events tags dates clusters O E', len(self.iv), n,
              len({w[5] for w in self.iv}), len(self.days), len({w[6] for w in self.iv}),
              observed, f'{expected:.6f}')
        if self.name in ('home', 'may'):
            m, count, hits, mean = (1002, 959, 262, 135.90) if self.name == 'home' else (258, 248, 53, 28.14)
            assert (len(self.iv), n, observed) == (m, count, hits) and abs(expected-mean) <= .01
        elif self.name == 'views':
            assert (len(self.iv), n) == (244, 234)

    def sum(self, v):
        return np.add.reduceat(v, self.first, axis=0)

    def factor(self, eta):
        # Log probabilities of cluster, pair conditional on cluster, winner in pair.
        m = np.maximum.reduceat(eta, self.first)
        v = np.exp(eta-m[self.sets])
        total = self.sum(v)
        cluster = self.sum(v*self.same)
        win = v[self.first, None]
        pair = win+v[self.mate]*self.eligible
        a = np.log(cluster/total)
        b = np.log(pair/cluster[:, None])
        c = np.log(win/pair)
        assert np.allclose(a[:, None]+b+c, np.log(win/total[:, None]), atol=1e-11, rtol=0)
        return np.column_stack((a, b.mean(1), c.mean(1))), c


class Fits:
    """Ridge conditional logit. Derivatives of each risk-set log sum."""
    def __init__(self, panel, cols):
        self.p = panel
        self.cols = cols
        self.x = np.ascontiguousarray(panel.x[:, cols])
        self.cache = {}

    def fit(self, omit):
        key = tuple(sorted(set(omit)))
        if key in self.cache:
            return self.cache[key]
        p, x = self.p, self.x
        use = ~np.isin(p.date, key)
        w = np.zeros(x.shape[1])
        actual = x[p.first[use]].sum(0)
        for _ in range(40):
            logits = x @ w
            v = np.exp(logits-np.maximum.reduceat(logits, p.first)[p.sets])
            weight = (use/p.sum(v))[p.sets]*v
            means = p.sum(x*weight[:, None])
            grad = actual-means.sum(0)-w
            if np.max(abs(grad)) < 1e-8:
                break
            info = x.T @ (x*weight[:, None])-means.T @ means+np.eye(len(w))
            w += np.linalg.solve(info, grad)
        else:
            raise ArithmeticError('no convergence')
        self.cache[key] = w.copy()
        return w

    def logits(self, target, omit=()):
        if target is not self.p:
            return target.x[:, self.cols] @ self.fit(omit)
        pred = np.zeros(len(self.x))
        for day in target.days:
            if day not in omit:
                k = (target.date == day)[target.sets]
                pred[k] = self.x[k] @ self.fit((*omit, day))
        return pred


def local(p, base, full):
    # Direct two-alternative log odds give the same last factor.
    def log_choice(v):
        return -np.logaddexp(0., v[p.mate]-v[p.first, None])
    return (log_choice(full)-log_choice(base))*p.eligible


def decompose(p, base, full, label):
    b, m = p.factor(base)
    f, n = p.factor(full)
    g, v = f-b, n-m
    assert np.max(abs(v-local(p, base, full))) < 1e-10
    print(label, p.name, 'loss H/full then G episode/pair/local/total, G per contest',
          *(f'{z:+.8f}' for z in (-b.sum(1).mean(), -f.sum(1).mean(), *g.mean(0),
                                  g.sum(1).mean(), v[p.eligible].mean())))
    return g, v


def matching(p, v):
    # Each eligible edge is indexed by its earlier origin. Keep cardinality first.
    edges = {}
    for i, parity in zip(*np.where(p.strict)):
        key = min(p.case[i], p.opp[i, parity])
        assert key not in edges
        edges[key] = v[i, parity]
    before = last = (0, 0., 0.)
    for k in range(len(p.iv)-1):
        best = last
        if k in edges:
            take = (before[0]+1, before[1]+edges[k], before[2]+edges[k])
            if take[0] == last[0]:
                best = (take[0], min(last[1], take[1]), max(last[2], take[2]))
            elif take[0] > last[0]:
                best = take
        before, last = last, best
    print('max disjoint and gain bounds', last[0], *(f'{x/last[0]:+.8f}' for x in last[1:]))
    return last


def rate(name, v, k):
    print(name, k.sum(), f'{v[k].mean():+.8f}' if k.any() else '-')


def detail(p, base, g, v):
    print('contests and singleton decisions over two tilings', p.eligible.sum(), (~p.eligible).sum())
    print('case events with zero, one, two competitors across tilings',
          *np.bincount(p.eligible.sum(1), minlength=3))
    for j in (0, 1):
        rate('offset '+str(j), v[:, j], p.eligible[:, j])
    rate('strict', v, p.strict)
    rate('case first', v, p.eligible & (p.case[:, None] < p.opp))
    rate('case second', v, p.eligible & (p.case[:, None] > p.opp))
    ends = np.array([w[1] for w in p.iv], dtype=object)
    rate('within 10s', v, p.eligible & (abs(ends[p.case, None]-ends[p.opp]) <= 10*p.sec))
    z = p.x[:, 4]
    dz = z[p.first, None]-z[p.mate]
    print('strict case only, rival only, both, neither',
          *(int((p.strict & mask).sum()) for mask in
            (dz > 0, dz < 0, (dz == 0) & (z[p.mate] > 0), (dz == 0) & (z[p.mate] == 0))))
    print('date N events, total G, contests, G per contest, strict exposed wins/losses')
    daily = []
    for d in p.days:
        take = p.date == d
        k = take[:, None] & p.eligible
        strict = take[:, None] & p.strict
        print(d, take.sum(), f'{g[take].sum(1).mean():+.8f}', k.sum(),
              f'{v[k].mean():+.8f}' if k.any() else '-', (strict & (dz > 0)).sum(), (strict & (dz < 0)).sum())
        if k.any():
            daily.append((k.sum(), v[k].mean()))
    print('equal date local gain and positive/eligible days with >=10 contests',
          f'{np.mean([w for _, w in daily]):+.8f}', sum(n >= 10 and w > 0 for n, w in daily),
          sum(n >= 10 for n, _ in daily))
    for fn in (np.argmin, np.argmax):
        i, j = np.unravel_index(fn(v), v.shape)
        a, b = p.iv[p.case[i]], p.iv[p.opp[i, j]]
        print('example unit, E1, E2, elapsed, local G', a[0],
              *(f'{x/p.sec:.6f}' for x in (a[1], b[1], a[2])), f'{v[i,j]:+.8f}')
    matching(p, v)
    diff = p.factor(base+p.control)[0]-p.factor(base)[0]
    assert np.max(abs(diff[:, 1:])) < 1e-10
    print('cluster-only change', *(f'{x:+.8f}' for x in diff.mean(0)))
    odds = base[p.first, None]-base[p.mate]
    tilt = odds + np.log(2)*dz
    effect = -np.logaddexp(0, -tilt)+np.logaddexp(0, -odds)
    reverse = -np.logaddexp(0, tilt)+np.logaddexp(0, odds)
    for name, prob in [('H', expit(odds)), ('H doubled', expit(tilt))]:
        rate('expected '+name, effect*prob+reverse*(1-prob), p.strict)
    rate('observed H doubled', effect, p.strict)
    if p.name == 'may':
        for unit in sorted(set(p.unit)):
            rate('omit '+unit, v, p.eligible & (p.unit[:, None] != unit))

H = [0, 1, 2, 3]
OLD = [7, 8, 9, 10]
MODELS = {'H': H, 'past': H+[4], 'screen': H+[6], 'future': H+[5], 'both': H+[4, 5],
          'earlyH': OLD, 'buffer': OLD+[11], 'older': OLD+[12], 'mirror': OLD+[13]}
CHECK = [('H', 'screen'), ('earlyH', 'buffer'), ('H', 'future'), ('future', 'both'),
         ('past', 'both'), ('earlyH', 'older'), ('earlyH', 'mirror'), ('uniform', 'fixed')]


def run(root):
    home, may = [Panel(root, s) for s in ('home', 'may')]
    fits = {name: Fits(home, cols) for name, cols in MODELS.items()}
    print('H+A slopes', *(f'{x:+.8f}' for x in fits['past'].fit(())))
    for p in (home, may):
        h, a = (fits[k].logits(p) for k in ('H', 'past'))
        if p is home:
            assert abs((p.factor(a)[0]-p.factor(h)[0]).sum(1).mean()-.06543) <= .00002
            print('T-737 gates passed')
        g, v = decompose(p, h, a, 'primary')
        detail(p, h, g, v)
        logits = {key: f.logits(p) for key, f in fits.items()}
        logits.update(uniform=h*0, fixed=np.log(2)*p.x[:, 4])
        for left, right in CHECK:
            decompose(p, logits[left], logits[right], left+' vs '+right)
    for alt in ('clean', 'views'):
        p = Panel(root, alt)
        decompose(p, fits['H'].logits(p), fits['past'].logits(p), 'transfer')
    for day in home.days:
        h, a = (fits[k].logits(home, (day,)) for k in ('H', 'past'))
        rate('refit without '+day, local(home, h, a), home.eligible & (home.date[:, None] != day))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
