"""Reconstruct the T-451 training set and transport its two frozen models."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
import csv
import math
from pathlib import Path
import sys

import numpy as np

M = 10**6
S = 1000*M


def ns(t):
    return round(Decimal(str(t))*S)


def files(root):
    pins = {}
    for name in ['inputs.sha256', 'paired-opening.sha256', 'may-audio.sha256']:
        for line in Path(__file__).with_name(name).read_text().splitlines():
            if line and not line.startswith('#'):
                digest, key = line.split()
                pins[key] = digest

    def checked(key):
        path = root/key
        assert sha256(path.read_bytes()).hexdigest() == pins[key]
        return path
    return pins, checked


@dataclass(eq=False)
class Row:
    line: int
    times: list
    n: int
    wear: bool
    bad: bool = False
    copy: bool = False
    echo: bool = False
    tiny: bool = False

    def gaps(self):
        return [v-u for u, v in zip(self.times, self.times[1:])]

    def same(self, other):
        return (self.n == other.n and self.n >= 2 and not self.bad and not other.bad
                and all(abs(x-y) <= 2*M for x, y in zip(self.gaps(), other.gaps())))


def flag(records, width):
    by_day = defaultdict(list)
    for name, calls in records.items():
        by_day[name[:5]].extend((name[:width], c) for c in calls)
        for c in calls:
            if not c.wear:
                c.echo = any(b.wear and abs(b.times[0]-c.times[0]) <= S and c.same(b)
                             for b in calls)
    for calls in by_day.values():
        for (u, a), (v, b) in combinations(calls, 2):
            if u != v and (a.wear or b.wear) and a.same(b):
                a.copy = b.copy = True
    print('flags', sum(c.copy for rows in records.values() for c in rows),
          sum(c.echo for rows in records.values() for c in rows))


def training(root):
    pins, checked = files(root)
    records = defaultdict(list)
    with checked(next(k for k in pins if k.startswith('dswp-'))).open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r['nClicks'])
            times = [ns(r['TsTo'])]
            stored = [ns(r['ICI'+str(j)]) for j in range(1, min(n, 41))]
            for d in stored:
                if d <= 0:
                    break
                times.append(times[-1]+d)
            records[r['Tag']].append(Row(i, times, n, r['Focal'] == '1.0',
                                         n > 40 or len(times) != n, tiny=any(d <= M for d in stored)))
    flag(records, 6)
    return records


def choose(b, k, calls, mode):
    if b.bad:
        return 'unknown'
    t = b.times[k]
    prev = [r for r in calls if t-10*S <= r.times[0] <= t and r is not b]
    if b.copy:
        return 'duplicate'
    if any(r.copy for r in prev):
        return 'history'
    anon = mode == 'anonymous'
    if any((b.same(r) and abs(b.times[0]-r.times[0]) <= S) if anon else r.echo for r in prev):
        return 'echo'
    if any(r.wear and (r.bad or r.times[-1] >= t) for r in prev):
        return 'second'
    if any(r.bad and (mode != 'train' or r.times[-1] < t) for r in prev):
        return 'other'
    last = t-b.times[k-1]
    pool = []
    for r in prev:
        if r.wear:
            continue
        j = bisect_right(r.times, t)
        if j >= 2:
            left = 2*r.times[j-1]-r.times[j-2]-t
            if left > 0:
                pool.append((left, r.line, j, r))
    pool.sort(key=lambda v: v[1])
    lead, _, j, a = min(pool, key=lambda v: abs(v[0]-last), default=(0, 0, 0, None))
    shared = a and sum(any(abs(x-y) <= M for y in b.times[:k+1])
                       for x in a.times[:j]) >= 2
    if mode != 'train':
        if min(b.gaps()[:k]) <= M or (a and min(a.gaps()[:j-1]) <= M):
            return 'tiny'
        if shared:
            return 'shared'
    near = max(0, 25*M-abs(lead-last))/(25*M) if a else 0
    x = math.copysign(near, last-lead) if last != lead else 0.
    z = [math.log(last/S), math.log(last/(b.times[k-1]-b.times[k-2])) if k > 1 else 0,
         float(k == 1), math.log(k), float(bool(pool)), near, x]
    y = (b.times[k+1]-t-last)/M
    omit = bool((near and shared) or b.tiny or (a and a.tiny))
    return Trial(b, k, a, j, [v[0] for v in pool], z, y, omit)


@dataclass
class Trial:
    b: Row
    k: int
    a: Row | None
    j: int
    pool: list
    z: list
    y: float
    omit: bool
    file: str = ''


def gather(records, mode):
    cases, totals = [], Counter()
    for name in sorted(records):
        counts = Counter()
        calls = records[name]
        for b in calls:
            if not b.wear and mode != 'anonymous':
                continue
            for k in range(1, b.n-1):
                r = choose(b, k, calls, mode)
                if isinstance(r, str):
                    counts[r] += 1
                else:
                    counts['keep'] += 1
                    r.file = name
                    cases.append(r)
        print('flow', name, dict(counts))
        totals.update(counts)
    print('counts', mode, sum(totals.values()), dict(totals))
    return cases


def design(rows):
    return np.array([[1]+r.z for r in rows]), np.clip([r.y for r in rows], -40, 40)


def fit(x, y):
    raw = x[:, 1:]
    m, s = raw.mean(0), raw.std(0)
    s[s == 0] = 1
    z = (raw-m)/s
    beta = np.linalg.solve(z.T@z+np.eye(len(m)), z.T@(y-y.mean()))
    return np.r_[y.mean()-m@(beta/s), beta/s], beta[-1]


def learn(root):
    cases = gather(training(root), 'train')
    outputs = []
    for strict in (False, True):
        sample = [r for r in cases if not strict or not r.omit]
        day = np.array([r.file[:5] for r in sample])
        print('learn', strict, len(sample), len(set(day)), sum(r.z[-1] != 0 for r in sample))
        x, y = design(sample)
        for width in (7, 8):
            z = x[:, :width]
            cv = np.empty_like(y)
            for d in sorted(set(day)):
                tr = day != d
                w, _ = fit(z[tr], y[tr])
                cv[~tr] = z[~tr]@w
            w, std = fit(z, y)
            print('cv', width, np.mean((y-cv)**2), std)
            print('model', int(strict), width, *w)
            outputs.append(np.pad(w, (0, 8-width)))
    return np.array(outputs)


def panels(root, mode):
    import xlrd
    pins, checked = files(root)
    records = defaultdict(lambda: defaultdict(list))
    for k in sorted(pins):
        if not k.endswith('.xls') or not k.startswith(('S04/', 'Remote/')):
            continue
        tag = k.startswith('S04/')
        if tag != (mode == 'may'):
            continue
        name = Path(k).stem
        w = xlrd.open_workbook(str(checked(k))).sheet_by_index(0)
        if tag and (name in ('sw140b_Coda_27', 'sw143a_Coda_8') or set(w.col_values(1)[1:])-{0, 1}):
            print('omit', name, w.nrows-1)
            continue
        group = records['May' if tag else name[:6]][name]
        for j in range(int(tag), w.nrows):
            v = w.row_values(j)
            t = [ns(x) for x in v[4 if tag else 0:] if x != '']
            assert t
            group.append(Row(j+1, t, len(t), tag and v[1] == 1, sorted(set(t)) != t))
    if mode == 'may':
        flag(records['May'], 6)
    else:
        with checked('S05/Haifa_annotations.csv').open() as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                g = [ns(r[f'ICI{j}']) for j in range(1, 40)]
                dt = [d for d in g if d > 0]
                t = list(accumulate(dt, initial=ns(r['TfS'])))
                records['birth'][r['Recording']].append(
                    Row(i, t, len(t), False, not dt or dt != g[:len(dt)]))
    return records


def rotate(cases, weights):
    rng = np.random.default_rng(451)
    banks = defaultdict(list)
    for r in cases:
        banks[r.file].append(r)
    gains = np.zeros(999)
    varied = 0
    for name in sorted(banks):
        seq = sorted(banks[name], key=lambda r: (r.b.times[r.k], r.b.line, r.k))
        x, y = design(seq)
        pred = x@weights[:2].T
        ix = [i for i, r in enumerate(seq) if r.pool]
        n = len(ix)
        loss = (y[:, None]-pred)**2
        if n < 2:
            gains += sum(loss[:, 0]-loss[:, 1])
            continue
        varied += n
        gains += sum(loss[:, 0]-loss[:, 1])-sum(loss[ix, 0]-loss[ix, 1])
        offsets = rng.integers(n, size=999)
        delta = np.empty((n, n))
        for i, k in enumerate(ix):
            r = seq[k]
            w = r.b.times[r.k]-r.b.times[r.k-1]
            for j, a in enumerate(ix):
                delta[i, j] = min(seq[a].pool, key=lambda v: abs(v-w))-w
        diff = delta[np.arange(n), (np.arange(n)[None, :]-offsets[:, None]) % n]
        near = np.maximum(0., 1-abs(diff)/(25*M))
        base = x[ix, :-2]@weights[:2, :-2].T
        loss = (y[ix, None]-base-near[..., None]*weights[:2, -2]
                + (np.sign(diff)*near)[..., None]*weights[:2, -1])**2
        gains += (loss[:, :, 0]-loss[:, :, 1]).sum(1)
    x, y = design(cases)
    loss = (y[:, None]-x@weights[:2].T)**2
    observed = (loss[:, 0]-loss[:, 1]).sum()
    print('rotate', varied, observed/len(cases), np.median(gains)/len(cases),
          (1+sum(gains >= observed-1e-7))/1000)


def score(label, rows, weights):
    if not rows:
        print('empty', label)
        return
    x, y = design(rows)
    p = x@weights.T
    z = x[:, -1]
    err = (y[:, None]-np.column_stack([p, p[:, 0]-5*z, p[:, 0]+5*z, np.zeros(len(y))]))**2
    d = err[:, 0]-err[:, 1]
    print('score', label, len(rows), len({(r.file, r.b.line) for r in rows}),
          sum(x[:, -3]), sum(z > 0), sum(z < 0), sum(abs(r.y) > 40 for r in rows),
          *err.mean(0), 'gain', d.mean(), 'win', sum(d > 1e-8), sum(d < -1e-8))


def transport(root, mode, weights):
    for panel, recs in panels(root, mode).items():
        print('panel', panel, len(recs))
        rows = gather(recs, mode)
        active = [r for r in rows if r.z[-1]]
        for r in rows:
            a = r.a
            print('case', r.file, r.b.line, r.k, a.line if a else 0, r.j, *r.z,
                  r.y, *(weights@np.array([1]+r.z)))
        score(panel, rows, weights)
        score(panel+'-cue', active, weights)
        rotate(rows, weights)
        if panel == 'May':
            for date in ['sw140', 'sw143']:
                score(date, [r for r in rows if r.file.startswith(date)], weights)
                score(date+'-cue', [r for r in active if r.file.startswith(date)], weights)
        for file in sorted(recs):
            score(file, [r for r in rows if r.file == file], weights)
            score('omit-'+file, [r for r in rows if r.file != file], weights)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    coef = learn(folder)
    path = Path(__file__).with_name('approach-click-plan.md')
    stored = [list(map(float, s.split()[3:])) for s in path.read_text().splitlines()
              if s.startswith('model ')]
    assert len(stored) == 4
    for expected, actual in zip(stored, coef):
        assert np.allclose(expected, actual[:len(expected)], rtol=0, atol=1e-8)
    if len(sys.argv) > 2:
        assert sys.argv[2] in ('may', 'anonymous')
        transport(folder, sys.argv[2], coef)
