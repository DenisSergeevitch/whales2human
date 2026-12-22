"""At B3, does A's deviation predict B's next two intervals?"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import csv
import sys

import numpy as np
import xlrd

MS = 10**6
DEV = {k[:3]: k for k in '106a 114b 119b 061b 078a 085a 090a'.split()}


def checked(root, code):
    for manifest in ('inputs.sha256', 'paired-opening.sha256'):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            h, f = line.split()
            if code == f:
                p = root/f
                assert sha256(p.read_bytes()).hexdigest() == h
                return p
    raise KeyError(code)


def ns(x):
    return round(float(x)*10**9)


def training(root):
    tags = defaultdict(list)
    with checked(root, 'S01/sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            k = r['REC'][2:6]
            if k[:3] in DEV:
                tags[k].append((i, r))
    rows = []
    for day in DEV:
        tag = min((k for k in tags if k[:3] == day), key=lambda k: (-len(tags[k]), k))
        for i, r in tags[tag]:
            g = [ns(r[f'ICI{j}']) for j in range(1, 5)]
            if float(r['nClicks']) >= 5 and min(g) > 0:
                rows.append([int(day), i, *g[:2], g[2]+g[3]])
    assert len(rows) == 2199
    return np.array(rows, dtype=np.int64)


def fit(train, day):
    d, lines, x, y, twice = train[train[:, 0] != int(day)].T
    sizes = Counter(d)
    scale = 0
    for i in np.argsort(twice):
        scale += Fraction(1, sizes[d[i]])
        if 2*scale >= len(sizes):
            cap = twice[i]/(2*MS)
            break

    def predict(c):
        dist = abs(x-c.first)+abs(y-c.second)
        return float(np.median(twice[np.lexsort((lines, dist))[:25]])/(2*MS))
    return cap, predict


@dataclass
class Call:
    line: int
    rec: str
    b: bool
    t: list
    ipi: float

    @property
    def first(self):
        return self.t[1]-self.t[0]

    @property
    def second(self):
        return self.t[2]-self.t[1]

    @property
    def outcome(self):
        return (self.t[4]-self.t[2])/(2*MS)


def load(root, later):
    records = defaultdict(list)
    with checked(root, 'dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r['Tag'][2:5]
            if not r['Focal'] or (day not in DEV and not later):
                continue
            assert (r['Focal'] == '1.0') == (r['Whale'] == '1')
            t = [ns(r['TsTo'])]
            for j in range(1, min(41, int(r['nClicks']))):
                gap = ns(r['ICI'+str(j)])
                if gap <= 0:
                    break
                t.append(t[-1]+gap)
            pulse = [float(r['IPI'+str(k)]) for k in (1, 2, 3)] if len(t) >= 3 else []
            ipi = median(pulse) if pulse and min(pulse)>0 and 65535 not in pulse else 0
            records[day].append(Call(i, r['REC'], r['Whale'] == '1', t, ipi))
    if later:
        for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
            path = line.split()[1]
            if not (path.startswith('S04/') and path.endswith('.xls')):
                continue
            file = checked(root, path)
            ws = xlrd.open_workbook(str(file)).sheet_by_index(0)
            if set(ws.col_values(1)[1:])-{0, 1} or file.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
                print('skip', file.stem, ws.nrows-1)
                continue
            for i in range(1, ws.nrows):
                r = ws.row_values(i)
                t = [ns(v) for v in r[4:] if v != '']
                assert t == sorted(set(t))
                records[file.stem[2:5]].append(Call(i+1, file.stem, r[1] == 1, t, float(r[3] or 0)))
    return records


def choose(b, calls, rivals, predict, cap):
    if len(b.t) < 3:
        return 'short'
    start, issue = b.t[0], b.t[2]

    def clash(c, n, cutoff):
        return any(abs(x-y) <= 2*MS for d in calls if d is not c
                   for y in d.t if y <= cutoff for x in c.t[:n])

    def dispute(c):
        return any(abs(c.first-r.first) <= 2*MS and abs(c.second-r.second) <= 2*MS
                   for r in rivals if len(r.t) >= 3)

    def tied(c):
        return any(d is not c and d.t[0] == c.t[0] for d in calls)

    if dispute(b):
        return 'credit'
    if tied(b) or clash(b, 3, issue):
        return 'B_clash'
    if any(d.b and d is not b and any(start <= t <= issue for t in d.t) for d in calls):
        return 'B_overlap'
    earlier = [d for d in calls if d.t[0] < start]
    a = max((d for d in earlier if not d.b), key=lambda d: d.t[0], default=None)
    if a is None or start-a.t[0] > 5000*MS:
        return 'no_A'
    if len(a.t) < 5 or a.t[4]+100*MS > issue:
        return 'late_A'
    if tied(a) or clash(a, 5, issue):
        return 'A_clash'
    p = max((d for d in earlier if d.b and len(d.t) >= 5 and d.t[4] < start
             and start-d.t[0] <= 30000*MS and not dispute(d)
             and not tied(d) and not clash(d, 5, issue)), key=lambda d: d.t[0], default=None)
    own = p.outcome-predict(p) if p else 0
    error = a.outcome-predict(a)
    k = predict(b)
    base = max(20, k+np.clip(own/4, -20, 20))
    if len(b.t) < 5:
        return 'unknown'
    collision = any(abs(x-y) <= 2*MS for d in calls if d is not b
                    for y in d.t for x in b.t[3:5])
    return (a.line, p.line if p else 0, int(collision), abs(a.ipi-b.ipi) if min(a.ipi, b.ipi)>0 else -1,
            b.second/MS, min(cap, b.second/MS), k, own, base, error, b.outcome)


def ceiling(error, residual, weight):
    # For each magnitude layer, a nondecreasing adjustment can activate
    # only a suffix of the ordered cue magnitudes. Charge absolute loss
    # by its slope. Optimal suffixes shrink as the layer rises.
    error = np.rint(error*(2*MS))
    saving = 0
    for sign in (-1, 1):
        keep = error*sign > 0
        if not keep.any():
            continue
        x, idx = np.unique(abs(error[keep]), return_inverse=True)
        y, w = sign*residual[keep], weight[keep]
        edge = np.unique(np.r_[0, 20, np.clip(y, 0, 20)])
        for lo, hi in zip(edge, edge[1:]):
            rates = np.bincount(idx, w*np.where(y >= hi, 1, -1), minlength=len(x))
            saving += (hi-lo)*max(0, max(np.cumsum(rates[::-1])))
    return saving


def report(label, rows, test=False):
    if not rows:
        print('empty', label)
        return
    days = Counter(row[0] for row in rows)
    w = np.array([1/(len(days)*days[row[0]]) for row in rows])
    second, cap, nearest, own, base, cue, y = np.array([r[-7:] for r in rows]).T
    shift = np.clip(cue/4, -20, 20)
    errors = abs(np.array([second, cap, nearest, base, base+shift])-y)
    gain = errors[3]-errors[4]
    limit = ceiling(cue, y-base, w)
    print('score', label, len(rows), int((gain>1e-9).sum()), int((gain< -1e-9).sum()),
          *(f'{x:.7f}' for x in [*(errors@w), w@gain, limit]))
    if not test:
        return
    opposite = errors[3]-abs(base-shift-y)
    print('reverse', label, *(f'{x:.7f}' for x in
          (w@opposite, ceiling(-cue, y-base, w), gain.mean(), opposite.mean(), w@(errors[2]-errors[3]))))
    repeat = abs(np.maximum(0, base+np.clip(own/4, -20, 20))-y)
    print('repeat', label, f'{w@repeat:.7f}', f'{w@(repeat-errors[4]):.7f}', f'{gain.sum():.7f}')
    for factor, bound in ((.25, 40), (.5, 40), (.75, 20), (1, 20)):
        alone = np.maximum(20, nearest+np.clip(factor*own, -bound, bound))
        print('own-only', label, factor, bound, f'{w@abs(alone-y):.7f}')
    by = [sum(w[i]*gain[i] for i, r in enumerate(rows) if r[0] == d) for d in days]
    flips = sum(sum(i*j for i, j in zip(by, signs)) >= sum(by)-1e-10
                for signs in product([-1, 1], repeat=len(days)))
    recs = defaultdict(list)
    for i, row in enumerate(rows):
        recs[row[1]].append(i)
    rng = np.random.default_rng(460)
    draws = np.zeros((999, len(y)))
    for group in recs.values():
        idx = (np.arange(len(group))[None, :]-rng.integers(len(group), size=(999, 1))) % len(group)
        draws[:, group] = shift[group][idx]
    losses = abs(base[None, :]+draws-y[None, :])@w
    print('controls', label, flips, 2**len(days), len(recs), sum(len(g)>1 for g in recs.values()),
          1+int(sum(losses <= errors[4]@w+1e-10)), 1000, f'{losses.mean():.7f}')


def review(root, rows):
    # Labels and complete gaps are diagnostic only. Never feed them to fit or choose.
    with checked(root, 'dswp-2014-2016-retagged-maor-2025.csv').open() as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    for day, _, b, a, prev, *_ in rows:
        if day == '103':
            for line in (b, a, prev):
                r = source[line]
                assert r['nClicks']=='5'
                g = [ns(r[f'ICI{k}'])/MS for k in range(1, 5)]
                print('type-check', b, line, r['guy_coda_type'], min(g), max(g))


def main(root, later):
    train = training(root)
    panels = defaultdict(list)
    pool = load(root, later)
    assert len(next(c.t for c in pool['061'] if c.line == 156)) == 1
    assert len(next(c.t for c in pool['061'] if c.line == 396)) == 40
    for day, group in sorted(pool.items()):
        month = day in ('140', '143')
        panel = 'May' if month else ('dev' if day in DEV else 'later')
        tag = DEV.get(day, min(c.rec[2:6] for c in group if c.b))
        cap, predict = fit(train, day)
        counts, records = Counter(), defaultdict(list)
        for c in group:
            records[c.rec].append(c)
        for rec, calls in sorted(records.items()):
            if not month and rec[2:6] != tag:
                continue
            rivals = [r for r in group if r.b and r.rec[:6] != rec[:6]]
            for b in sorted((c for c in calls if c.b), key=lambda c: c.t[0]):
                result = choose(b, calls, rivals, predict, cap)
                if isinstance(result, str):
                    counts[result] += 1
                else:
                    counts['score'] += 1
                    row = day, rec, b.line, *result
                    print('case', panel, *row)
                    panels[panel].append(row)
        print('flow', panel, day, cap, dict(counts))
    for label, rows in panels.items():
        if label == 'later':
            review(root, rows)
        report(label, rows, True)
        report(label+'-clean', [r for r in rows if not r[5]])
        report(label+'-ipi', [r for r in rows if not r[5] and r[6] >= .2-1e-10])
        report(label+'-history', [r for r in rows if r[4]])
        for day in sorted({r[0] for r in rows}):
            report(day, [r for r in rows if r[0] == day])
            report('omit-'+day, [r for r in rows if r[0] != day], day == '103')
            print('date-total', day, sum(abs(r[-1]-r[-3])-abs(r[-1]-r[-3]-np.clip(r[-2]/4, -20, 20))
                                         for r in rows if r[0] == day))


if __name__ == '__main__':
    main(Path(sys.argv[1]), '--later' in sys.argv)
