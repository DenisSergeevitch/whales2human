"""T-3008: count both deadlines on identical B origins and score at the last click."""
from copy import copy
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
for script, pin in [
    ('lead_placebo.py', 'a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c'),
    ('lead_placebo_may.py', 'cd6cf16cc94828861b08ef7ad83262b9a848a5bdcc0ba7dc2073e9fca93608b8')
]:
    if sha256((EXP/script).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != pin:
        raise ValueError('Check T-865 reader '+script)
sys.path.insert(0, str(EXP))
import lead_placebo as L
import lead_placebo_may as M


@dataclass
class Case:
    unit: str
    day: str
    values: tuple
    sec: int
    length: int
    event: bool
    duration: int
    span: bool
    cluster: int
    minute: int
    shifted: int

    def label(self, h=4):
        if self.event:
            return int(self.length <= h*self.sec)
        return 0 if self.length >= h*self.sec else -1

    @property
    def outcome(self):
        return self.label()

    @property
    def x(self):
        return self.values[11]

    @property
    def first(self):
        return int(self.event and self.duration+self.length <= 4*self.sec)


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


def duration(root, unit):
    lines = (EXP/"missed-codas"/"inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in (ln.split() for ln in lines)}
    rel = "S04/"+unit+".flac"
    data = (root/rel).read_bytes()
    if sha256(data).hexdigest() != hashes[rel]:
        raise ValueError(rel)
    assert data[:4] == b"fLaC" and data[4] & 127 == 0
    v = int.from_bytes(data[18:26], "big")
    hz, samples = v >> 44, v % (2**36)
    assert hz == 60000
    return (samples*L.SEC)//hz


def eligible(rows, o, sec):
    e = o.end
    if sum(r.focal == 1 and r.complete and r.end == e for r in rows) != 1:
        return False
    if any(r.flag and r.start <= e and r.reach >= e-60*sec for r in rows):
        return False
    if any(r.block is not None and r.block <= e <= r.reach+7*sec for r in rows):
        return False
    return not any(r.focal == 1 and (o.start, o.line) < (r.start, r.line)
                   and r.start <= e for r in rows)


def truncate(rows, e):
    for r in rows:
        if r.start > e:
            continue
        a = copy(r)
        a.clicks = [c for c in r.clicks if c <= e]
        a.reach = min(r.reach, e)
        if r.end is not None and r.end > e:
            a.end, a.complete = None, False
        yield a


def covariates(rows, b, e, sec, mode, truncate):
    t = e
    # Compare complete input to copies logically cut at the forecast.
    stream = [(r.focal, r.start, [c for c in r.clicks if c <= t],
               r.end if r.complete and r.end <= t else None)
              for r in rows if r.start <= t] if truncate else [
                  (r.focal, r.start, r.clicks, r.end) for r in rows]
    b_starts = sorted(s for f, s, _, _ in stream if f == 1)
    prior = [end for f, _, _, end in stream if f == 1 and end is not None and end < b.start]
    last = max(prior, default=b.start-30*sec)
    other = [(s, cs) for f, s, cs, _ in stream if f == 0]
    on = sorted(s for s, _ in other)
    b_marks = sorted(c for f, _, cs, _ in stream if f == 1 for c in cs if c <= e)
    tol = sec//1000

    def cue(shift):
        for s, cs in other:
            if not (b.start-shift-sec < s <= b.start-shift):
                continue
            if mode == 'three' and sum(c <= e for c in cs) < 3:
                continue
            if mode == 'screen' and any(c <= e and L.count(b_marks, c-tol-1, c+tol) for c in cs):
                continue
            if any(b.start-shift <= c <= e-shift for c in cs):
                return 1
        return 0
    return (1., log1p((e-b.start)/sec), log1p(b.n),
            log1p(L.count(b_starts, e-30*sec, e-6*sec)),
            log1p(L.count(b_starts, e-6*sec, e)),
            log1p(min(30, (b.start-last)/sec)),
            int(any(s <= e-30*sec for _, s, _, _ in stream)),
            log1p(L.count(on, e-30*sec, e-6*sec)),
            log1p(L.count(on, e-6*sec, e)),
            log1p((e-max([e-30*sec]+[c for _, cs in other for c in cs if c <= e]))/sec),
            int(L.count(on, b.start, e) > 0),
            cue(0), cue(sec+e-b.start))


def read(root, early, mode='main'):
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
        if mode == 'omit':
            rows = [r for r in rows if r.tag != 'sw061b']
    else:
        rows, dates = M.load(root, views=mode == 'views'), M.DATES
        if mode == 'clean':
            rows = [r for r in rows if r.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')]
    L.flag_duplicates(rows, dates)
    rows = [r for r in rows if not r.unit.startswith('screen:')]
    intervals, _ = L.build_intervals(rows, dates)
    if mode == 'main':
        assert len(intervals) == (1002 if early else 258)
    sec = L.SEC
    seen = {(u, e): (length, event) for u, e, length, event, *_ in intervals}
    assert len(seen) == len(intervals)
    cases, files = [], 0
    for u, rr in sorted(group(rows, lambda r: r.unit).items()):
        if all(r.focal is None for r in rr):
            continue
        end = None if early else duration(root, u)
        files += int(end is not None)
        origin = min(r.start for r in rr)
        cluster, reach = -1, None
        for o in sorted(rr, key=lambda a: (a.start, a.line)):
            if reach is None or o.start > reach+30*sec:
                cluster += 1
            reach = o.reach if reach is None else max(reach, o.reach)
            if o.focal != 1 or not o.complete:
                continue
            e = o.end
            valid = eligible(rr, o, sec)
            if mode == 'main':
                assert valid == eligible(list(truncate(rr, e)), o, sec)
            if not valid:
                continue
            v = covariates(rr, o, e, sec, mode, False)
            assert v == covariates(rr, o, e, sec, mode, True)
            length, event = seen.pop((u, e), (0, False))
            span = end is not None and end >= e+4*sec and not any(
                (r.flag and e < r.start <= e+4*sec) or
                (r.block is not None and e < r.block <= e+4*sec) for r in rr)
            cases.append(Case(u, dates[o.tag], v, sec, length, event, e-o.start, span,
                              cluster, (e-origin)//(60*sec), (e-origin+30*sec)//(60*sec)))
    assert not seen
    print(mode, 'early' if early else 'May', 'origins', len(cases), 'units',
          len(set(r.unit for r in cases)), 'verified FLACs', files)
    return cases


H = list(range(11))
MODELS = [H, H+[11], H+[12]]


def fit(rows, cols):
    x = np.array([r.values for r in rows])[:, cols]
    y = np.array([r.outcome for r in rows])
    assert y.min() == 0 and y.max() == 1
    w = np.zeros(len(cols))
    ridge = np.eye(len(cols))
    ridge[0, 0] = 0

    def objective(v):
        a = x@v
        return np.logaddexp(0, (1-2*y)*a).sum()+0.5*v@ridge@v

    for _ in range(80):
        a = x@w
        p = np.exp(-np.logaddexp(0, -a))
        grad = x.T@(p-y)+ridge@w
        if abs(grad).max() < 1e-8:
            return w
        hessian = (x.T*(p*(1-p)))@x+ridge
        d = np.linalg.solve(hessian, grad)
        while objective(w-d) > objective(w)+1e-11:
            d *= .5
        w -= d
    raise ArithmeticError('Newton fit failed')


def train(rows):
    known = [r for r in rows if r.outcome >= 0]
    return [fit(known, cols) for cols in MODELS]


def predict(rows, fits):
    return [(r, np.array([np.array(r.values)[c]@w for c, w in zip(MODELS, fits)]))
            for r in rows]


def show(label, preds, listed=False):
    a = np.array([v for _, v in preds])
    y = np.array([0 if listed and r.span and r.outcome < 0 else r.outcome for r, _ in preds])
    x = np.array([r.x for r, _ in preds])
    z = np.array([r.values[12] for r, _ in preds])
    good = y >= 0
    if not good.any():
        print(label, 'unsupported')
        return
    p = np.exp(-np.logaddexp(0, -a))
    ll = -np.logaddexp(0, (1-2*y[:, None])*a)
    gain = ll[:, 1]-ll[:, 0]
    brier = ((p[good]-y[good, None])**2).mean(axis=0)
    d0 = np.logaddexp(0, a[:, 0])-np.logaddexp(0, a[:, 1])
    d1 = d0+a[:, 1]-a[:, 0]
    bounds = [np.where(good, gain, op(d0, d1)).mean() for op in (np.minimum, np.maximum)]
    vals = [y[good].mean(), *p[good, :2].mean(0), gain[good].mean(),
            (ll[good, 2]-ll[good, 0]).mean(), brier[0]-brier[1], *bounds]
    print(label, sum(good), sum(y[good]), sum(x[good]), y[good]@x[good],
          sum(z[good]), sum(~good), *(f'{v:+.8f}' for v in vals))


def clocks(rows, label):
    for d in (None, 0, 1):
        kept = [r for r in rows if d is None or r.values[10] == d]
        known = [r for r in kept if r.outcome != -1]

        def counts(rr):
            groups = [[r for r in rr if r.x == x] for x in (0, 1)]
            return np.array([[len(g), sum(r.first for r in g), sum(r.outcome for r in g)]
                             for g in groups])

        def diff(t):
            return t[1, 1:]/t[1, 0]-t[0, 1:]/t[0, 0]

        table = counts(known)
        deltas, weights = [], []
        for u in group(known, lambda r: r.unit).values():
            t = counts(u)
            if t[:, 0].min():
                deltas.append(diff(t))
                weights.append(t[:, 0].prod()/len(u))
        out = []
        if table[:, 0].min():
            a, b = diff(table)
            out.extend([a, b, b-a])
        if weights:
            out.extend(np.average(deltas, axis=0, weights=weights))
        print('clock', label, d, *table.ravel(), len(kept)-len(known), len(weights),
              *(f'{v:+.8f}' for v in out))


def waits(rows, name):
    print(name, 'ties b+4, E+4, B duration >=4',
          sum(r.event and r.length+r.duration == 4*r.sec for r in rows),
          sum(r.event and r.length == 4*r.sec for r in rows),
          sum(r.duration >= 4*r.sec for r in rows))
    print('h N0 cumulative bin unknown N1 cumulative bin unknown [capped X minus non-X s]')
    prev = 0
    for h in [1, 2, 3, 4, 5, 8, 16]:
        lo, hi, values = [], [], []
        for x in [0, 1]:
            rr = [r for r in rows if r.x == x]
            c = Counter(r.label(h) for r in rr)
            nbin = sum(r.event and prev*r.sec < r.length <= h*r.sec for r in rr)
            values.extend((len(rr), c[1], nbin, c[-1]))
            lo.append(sum(min(h, r.length/r.sec) for r in rr)/len(rr))
            hi.append(sum(min(h, r.length/r.sec) if r.event else h for r in rr)/len(rr))
        if h in (4, 8):
            values.extend([f'{lo[1]-hi[0]:+.6f}', f'{hi[1]-lo[0]:+.6f}'])
        print(h, *values)
        prev = h


def experiment(root, mode):
    early = read(root, True, mode)
    may = read(root, False, mode)
    full = train(early)
    print(mode, 'X slope', f'{full[1][-1]:+.8f}')
    print('sample N hits X Xhits Z unknown rate pH pHX gainX gainZ Brier_reduction low high')
    held, deletions = [], []
    for day in sorted(set(r.day for r in early)):
        fit0 = train([r for r in early if r.day != day])
        fold = predict([r for r in early if r.day == day], fit0)
        held.extend(fold)
        if mode == 'main':
            show(day, fold)
            deletions.append((day, predict(may, fit0)))
    future = predict(may, full)
    show('early', held)
    show('May', future)
    for day, rr in sorted(group(future, lambda x: x[0].day).items()):
        show(day, rr)
        if mode == 'main':
            for x in (0, 1):
                show('posthoc-'+day+'-X'+str(x), [(r, a) for r, a in rr if r.x == x])
    if mode == 'main':
        show('May-listed', future, True)
        for day, rr in deletions:
            show('train-without-'+day, rr)
        for u in sorted(set(r.unit for r in may)):
            show('test-without-'+u, [(r, a) for r, a in future if r.unit != u])
        print('clock label D N0 b0 E0 N1 b1 E1 unknown units raw_b raw_E shift within_b within_E')
        for label, rows in [('early', early), ('May', may)]:
            clocks(rows, label)
            for day, rr in sorted(group(rows, lambda r: r.day).items()):
                clocks(rr, day)
            waits(rows, label)


if __name__ == '__main__':
    for scenario in ['main', 'three', 'screen', 'omit', 'views', 'clean']:
        experiment(Path(sys.argv[1]), scenario)
