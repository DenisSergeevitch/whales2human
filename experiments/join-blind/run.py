"""Conditional start forecasts with and without timely source labels."""
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

import numpy as np

S = 10**22
MARCH = "2015-03-02"
MANIFEST = Path(__file__).resolve().parents[1] / 'wearer-join.sha256'
PAIRED = {'2015-04-01': '2015-03-31', '2016-05-13': '2016-05-12'}
DATES = {
    '2014-04-16': '106ab', '2014-04-24': '114ab', '2014-04-29': '119ab',
    MARCH: '061b', '2015-03-19': '078abc', '2015-03-26': '085a',
    '2015-03-31': '090ab', '2015-04-01': '091ab', '2015-04-07': '097a',
    '2015-04-10': '100ab', '2016-04-12': '103a', '2016-04-24': '115b',
    '2016-05-12': '133ab', '2016-05-13': '134a'}
EXPECTED = {'sw'+x[:3]+suffix: d for d, x in DATES.items() for suffix in x[3:]}


def streams(root):
    files = {}
    for line in MANIFEST.read_text().splitlines():
        digest, name = line.split()
        path = root/name
        assert sha256(path.read_bytes()).hexdigest() == digest
        files[name.split('/')[0]] = path
    dates = {}
    with files['S01'].open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            d, m, y = map(int, r['Date'].strip().replace('/', '-').split('-'))
            dates[r['codaNUM2018']] = f'{y:04}-{m:02}-{d:02}'
    votes = defaultdict(Counter)
    marks = defaultdict(lambda: [set(), set()])
    starts = defaultdict(dict)
    stats = Counter()
    with files['S19A'].open(encoding='utf-8-sig', newline='') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag, key = r['Tag'], r['codaNUM2018']
            if key in dates:
                votes[tag][dates[key]] += 1
            role = r['Focal'].strip()
            stats['rows'] += 1
            if not role:
                stats['unlabeled'] += 1
                continue
            side = {'0.0': 0, '1.0': 1}[role]
            now = int(Decimal(r['TsTo']) * S)
            if side:
                starts[tag].setdefault(now, line)
            marks[tag][side].add(now)
            for j in range(1, min(41, int(r['nClicks']))):
                dt = int(Decimal(r['ICI'+str(j)]) * S)
                if dt <= 0:
                    break
                now += dt
                marks[tag][side].add(now)
    assert {k: c.most_common(1)[0][0] for k, c in votes.items()} == EXPECTED
    for tag in sorted(marks):
        a, b = marks[tag]
        stats.update({'A': len(a), 'B': len(b), 'cross-role ties': len(a & b),
                      'starts': len(starts[tag]), 'views': 1})
        yield tag, sorted(a), sorted(b), sorted(a | b), starts[tag]
    print('input', dict(stats))


def restarts(seq):
    return [x for j, x in enumerate(seq) if not j or x-seq[j-1] > S]


def segment_ends(u):
    final = {}
    for j in reversed(range(len(u))):
        if j == len(u)-1 or u[j+1]-u[j] > 30*S:
            last = u[j]
        final[u[j]] = last
    return final


@dataclass
class Set:
    date: str
    tag: str
    line: int
    e: int
    anchors: list
    x: np.ndarray

    @property
    def group(self):
        return PAIRED.get(self.date, self.date)


# H = 0:4. K = H and 4:12. All later columns are binary.
H, K = list(range(4)), list(range(12))
P, D, Q, R, EXPIRED, UNCERTAIN, START = range(12, 19)
PRIMARY = {'K': K, 'KP': K+[P], 'KD': K+[D]}


