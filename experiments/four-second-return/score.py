"""T-2996: one decision four seconds into a marked B wait."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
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
    outcome: int
    values: tuple
    half: int = -1


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


def covariates(rows, b, e, sec, screened, truncate):
    t = e+4*sec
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
            if screened and any(c <= e and L.count(b_marks, c-tol-1, c+tol) for c in cs):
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
            log1p(L.count(on, e, e+3*sec)),
            log1p(L.count(on, e+3*sec, t)),
            int(any(t-sec < c <= t for _, cs in other for c in cs)),
            cue(0), cue(sec+e-b.start))


def read(root, early, mode='main'):
    if early:
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    else:
        rows, dates = M.load(root, views=mode == 'views'), M.DATES
        if mode == 'clean':
            rows = [r for r in rows if r.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')]
    L.flag_duplicates(rows, dates)
    rows = [r for r in rows if not r.unit.startswith('screen:')]
    intervals, _ = L.build_intervals(rows, dates)
    if mode == 'main':
        assert len(intervals) == (1002 if early else 258)
    sec, result = L.SEC, []
    units = group(rows, lambda r: r.unit)
    counts = Counter()
    for u, e, length, event, _, tag, _ in intervals:
        if length == 4*sec:
            counts['tie4'] += 1
        if length == 5*sec:
            counts['tie5'] += 1
        if length <= 4*sec:
            counts['early stop'] += 1
            continue
        origins = [r for r in units[u] if r.focal == 1 and r.complete and r.end == e]
        if len(origins) != 1:
            counts['ambiguous'] += 1
            continue
        args = units[u], origins[0], e, sec, mode == 'screen'
        v = covariates(*args, False)
        assert v == covariates(*args, True)
        if mode == 'history' and not v[6]:
            counts['short history'] += 1
            continue
        y = int(length <= 5*sec) if event else (0 if length >= 5*sec else -1)
        counts[['zero', 'one', 'missing'][y]] += 1
        result.append(Case(u, dates[tag], y, v))
    for rr in group([r for r in result if r.outcome >= 0], lambda r: r.unit).values():
        for i, r in enumerate(rr):
            r.half = int(i >= len(rr)//2)
    print(mode, 'earlier' if early else 'May', 'dates', len(set(dates.values())),
          'units', len(units), 'retained', len(result), sorted(counts.items()))
    return result


B = list(range(7))
H = list(range(12))
MODELS = [B, H, H+[12], H+[13], B+[12]]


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


def log_sum(a, k):
    d = np.full(k+1, -np.inf)
    d[0] = 0
    for v in a:
        d[1:] = np.logaddexp(d[1:], d[:-1]+v)
    return d[k]


def placement(known):
    result = np.zeros(2)
    for group_rows in group(known, lambda x: x[0].unit).values():
        k = sum(r.outcome for r, _ in group_rows)
        if k in (0, len(group_rows)):
            continue
        for i in [1, 2]:
            result[i-1] += (sum(a[i] for r, a in group_rows if r.outcome)
                            - log_sum([a[i] for _, a in group_rows], k))
    return (result[1]-result[0])/len(known)


def show(label, preds):
    known = [(r, a) for r, a in preds if r.outcome >= 0]
    missing = [a for r, a in preds if r.outcome < 0]
    if not known:
        print(label, 'unsupported')
        return
    y = np.array([r.outcome for r, _ in known])
    x = np.array([r.values[12] for r, _ in known])
    z = np.array([r.values[13] for r, _ in known])
    logits = np.array([a for _, a in known])
    ll = -np.logaddexp(0, (1-2*y[:, None])*logits)
    p = np.exp(-np.logaddexp(0, -logits))
    loss = np.mean((p-y[:, None])**2, axis=0)
    avg, prob = ll.mean(0), p.mean(0)
    low = high = (ll[:, 2]-ll[:, 1]).sum()
    for a in missing:
        bounds = [-np.logaddexp(0, sign*a[2])+np.logaddexp(0, sign*a[1]) for sign in (-1, 1)]
        low += min(bounds)
        high += max(bounds)
    vals = [y.mean(), prob[1], prob[2], avg[2]-avg[1], avg[3]-avg[1], avg[1]-avg[0],
            avg[4]-avg[0], loss[1]-loss[2], placement(known), low/len(preds), high/len(preds)]
    print(label, len(known), sum(y), sum(x), x@y, sum(z), z@y, len(missing),
          *(f'{v:+.7f}' for v in vals))


def experiment(root, mode):
    earlier = read(root, True, mode if mode not in ('clean', 'views') else 'main')
    may = read(root, False, mode)
    full = train(earlier)
    print(mode, 'X slope', f'{full[2][-1]:+.7f}')
    print('sample N returns X Xhits Z Zhits unknown rate meanH meanHX gainX gainZ H-B BX-B '
          'Brier_reduction placement low high')
    dates = sorted({r.day for r in earlier})
    out, deletions = [], []
    for day in dates:
        subset = train([r for r in earlier if r.day != day])
        held = predict([r for r in earlier if r.day == day], subset)
        out.extend(held)
        if mode == 'main':
            show(day, held)
            deletions.append((day, predict(may, subset)))
    future = predict(may, full)
    show('earlier', out)
    show('May', future)
    for day, rr in sorted(group(future, lambda x: x[0].day).items()):
        show(day, rr)
    if mode == 'main':
        for name, rr in [('early', out), ('May', future)]:
            for half in [0, 1]:
                show(name+'-half'+str(half), [(r, a) for r, a in rr if r.half == half])
        for day, rr in deletions:
            show('train-without-'+day, rr)
        for u in sorted({r.unit for r, _ in future}):
            show('test-without-'+u, [(r, a) for r, a in future if r.unit != u])


if __name__ == '__main__':
    for a in ([0., 0., 0.], [1., -2., 4., 1., -7.]):
        for k in range(len(a)+1):
            brute = np.logaddexp.reduce([sum(s) for s in combinations(a, k)])
            assert abs(log_sum(a, k)-brute) < 1e-12
    print('conditional normalizers agree with enumeration')
    for scenario in ['main', 'screen', 'history', 'clean', 'views']:
        experiment(Path(sys.argv[1]), scenario)
