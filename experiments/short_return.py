"""Forecast both marked return times. See short-return-plan.md for the design."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from itertools import combinations, pairwise
from math import log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from continuation import DEV, LATER, check

MARK = D('1.25')
LEAD = D('0.1')
MAY = {'140a': [2, 3, 15, 16], '140b': [11, 12, 13, 14, 25],
       '143a': [1, 2, 3, 4, 5, 6, 7, 9]}


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    who: str
    t: D
    dur: D
    n: int
    gaps: tuple

    @property
    def end(self):
        return self.t + self.dur

    def shape(self, index):
        gap = self.gaps[index]
        return log(gap*(self.n-2)/(self.dur-gap))


def tables(root, alt=False):
    if alt:
        path = root / 'S19A/roles.csv'
        if sha256(path.read_bytes()).hexdigest() != (
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
            raise ValueError('S19A checksum')
    else:
        path = check(root, 'S01/sperm-whale-dialogues.csv')
    with path.open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r['nClicks'])
            try:
                g = tuple(D(r[f'ICI{k}']) for k in range(1, n))
                if not all(x.is_finite() and x > 0 for x in g):
                    g = ()
            except (KeyError, TypeError, InvalidOperation):
                g = ()
            yield Call(r['REC'], i, r['Whale'], D(r['TsTo']),
                       sum(g) if g else D(r['Duration']), n, g)


def may(root):
    import xlrd
    for tag, ids in MAY.items():
        for number in ids:
            name = f'sw{tag}_Coda_{number}'
            path = check(root, f'S04/{name}.xls')
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                assert row[1] in (0, 1)
                t = [D(str(v)) for v in row[4:] if v != '']
                g = tuple(b-a for a, b in pairwise(t))
                yield Call(name, i+1, str(int(row[1])), t[0], t[-1]-t[0],
                           len(t), g if all(x > 0 for x in g) else ())


@dataclass(frozen=True)
class Trial:
    date: str
    b: Call
    a: Call
    rb: Call
    ra: Call
    h: tuple
    q: float

    def calls(self):
        return self.b, self.a, self.rb, self.ra

    def targets(self):
        b, a = log(self.rb.t-self.a.t), log(self.ra.t-self.a.t)
        return b, a, a-b

    def features(self, cue):
        return self.h if cue is None else self.h+(cue(self),)


def history(prior, b, a):
    counts = Counter(r.who for r in prior if a.t-30 <= r.t < a.t)
    h = [log(a.t-b.t), log(a.dur), log(b.dur), log(a.n), log(b.n),
         float(b.end > a.t), log(1+counts[a.who]), log(1+counts[b.who])]
    for c in (a, b):
        prev = next((r for r in reversed(prior)
                     if r.who == c.who and c.t-30 <= r.t < c.t), None)
        h.extend((log(c.t-prev.t), 0.) if prev else (0., 1.))
    return tuple(h)


def select(calls, dates):
    recs = defaultdict(list)
    for c in calls:
        if c.rec[2:6] in dates:
            recs[c.rec].append(c)
    loss, early = Counter(), Counter()
    cells = {s: Counter() for s in (4, 8)}
    out = []
    for rec, seq in sorted(recs.items()):
        seq.sort(key=lambda c: (c.t, c.row))
        count = Counter(c.t for c in seq)
        date = dates[rec[2:6]]
        occupied = None
        for i, (b, a) in enumerate(pairwise(seq), 1):
            occupied = max(occupied, b.end) if occupied is not None else b.end
            if b.who == a.who:
                continue
            if count[b.t] > 1 or count[a.t] > 1 or a.t-b.t > 8:
                loss['tie or lag'] += 1
                continue
            if not b.gaps or len(a.gaps) < 3:
                loss['clicks'] += 1
                continue
            if max(occupied, a.end) > a.t + MARK - LEAD:
                loss['active'] += 1
                continue
            future = seq[i+1:]
            if future and future[0].t <= a.t+MARK:
                loss['early'] += 1
                r = future[0]
                early['tie' if count[r.t] > 1 else
                      'B' if r.who == b.who else 'A' if r.who == a.who else 'other'] += 1
                continue
            found = {}
            for r in future:
                if r.t > a.t+8 or count[r.t] > 1 or r.who not in (b.who, a.who):
                    break
                found.setdefault(r.who, r)
                if len(found) == 2:
                    break
            for sec in cells:
                cell = ''.join(s for s, c in [('A', a), ('B', b)]
                               if c.who in found and found[c.who].t <= a.t+sec)
                cells[sec][cell or '-'] += 1
            if len(found) < 2:
                loss['incomplete'] += 1
                continue
            out.append(Trial(date, b, a, found[b.who], found[a.who],
                             history(seq[:i], b, a), a.shape(-1)))
    print('switches', sum(loss.values())+len(out), 'excluded', dict(loss), 'early', dict(early))
    for sec, counts in cells.items():
        print('cells', sec, 'AB A B neither', *(counts[k] for k in ('AB', 'A', 'B', '-')))
    unique = {c for x in out for c in x.calls()}
    print('trials', len(out), 'B first', sum(x.rb.t < x.ra.t for x in out),
          'excerpts', len({c.rec for c in unique}), 'distinct calls', len(unique),
          'clicks', sum(c.n for c in unique))
    return out


def disjoint(rows):
    used = set()
    for r in rows:
        if used.isdisjoint(r.calls()):
            used.update(r.calls())
            yield r


def rotate(rows):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r.date, r.a.rec, r.a.who, r.b.who].append(r)
    print('shifted values', sum(g[i-1].q != r.q for g in blocks.values() for i, r in enumerate(g)))
    return [replace(r, q=g[i-1].q) for g in blocks.values() for i, r in enumerate(g)]


def fit(train, test, cue=None):
    x = np.array([s.features(cue) for s in train])
    y = np.array([s.targets() for s in train])
    avg, sd = x.mean(0), x.std(0)

    def scale(v):
        return np.divide(v-avg, sd, out=np.zeros_like(v), where=np.ptp(x, axis=0) > 0)

    z = scale(x)
    w = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (y-y.mean(0)))
    query = np.asarray([s.features(cue) for s in test], float).reshape(-1, x.shape[1])
    pred = y.mean(0) + scale(query) @ w
    for arr in (w, pred):
        assert np.allclose(arr[:, 2], arr[:, 1]-arr[:, 0], atol=1e-10, rtol=0)
    return pred, w[-1]


def fmt(values):
    return ' '.join(f'{v:.8f}' for v in values)


def last(r):
    return r.q


def first(r):
    return r.a.shape(0)


def scores(rows, fixed=None, cue=last, details=False, quiet=False):
    stats = []
    for day in sorted({s.date for s in rows}):
        train = [s for s in rows if s.date != day] if fixed is None else fixed
        test = [s for s in rows if s.date == day]
        if not train:
            continue
        y = np.array([s.targets() for s in test])
        base = fit(train, test)[0]
        full, w = fit(train, test, cue)
        errors = np.array([((p-y)**2).mean(0) for p in (base, full)])
        stats.append(errors)
        if details:
            hits = [int(np.sum((p[:, 2]>0) == (y[:, 2]>0))) for p in (base, full)]
            print('day', day, len(test), 'B first', int(sum(y[:, 2]>0)), 'order hits', *hits,
                  'slopes', fmt(w), 'gain', fmt(errors[0]-errors[1]))
            for r, label, h, p in zip(test, y, base, full):
                print('case', day, r.a.rec, *(c.row for c in r.calls()),
                      fmt([r.q, *label, *h, *p]))
    if not stats:
        if not quiet:
            print('no scorable dates')
        return None
    base, full = np.mean(stats, axis=0)
    if not quiet:
        wins = (np.array(stats)[:, 0] > np.array(stats)[:, 1]).sum(0)
        print('n', len(rows), 'days', len(stats), 'history', fmt(base),
              'augmented', fmt(full), 'gain', fmt(base-full), 'wins', *wins)
    return base-full


def panel(rows, fitsets=None, details=False):
    sets = dict(primary=rows, first=rows, shift=rotate(rows),
                no_overlap=[r for r in rows if r.b.end <= r.a.t],
                disjoint=list(disjoint(rows)))
    for name, group in sets.items():
        print(name)
        train = None if fitsets is None else fitsets[name]
        scores(group, train, first if name == 'first' else last, details and name == 'primary')
    if fitsets is None:
        print('training slopes', fmt(fit(rows, [], last)[1]))
        for day in sorted({r.date for r in rows}):
            g = scores([r for r in rows if r.date != day], quiet=True)
            if g is not None:
                print('omit', day, fmt(g))
    return sets


def orders(rows, fixed=None, details=False):
    # Partition original losses, without conditioning the forecasts on return order.
    by_date, moves, counts = [], Counter(), Counter()
    targets = defaultdict(set)
    for day in sorted({r.date for r in rows}):
        train = [r for r in rows if r.date != day] if fixed is None else fixed
        test = [r for r in rows if r.date == day]
        base, full = fit(train, test)[0], fit(train, test, last)[0]
        savings = np.zeros(3)
        for r, h, p in zip(test, base, full):
            b = r.targets()[0]
            gap = r.ra.t-r.rb.t
            i = 0 if gap >= LEAD else 1 if gap <= -LEAD else 2
            counts[i] += 1
            targets[i].add(r.rb)
            savings[i] += (b-h[0])**2 - (b-p[0])**2
            moves[(h[2]>0)==(gap>0), (p[2]>0)==(gap>0)] += 1
            if details and (h[2] > 0) != (p[2] > 0):
                print('flip', r.a.rec, *(c.row for c in r.calls()), 'actual B first', gap>0,
                      'predicted margins', fmt((h[2], p[2])))
        by_date.append(savings/len(test))
    totals = np.array(by_date)
    gains = totals.mean(axis=0)
    assert abs(gains.sum()-scores(rows, fixed, quiet=True)[0]) < 1e-10
    print('order hits history, plus, always B, fixes, spoiled',
          moves[True, True]+moves[True, False], moves[True, True]+moves[False, True],
          sum(r.rb.t < r.ra.t for r in rows), moves[False, True], moves[True, False])
    for i, label in enumerate(('B first', 'A first', 'near')):
        left = (totals[:, i].sum()-totals[:, i])/(len(totals)-1)
        print(label, counts[i], 'unique B', len(targets[i]), 'gain, omit min/max',
              fmt((gains[i], left.min(), left.max())))


def audit(one, two):
    def index(rows):
        groups = defaultdict(list)
        for r in rows:
            groups[r.a.rec[:6], *(c.t for c in r.calls())].append(r)
        return {k: v[0] for k, v in groups.items() if len(v) == 1}

    data, alt = index(one), index(two)
    keys = sorted(data.keys() & alt.keys())
    x, y = [data[k] for k in keys], [alt[k] for k in keys]
    print('shared', len(keys), 'changed history, q, outcomes',
          sum(a.h != b.h for a, b in zip(x, y)), sum(a.q != b.q for a, b in zip(x, y)),
          sum(a.targets() != b.targets() for a, b in zip(x, y)))
    for label, rows in (('S01', one), ('S19A', two)):
        r = max(rows, key=lambda r: abs(r.q))
        kept = [r for r in rows if min(r.a.gaps) >= D('.001')]
        print('extreme', label, r.a.row, fmt([r.q]), 'at least 1ms', len(kept),
              fmt(scores(kept, quiet=True)))
    reference = scores(y, quiet=True)
    print('shared S01', fmt(scores(x, quiet=True)), 'S19A', fmt(reference),
          'S19A with S01 q', fmt(scores([replace(b, q=a.q) for a, b in zip(x, y)], quiet=True)))
    for j, (a, b) in enumerate(zip(x, y)):
        if a.q == b.q:
            continue
        vect = [a.a.gaps, b.a.gaps]
        u, v = sorted(vect, key=len)
        remove = [k+1 for k in range(len(v)) if v[:k]+v[k+1:] == u]
        changed = y[:]
        changed[j] = replace(b, q=a.q)
        gain = scores(changed, quiet=True)
        print('change A rows', a.a.row, b.a.row, 'n', a.a.n, b.a.n,
              'min then last us', *(float(gap*1000000) for g in vect for gap in (min(g), g[-1])),
              'delete position', remove, 'q logs', fmt([a.q, b.q]),
              'B gain and delta', fmt([gain[0], gain[0]-reference[0]]))


def two_intervals(root, data, alt, workbook):
    def unique(calls):
        blocks = defaultdict(list)
        for c in calls:
            if c.rec[2:6] in DEV:
                blocks[c.rec[:6], c.t].append(c)
        return {k: v[0] for k, v in blocks.items() if len(v)==1 and len(v[0].gaps)>=3}

    a, b = unique(data), unique(alt)
    shared = a.keys() & b.keys()
    tolerance = D('0.0000001')
    hits = {}
    with (root/'S01/sperm-whale-dialogues.csv').open(newline='') as f:
        duration = {n: D(r['Duration']) for n, r in enumerate(csv.DictReader(f), 2)}
    for k in sorted(shared):
        x, y = a[k], b[k]
        if y.n != x.n+2:
            continue
        matches = [(i, j) for i, j in combinations(range(y.n-1), 2)
                   if y.gaps[:i]+y.gaps[i+1:j]+y.gaps[j+1:] == x.gaps]
        if len(matches) == 1:
            i, j = matches[0]
            hits[y.row] = (y, i+1, j+1)
            extra = y.gaps[i]+y.gaps[j]
            residual = duration[x.row]-x.dur
            print('two extra', x.row, y.row, 'positions', i+1, j+1,
                  'us', y.gaps[i]*1000000, y.gaps[j]*1000000,
                  'residual agrees', abs(residual-extra)<=tolerance,
                  'log q', fmt([x.shape(-1), y.shape(-1)]))
    print('development unique pairs', len(shared), 'two extra', len(hits),
          'terminal', sum(j == y.n-1 for y, i, j in hits.values()))
    if not workbook:
        return
    import openpyxl
    path = root/'S81A/Shane_Annotations.xlsx'
    if sha256(path.read_bytes()).hexdigest() != (
            '88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d'):
        raise ValueError('S81A checksum')
    with (root/'S19A/roles.csv').open(newline='') as f:
        ids = {int(r['codaNUM2018']): hits[n] for n, r in enumerate(csv.DictReader(f), 2)
               if n in hits}
    assert len(ids) == len(hits)
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = iter(book['AllCodas'].values)
    header = next(sheet)
    matched = Counter()
    for line, vals in enumerate(sheet, 2):
        if vals[0] not in ids:
            continue
        r = dict(zip(header, vals))
        y, i, j = ids[vals[0]]
        if str(r['REC'])[:6] != y.rec[:6] or abs(D(str(r['TsTo']))-y.t)>tolerance:
            continue
        ok = r['nClicks']==y.n and all(abs(D(str(r[f'ICI{k}']))-g)<=tolerance
                                       for k, g in enumerate(y.gaps, 1))
        same = [bool(r[f'IPI{k}'] and r[f'IPI{k}']>0 and r[f'IPI{k}']==r[f'IPI{k+1}'])
                for k in (i, j)]
        matched[y.row] += 1
        print('AllCodas', line, 'id', vals[0], 'S19A', y.row, 'count and gaps', ok,
              'equal positive IPI', *same)
    book.close()
    assert matched == Counter(hits.keys())


def may_duplicates(calls):
    # A screen only. The two views of May 20 are never counted as separate days.
    comparisons = matches = 0
    for x in calls:
        if not x.rec.startswith('sw140a') or x.n < 4:
            continue
        for y in calls:
            if y.rec.startswith('sw140b') and y.n == x.n:
                comparisons += 1
                matches += int(max(abs(a-b) for a, b in zip(x.gaps, y.gaps)) <= D('.002'))
    print('May cross-tag gap matches, pairs', matches, comparisons)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--details', action='store_true')
    p.add_argument('--transfer', action='store_true')
    p.add_argument('--workbook', action='store_true')
    args = p.parse_args()
    data = list(tables(args.root))
    alt = list(tables(args.root, True))
    print('S01 development')
    base = panel(select(data, DEV), details=args.details)
    print('S19A development')
    other = panel(select(alt, DEV), details=args.details)
    print('Development order')
    orders(base['primary'], details=args.details)
    print('Disjoint order')
    orders(base['disjoint'])
    audit(base['primary'], other['primary'])
    two_intervals(args.root, data, alt, args.workbook)
    if args.transfer:
        for label, raw, dates, fitted in (
                ('S01 later', data, LATER, base), ('S19A later', alt, LATER, other),
                ('S19A extra', alt, {'103a': '20160412'}, base)):
            print(label)
            group = panel(select(raw, dates), fitted, args.details)
            if label == 'S01 later':
                orders(group['primary'], fitted['primary'], args.details)
                orders(group['disjoint'], fitted['disjoint'])
        sheets = list(may(args.root))
        print('May')
        may_duplicates(sheets)
        panel(select(sheets, {'140a': '20180520', '140b': '20180520', '143a': '20180523'}),
              base, args.details)
        print('May one tag')
        panel(select(sheets, {'140b': '20180520', '143a': '20180523'}), base, args.details)


if __name__ == '__main__':
    main()