def predictors(a, b, u, live):
    ar, br, ur = map(restarts, (a, b, u))
    ends = [x for x, y in zip(a, a[1:]) if y-x > S]
    final = segment_ends(u)

    def row(v, e):
        t = v+e
        c = t-S
        cutoff = c if live else t
        # Each settled end must precede another already visible restart.
        n = left(ar, cutoff)
        closed = max(0, n-1)
        j = left(ends, t-2*S, 0, closed)
        count = j - left(ends, t-60*S, 0, closed)
        recent = j < closed
        if n:
            last = a[left(a, cutoff)-1]
            if cutoff-last > S//4:
                count += t-60*S <= last < t-2*S
                recent |= last >= t-2*S
        h = [log1p(left(br, cutoff)-left(br, t-60*S)),
             log1p(left(ar, c)-left(ar, t-60*S)), log1p(count), recent]
        ix = [left(u, c+i*(S//5)) for i in range(6)]
        activity = [log1p(y-x) for x, y in zip(ix, ix[1:])]
        active = ix[0] != ix[-1]
        p = left(ur, t) != left(ur, c)
        q = False
        if active:
            first, last = u[ix[0]], u[ix[-1]-1]
            activity += [1, (t-first)/S, (t-last)/S]
            prior = left(a, c)
            q = not prior or first-a[prior-1] > S
            if live:
                assert p == (q and first-v > S)
        else:
            activity += [0]*3
            assert not p
        shift = left(ur, t-10*S) != left(ur, t-11*S)
        # These last three fields are diagnostics only in the live panel.
        r = left(ar, t) != left(ar, c)
        expired = left(b, t) != left(b, c)
        if live:
            assert expired or r == q
        else:
            # Reconstruct R with A through the anchor and blind clicks after.
            prefix = a[left(a, t-2*S):right(a, v)]
            suffix = u[max(right(u, v), left(u, t-2*S)):left(u, t)]
            assert r == any(x >= c for x in restarts(prefix+suffix))
            assert e <= 2*S or r == p
        return h + activity + [p, shift, q, r, expired, t > final[v]]
    return row


def panel(root, live, first=None, locators=None):
    data = []
    stats = Counter()
    delay = int(live)*S
    for tag, a, b, u, starts in streams(root):
        if b and first is not None:
            first.setdefault(EXPECTED[tag], tag)
        onsets = sorted(starts)
        if locators is not None:
            locators[tag] = starts
        row = predictors(a, b, u, live)
        life = [y-x+delay for x, y in zip(b, b[1:])] + [60*S]
        for t in sorted(starts):
            k = left(b, t-delay)-1
            if k < 0:
                stats['no prior'] += 1
                continue
            e = t-b[k]
            if e > 60*S:
                stats['over horizon'] += 1
                continue
            vs = [b[k]] + [v for v, span in zip(b, life) if span >= e and v != b[k]]
            x = np.asarray([row(v, e) + [left(onsets, v+e) > left(onsets, v+e-S)]
                            for v in vs], dtype=float)
            data.append(Set(EXPECTED[tag], tag, starts[t], e, vs, x))
            stats.update({'events': 1, 'entries': len(vs), 'singletons': len(vs) == 1,
                          'past final mark': sum(v+e > u[-1] for v in vs)})
    print('panel', 'late' if live else 'instant', dict(stats))
    return data


def logp(z):
    return z[0]-np.logaddexp.reduce(z, axis=0)


def solve(x, sizes):
    i = np.cumsum(sizes)-sizes
    coef = np.zeros(x.shape[1])
    for _ in range(100):
        y = x @ coef
        p = np.exp(y-np.maximum.reduceat(y, i).repeat(sizes))
        p /= np.add.reduceat(p, i).repeat(sizes)
        weighted = p[:, None]*x
        mu = np.add.reduceat(weighted, i, axis=0)
        grad = (x[i]-mu).sum(0)-coef
        info = x.T @ weighted - mu.T @ mu + np.eye(len(coef))
        delta = np.linalg.solve(info, grad)
        coef += delta
        if max(abs(delta)) < 1e-10:
            return coef
    raise ArithmeticError('did not converge')


def fit(sets, models, replay=False):
    groups = np.array([s.date if replay else s.group for s in sets])
    n = np.array([len(s.x) for s in sets])
    x = np.vstack([s.x for s in sets])
    result = {}
    for name, cols in models.items():
        z = np.empty(len(x))
        beta = {}
        for g in sorted(set(groups)):
            keep = groups != g
            use = keep.repeat(n)
            beta[g] = solve(x[use][:, cols], n[keep])
            z[~use] = x[~use][:, cols] @ beta[g]
        result[name] = beta, np.split(z, np.cumsum(n)[:-1])
    return result


def values(out, name):
    return np.array([logp(z) for z in out[name][1]])


def compare(data, out, base, plus, details=False):
    old = values(out, base)
    new = values(out, plus)
    d = new-old
    beta = np.array([b[-1] for b in out[plus][0].values()])
    gs = np.array([s.group for s in data])
    by = [d[gs == g].mean() for g in sorted(set(gs))]
    omit = [d[gs != g].mean() for g in sorted(set(gs))]
    print(f'{base} -> {plus}: {old.mean():.8f} {new.mean():.8f} gain {d.mean():+.8f}',
          f'last coef {beta.min():+.5f}..{beta.max():+.5f}',
          f'W/T/L {sum(d>0)}/{sum(d==0)}/{sum(d<0)}',
          f'group {np.mean(by):+.7f} omit {min(omit):+.7f}..{max(omit):+.7f}')
    if details:
        for i in (d.argmin(), d.argmax()):
            s = data[i]
            print('example', s.tag, s.line, 'n', len(s.x), 'P,Q,R,expired,uncertain',
                  *s.x[0, [P,Q,R,EXPIRED,UNCERTAIN]].astype(int), f'{d[i]:+.8f}')
    return d


def replay(data):
    out = fit(data, {'H': H, 'HR': H+[R], 'HP': H+[P]}, True)
    r = compare(data, out, 'H', 'HR')
    assert abs(r.mean()-.08126) < .00001
    p = compare(data, out, 'H', 'HP', True)
    print('e bin: events entries R-only event/entry P-only event/entry gain R P')
    for i, label in enumerate(('<=1', '1..2', '>2')):
        use = np.array([int(s.e>S)+int(s.e>2*S)==i for s in data])
        diffs = [s.x[:,R]-s.x[:,P] for s, ok in zip(data, use) if ok]
        print(label, len(diffs), sum(map(len, diffs)),
              *(f'{sum(d[0]==k for d in diffs)}/{sum(sum(d==k) for d in diffs)}'
                for k in (1, -1)), f'{r[use].mean():+.8f} {p[use].mean():+.8f}')


def survivors(data, original):
    saved = []
    keep = {s.line: s for s in original if s.e > S}
    for s in data:
        if s.x[0,EXPIRED]:
            continue
        ok = s.x[:,EXPIRED] == 0
        vs = [v for v, yes in zip(s.anchors, ok) if yes]
        old = keep.pop(s.line)
        assert old.anchors == vs and old.e == s.e
        saved.append(Set(s.date, s.tag, s.line, s.e, vs, s.x[ok]))
    assert not keep
    return saved


def roster(data):
    x = np.vstack([s.x for s in data])
    rows = np.array([s.x[0] for s in data])
    print('expiry, P, entries events uncertain(entries/events) Q!=R(entries/events)')
    for exp in (0,1):
        for p in (0,1):
            def counts(w):
                y = w[(w[:,EXPIRED] == exp) & (w[:,P] == p)]
                return len(y), sum(y[:,UNCERTAIN].astype(int)), sum(y[:,Q] != y[:,R])
            a, b = counts(x), counts(rows)
            print(exp, p, a[0], b[0], f'{a[1]}/{b[1]}', f'{a[2]}/{b[2]}')
    assert np.all(x[:,P] <= x[:,Q])
    print('P vs Q differences', sum(x[:,P] != x[:,Q]), sum(rows[:,P] != rows[:,Q]))


def region(base, plus, optional):
    # Comparing two fixed predictions. The first row must be compulsory.
    assert not optional[0]
    a, b = np.exp(base-base[0]), np.exp(plus-plus[0])
    i = np.flatnonzero(optional)
    order = i[np.argsort(base[i]-plus[i])]
    def path(j):
        sa = np.r_[0., np.cumsum(a[j])]+a[~optional].sum()
        sb = np.r_[0., np.cumsum(b[j])]+b[~optional].sum()
        return np.log(sa/sb)
    lo, hi = path(order), path(order[::-1])
    return lo.min(), lo[0], hi.max()


def censor(data, out):
    limits = [region(a, b, s.x[:,UNCERTAIN] == 1)
              for s, a, b in zip(data, out['K'][1], out['KP'][1])
              if not s.x[0,UNCERTAIN]]
    print('certain events, min/delete/max', len(limits),
          *(f'{v:+.8f}' for v in np.mean(limits, axis=0)))


def restore(live, fits, locators):
    """Post hoc separation of the hidden B marks using survivor fits."""
    scores = defaultdict(list)
    bounds = defaultdict(list)
    examples = []
    for s in live:
        if s.x[0,EXPIRED]:
            continue
        a, b = (s.x[:, cols] @ fits[name][0][s.group]
                for name, cols in [('K', K), ('KP', K+[P])])
        expired = s.x[:,EXPIRED] == 1
        started = s.x[:,START] == 1
        assert not any(started & ~expired)
        for trim in [False, True]:
            good = s.x[:,UNCERTAIN] == 0 if trim else np.ones(len(a), bool)
            if not good[0]:
                continue
            masks = [~expired, ~expired | started, ~started, np.ones(len(a), bool)]
            row = [sum(good & started), sum(good & expired & ~started)]
            row += [logp(b[good & m])-logp(a[good & m]) for m in masks]
            if trim:
                limit = [region(a[m], b[m], ~good[m]) for m in masks]
                # Illustrate a reversal on covered entries with the biggest loss.
                rivals = np.flatnonzero(good & started & (s.x[:,P] == 1))
                if len(rivals) and row[2] > 0 > row[3]:
                    j = rivals[np.argmax(b[rivals])]
                    t = s.anchors[j]+s.e
                    other = min(x for x in locators[s.tag] if t-S <= x < t)
                    examples.append((row[3]-row[2], s.tag, s.line,
                                     locators[s.tag][other], (t-other)/S, *row[2:4]))
            for omit in [False, True]:
                if omit and s.date == MARCH:
                    continue
                for long in [False, True]:
                    if long and s.e <= 2*S:
                        continue
                    scores[omit, long, trim].append(row)
                    if trim:
                        bounds[omit, long].append(limit)
    print('omitMarch e>2 trim n nStart nContinuation gain: none start continuation both')
    for key, matrix in sorted(scores.items()):
        m = np.array(matrix)
        print(*map(int, key), len(m), *m[:,:2].sum(0).astype(int),
              *(f'{g:+.8f}' for g in m[:,2:].mean(0)))

    if examples:
        _, tag, actual, alternative, age, before, after = min(examples)
        print('trimmed example, target, expired B line, seconds before rival comparison, gains',
              tag, actual, alternative, f'{age:.6f} {before:+.8f} {after:+.8f}')
    print('bounds by omitMarch e>2, min/max: none start continuation both')
    for key, vals in sorted(bounds.items()):
        print(*map(int,key), *(f'{g[0]:+.8f}/{g[2]:+.8f}' for g in np.mean(vals,axis=0)))


def main(root):
    first = {}
    original = panel(root, False, first)
    replay(original)
    locators = {}
    live = panel(root, True, locators=locators)
    roster(live)
    subset = survivors(live, original)
    print('survivors', len(subset), sum(len(s.x) for s in subset))
    surv = fit(subset, {'K': K, 'KP': K+[P]})
    compare(subset, surv, 'K', 'KP')
    changes = []
    for s in live:
        if not s.x[0,EXPIRED]:
            a, b = (s.x[:, cols] @ surv[name][0][s.group]
                    for name, cols in [('K', K), ('KP', K+[P])])
            changes.append(logp(b)-logp(a))
    print(f'restore competitors frozen {np.mean(changes):+.8f}')
    print('First B tags', first)
    print('No scores on first B tag', sorted(set(first.values())-{s.tag for s in live}))
    restore(live, surv, locators)
    tests = []
    for title, data in [('all', live), ('without March 2', [s for s in live if s.date != MARCH]),
                        ('first B tag', [s for s in live if first[s.date] == s.tag])]:
        print('live', title, len(data))
        models = PRIMARY.copy()
        if title == 'all':
            models.update({'H': H, 'HP': H+[P], 'KQ': K+[Q],
                           'KI': K+[EXPIRED], 'KIP': K+[EXPIRED,P]})
        out = fit(data, models)
        gain = compare(data, out, 'K', 'KP', True)
        shift = compare(data, out, 'K', 'KD')
        contrasts = {s.group for s in data if np.ptp(s.x[:,P]) > 0}
        variation = all(np.ptp(np.concatenate([s.x[:,P] for s in data if s.group != g])) > 0
                        for g in set(s.group for s in data))
        print('contrast groups', len(contrasts), 'training variation', variation)
        tests.append((min(gain.mean(), (gain-shift).mean(),
                          min(b[-1] for b in out['KP'][0].values())),
                      len(contrasts) >= 2 and variation))
        censor(data, out)
        if title == 'all':
            weak = compare(data, out, 'H', 'HP')
            guess = compare(data, out, 'K', 'KQ')
            compare(data, out, 'KI', 'KIP')
            expired = np.array([s.x[0,EXPIRED] == 1 for s in data])
            print('common events refit / expired only',
                  *(f'{gain[m].mean():+.8f}' if any(m) else 'none' for m in [~expired, expired]))
            print('day n expired P gainH gainK shift guess coefP')
            days = np.array([s.date for s in data])
            for day in sorted(set(days)):
                m = days == day
                coeff = out['KP'][0][PAIRED.get(day, day)][-1]
                print(day, sum(m), sum(expired[m]), int(sum(s.x[0,P] for s in data if s.date == day)),
                      *(f'{x[m].mean():+.7f}' for x in [weak, gain, shift, guess]), f'{coeff:+.6f}')
            if '--cases' in sys.argv:
                for s, g in zip(data, gain):
                    print('case', s.tag, s.line, len(s.x), *s.x[0, [P,Q,R,EXPIRED,UNCERTAIN]].astype(int),
                          f'{g:+.9f}')
    worst = min(t[0] for t in tests)
    print('decision', 'fail' if worst < -1e-8 else
          'pass' if worst > 1e-8 and all(t[1] for t in tests) else 'inconclusive')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
