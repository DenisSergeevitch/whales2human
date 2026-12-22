"""Forecast a two-sided miss at half the returning role's period."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from math import fsum, log
from pathlib import Path
from statistics import mean, median

DEV = ['sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a']
LATER = ['sw091a', 'sw097a', 'sw100b', 'sw103a', 'sw115b', 'sw133a', 'sw134a']
END = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw106a': 30655,
       'sw114b': 23390, 'sw119a': 33470}  # dive.py
S = 20_000  # table onsets are multiples of 0.0001 s, reserve half ticks


@dataclass
class Mark:
    row: int
    tag: str
    rec: str
    role: str
    focal: str
    t: int
    gaps: tuple
    ipi: D | None
    count: int
    first_ipi: D


def read(path):
    if sha256(path.read_bytes()).hexdigest() != (
            '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        raise ValueError('Check S19A version')
    with path.open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t, k = S*D(r['TsTo']), int(r['nClicks'])
            assert t % 2 == 0
            gaps = tuple(D(r.get(f'ICI{j}') or 0) for j in range(1, k))
            pulse = [D(r.get(f'IPI{j}') or 0) for j in range(1, k+1)]
            first_ipi = pulse[0] if pulse else D(0)
            pulse = [v for v in pulse if v > 0]
            yield Mark(i, r['Tag'], r['REC'], r['Whale'], r['Focal'], int(t),
                       gaps if gaps and min(gaps) > 0 else (), median(pulse) if pulse else None,
                       k, first_ipi)


def disputes(marks):
    groups = defaultdict(list)
    for m in marks:
        if m.gaps:
            groups[m.tag[2:5], len(m.gaps)].append(m)
    for g in groups.values():
        for m in g:
            if any(n.tag != m.tag and all(abs(a-b) <= D('.002')
                   for a, b in zip(m.gaps, n.gaps)) for n in g):
                yield m.row


def miss(now, before):
    return -1 if 4*now < 3*before else int(4*now > 5*before)


@dataclass
class Case:
    a: Mark
    b: Mark
    r: Mark
    rows: set
    x: tuple
    alert: int
    result: int
    audits: tuple
    prior: bool
    intervening: int
    prior_split: bool
    sep: bool
    a_before: bool
    prior_sign: int
    p: float = 0
    richer: float = 0
    shift: float = 0
    random: float = 0

    @property
    def y(self):
        return int(self.result != 0)

    def error(self, multiplier):
        pred = multiplier*self.p/(1-self.p+multiplier*self.p)
        return (self.y-pred)**2

    def losses(self):
        base = self.error(1)
        always = self.error(2)

        def expected(chance):
            return base+(always-base)*chance

        return (base, always if self.alert else base, expected(self.shift),
                expected(self.random), always, (self.richer-self.y)**2)


def select(seq, disputed, dropped):
    used = set()
    counts = Counter(m.t for m in seq)
    stop = S*(END.get(seq[0].tag, 10**9)-30)
    for i, b in enumerate(seq):
        own = [u for u in seq[:i] if u.role == b.role]
        if len(own) < 2:
            dropped['B history'] += 1
            continue
        old, prev = own[-2:]
        p, q = b.t-prev.t, prev.t-old.t
        cut = b.t+p//2
        if min(p, q) < S//2 or max(p, q) > 8*S or cut >= stop:
            dropped['B intervals/release'] += 1
            continue
        window = [u for u in seq if b.t-16*S <= u.t <= cut]
        if any(counts[u.t] > 1 for u in window):
            dropped['ties'] += 1
            continue
        starts = [u for u in window if u.t > b.t]
        if any(u.role == b.role for u in starts):
            dropped['B already back'] += 1
            continue
        if len(starts) != 1:
            dropped['zero A' if not starts else 'multiple A'] += 1
            continue
        a = starts[0]
        hist = [u for u in window if u.role == a.role]
        if len(hist) < 3:
            dropped['A history'] += 1
            continue
        first, second = hist[-3:-1]
        u, v = a.t-second.t, second.t-first.t
        if min(u, v) < S//2 or max(u, v) > 8*S:
            dropped['A intervals'] += 1
            continue
        count = sum(b.t-8*S <= z.t < b.t and z.role != b.role for z in window)
        x = (log(p/S), log(p/q), abs(log(p/q)), log(u/S), (a.t-b.t)/p,
             log(1+count), abs(log(u/v)))
        r = next((z for z in seq[i+1:] if z.role == b.role), None)
        if not r or r.t > b.t+12*S or r.t >= stop:
            dropped['no return in time'] += 1
            continue
        if counts[r.t] != 1 or r.t < cut+S//10:
            dropped['early or tied return'] += 1
            continue
        aa, bb = [first, second, a], [old, prev, b, r]
        rows = {z.row for z in aa+bb}
        assert len(rows) == 7
        binary = (all(z.focal and z.focal == a.focal for z in aa) and
                  all(z.focal and z.focal == b.focal for z in bb) and a.focal != b.focal)
        pulse = bool(a.ipi and b.ipi and r.ipi and abs(a.ipi-b.ipi) > D('.10')
                     and abs(r.ipi-b.ipi) < abs(r.ipi-a.ipi))
        fresh = used.isdisjoint(rows)
        if fresh:
            used.update(rows)
        audits = (fresh, binary, pulse, disputed.isdisjoint(rows),
                  len({z.role for z in window}) == 2, seq[i+2].t == r.t)
        prior_split = (prev.first_ipi > 0 and second.first_ipi > 0
                       and abs(prev.first_ipi-second.first_ipi) > D('.10'))
        sep = bool(a.ipi and b.ipi and abs(a.ipi-b.ipi) > D('.10'))
        yield Case(a, b, r, rows, x, miss(u, v), miss(r.t-b.t, p), audits,
                   bool(miss(p, q)), sum(cut < z.t < r.t for z in seq), prior_split, sep,
                   second.t < prev.t, miss(p, q))


def fit(rows, train):
    by_pair, by_day = defaultdict(list), defaultdict(list)
    for c in rows:
        pool = train if train else [m for m in rows if m.b.tag != c.b.tag]
        assert len(pool) >= 25

        def nearest(k, c=c, pool=pool):
            def key(m):
                diff = fsum(abs(a-b) for a, b in zip(c.x[:k], m.x[:k]))
                return diff, m.b.row
            return (1+sum(m.y for m in sorted(pool, key=key)[:25]))/27

        c.p, c.richer = nearest(6), nearest(7)
        by_pair[c.b.rec, c.a.role, c.b.role].append(c)
        by_day[c.b.tag].append(c)
    # Over all cyclic offsets each position receives every alert once.
    for g in by_pair.values():
        for c in g:
            c.shift = mean(int(m.alert != 0) for m in g)
    for g in by_day.values():
        for c in g:
            c.random = mean(int(m.alert != 0) for m in g)


def fmt(values):
    return ' '.join(f'{v:.8f}' for v in values)


def score(label, rows, pooled=False):
    if not rows:
        print(label, 'empty')
        return
    days = Counter(c.b.tag for c in rows)
    weights = [(c, 1/len(rows) if pooled else 1/(len(days)*days[c.b.tag])) for c in rows]
    losses = [fsum(w*c.losses()[j] for c, w in weights) for j in range(6)]
    print(label, 'N', len(rows), 'dates', len(days), 'misses (early, late) by A sign',
          [(sum(c.alert == k for c in rows), sum(c.alert == k and c.result < 0 for c in rows),
            sum(c.alert == k and c.result > 0 for c in rows)) for k in [-1, 0, 1]],
          'loss', fmt(losses), 'saved', fmt([losses[0]-losses[1]]))
    if label == 'all':
        best, m = min((fsum(w*c.error(i/20 if c.alert else 1) for c, w in weights), i/20)
                      for i in range(20, 61))
        print('hindsight multiplier and saving', fmt([m, losses[0]-best]))


def checks(rows, train):
    if not rows:
        return
    print('correct, before and after',
          sum((c.p >= .5) == c.y for c in rows),
          sum((c.p >= (1/3 if c.alert else .5)) == c.y for c in rows),
          'intervening', dict(Counter(c.intervening for c in rows)))
    contrasts = []
    for tag in sorted({c.b.tag for c in rows}):
        alerts, quiet = [[c for c in rows if c.b.tag == tag and bool(c.alert) == flag]
                         for flag in (True, False)]
        counts = [(len(g), sum(c.prior for c in g), sum(c.y for c in g)) for g in (alerts, quiet)]
        print('before vs after', tag, counts)
        if alerts and quiet:
            contrasts.append([mean(fn(c) for c in alerts)-mean(fn(c) for c in quiet)
                              for fn in (lambda c: c.prior, lambda c: c.y)])
    if contrasts:
        pre, post = map(mean, zip(*contrasts))
        print('contrasts, before, after, difference', len(contrasts), fmt([pre, post, post-pre]))
    score('joint', [c for c in rows if all(c.audits[1:5])])
    clean = [replace(c) for c in rows if c.audits[3]]
    fit(clean, [c for c in train if c.audits[3]] if train else None)
    score('refit clean', clean)
    if train is None:
        for tag in sorted({c.b.tag for c in rows}):
            left = [replace(c) for c in rows if c.b.tag != tag]
            fit(left, None)
            score('refit omit '+tag, left)


def panel(data, tags, details, train=None):
    recs = defaultdict(list)
    for m in data:
        if m.tag in tags:
            recs[m.tag, m.rec].append(m)
    disputed = set(disputes([m for m in data if m.tag[2:5] in {t[2:5] for t in tags}]))
    dropped = Counter()
    rows = [c for _, seq in sorted(recs.items())
            for c in select(sorted(seq, key=lambda z: (z.t, z.row)), disputed, dropped)]
    used = {i for c in rows for i in c.rows}
    print('screen', sum(dropped.values())+len(rows), dict(dropped))
    print('excerpts, marks, clicks', len({c.b.rec for c in rows}), len(used),
          sum(z.count for z in data if z.row in used))
    print('incomplete gap rows', [z.row for z in data if z.row in used and not z.gaps])
    fit(rows, train)
    for tag in tags:
        score(tag, [c for c in rows if c.b.tag == tag])
    score('all', rows)
    score('pooled', rows, True)
    for tag in sorted({c.b.tag for c in rows}):
        score('omit '+tag, [c for c in rows if c.b.tag != tag])
    for j, name in enumerate(['disjoint', 'binary', 'pulse', 'undisputed', 'two', 'next']):
        score(name, [c for c in rows if c.audits[j]])
    checks(rows, train)
    # Post hoc diagnostics after both panels. Neither uses the pulse of the return.
    score('prior pulse', [c for c in rows if c.prior_split])
    score('separated', [c for c in rows if c.sep])
    if details:
        for c in rows:
            print('case', c.b.tag, c.b.rec, c.b.row, c.a.row, c.r.row, c.alert, c.result,
                  ''.join(str(int(x)) for x in c.audits), fmt([c.p, c.richer, c.shift, c.random]),
                  fmt(c.losses()))
    return rows


def odds(rows, strata):
    """Mantel-Haenszel common odds ratio. One stratum gives the crude ratio."""
    groups = defaultdict(Counter)
    for c in rows:
        groups[strata(c)][bool(c.alert), c.y] += 1
    top = bottom = 0
    for g in groups.values():
        top += Fraction(g[True, 1]*g[False, 0], g.total())
        bottom += Fraction(g[True, 0]*g[False, 1], g.total())
    return fmt([float(top/bottom)]) if bottom else 'undefined'


def review(data, dev, later):
    """Retrospective checks in missed-beat-review.md. No new fit."""
    if (len(dev), len(later)) != (281, 61):
        raise ValueError('Original case counts changed')
    times = [m.t for m in data if m.rec == 'sw061b00']
    print('review sw061b00 marks, onset span seconds', len(times), (max(times)-min(times))/S)
    for label, rows in [('development', dev), ('later', later)]:
        print('review panel', label)
        for prior in (False, True):
            for alert in (True, False):
                group = [c for c in rows if c.prior == prior and bool(c.alert) == alert]
                print('prior miss', prior, 'alert', alert, 'B misses', sum(c.y for c in group),
                      'of', len(group))
        for sign in (1, 0):
            group = [c for c in rows if c.alert == sign]
            subset = [c for c in group if c.a_before]
            print('A', 'late' if sign else 'quiet', 'previous A before previous B',
                  len(subset), 'of', len(group), 'B late among these',
                  sum(c.result == 1 for c in subset))
        for sign in (-1, 1):
            group = [c for c in rows if c.alert == sign]
            print('A', 'early' if sign < 0 else 'late', 'N', len(group),
                  'matching B', sum(c.result == sign for c in group),
                  'opposite B', sum(c.result == -sign for c in group))
        hits = [c for c in rows if c.alert and c.y]
        print('B reversed prior miss', sum(c.result == -c.prior_sign for c in hits),
              'of', len(hits), 'alert hits')
        # p = k/27. Doubling odds gives 2k/(27+k), exactly half for k = 9.
        print('alert half ties (positive), B rows',
              sorted(c.b.row for c in rows if c.alert and c.p == 9/27))
        days = Counter(c.b.tag for c in rows)
        losses = [fsum(c.losses()[i]/days[c.b.tag] for c in rows)/len(days) for i in (0, 1, 4, 5)]
        extra = fsum(replace(c, p=c.richer).error(2 if c.alert else 1)/days[c.b.tag]
                     for c in rows)/len(days)
        print('equal-date history, alert, always double', fmt(losses[:3]))
        print('seventh feature history, alert, saved', fmt([losses[3], extra, losses[3]-extra]))
    for name, rows in [('development', dev), ('without sw061b', [c for c in dev if c.b.tag != 'sw061b'])]:
        print('odds ratios', name, 'crude, prior, prior and date',
              odds(rows, lambda c: None), odds(rows, lambda c: c.prior),
              odds(rows, lambda c: (c.prior, c.b.tag)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--later', action='store_true')
    parser.add_argument('--review', action='store_true', help='append retrospective checks, implies --later')
    args = parser.parse_args()
    data = list(read(args.table))
    dev = panel(data, DEV, args.details)
    if args.later or args.review:
        later = panel(data, LATER, args.details, dev)
    if args.review:
        review(data, dev, later)
