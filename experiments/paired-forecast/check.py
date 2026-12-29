"""Recount the primary sample and score using independent formulas."""
import csv
import os
import sys
from fractions import Fraction
from pathlib import Path

for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.special import expit
from scipy.io import loadmat

import forecast
from windows import Archive, Motion


def reconstruct(args):
    """Scan every integer second, rebuilding clicks, windows and outcomes."""
    import s06
    with args.source.open(encoding='utf-8-sig') as file:
        rows = list(csv.DictReader(file))
    with (args.labels/'deployments.csv').open(encoding='utf-8-sig') as file:
        deploy = {r['tag']: r for r in csv.DictReader(file)}
    manifest = (args.labels/'inputs.sha256').read_text().splitlines()
    result = []
    seen = set()
    day, prev = 0, None
    for pos, entry in enumerate(manifest, 1):
        basename = entry.split()[1]
        tag = basename[:9]
        key = (int(tag[2:4]), int(tag[5:8]))
        if prev is None or prev[0] != key[0] or key[1]-prev[1] > 1:
            day += 1
        prev = key
        if (not args.all_files and pos in (7, 9, 16, 23, 26)) or key in seen:
            continue
        subset = [r for r in rows if r['Tag'].endswith(tag[-4:])]
        first = [set(), set()]
        allmarks = [set(), set()]
        for r in subset:
            if not r['Focal']:
                continue
            k = int(float(r['Focal']))
            now = Fraction(r['TsTo'])
            first[k].add(round(now*10**6))
            allmarks[k].add(round(now*10**6))
            for j in range(1, int(float(r['nClicks']))):
                dt = Fraction(r.get('ICI'+str(j)) or '0')
                if dt <= 0:
                    break
                now += dt
                allmarks[k].add(round(now*10**6))
        if not first[1]:
            continue
        seen.add(key)
        mat = loadmat(args.directory/basename, variable_names=['p', 'A', 'fs'])
        acc, p, fs = mat['A'], mat['p'].ravel(), mat['fs'].item()
        if tag in s06.FAULTS:
            p = np.ravel(s06.mend(p.reshape(-1, 1), fs, s06.FAULTS[tag]))
        lo = float(deploy[tag]['on_whale_s'])
        hi = min(float(deploy[tag]['off_whale_s']), len(acc)/fs,
                 s06.END.get(tag, 1e10), {12: 16346, 17: 6432}.get(pos, 1e10))
        times = np.arange(len(p))/fs
        seconds = np.arange(int(np.ceil(lo))+12, int(hi)-4)
        wearer = np.array(sorted(first[1]))
        ready = np.searchsorted(wearer, seconds*10**6-1200000)
        before = np.searchsorted(wearer, seconds*10**6-8000000)
        for second in seconds[ready > before]:
            left = int((second-8)*fs)
            right = int((second+1)*fs)+2
            tt = times[left:right] - second
            aa = acc[left:right]
            depth = p[left:right]
            if not np.isfinite(aa[tt<0]).all() or not np.isfinite(depth[tt<0]).all():
                continue
            if any(np.median(depth[(tt >= j) & (tt < j+1)]) < 2 for j in range(-8, 0)):
                continue

            def d(a, b):
                v = aa[(tt >= a-1e-8) & (tt < b-1e-8)]
                return np.sqrt(np.square(v[1:]-v[:-1]).sum(1)).mean()

            if not np.isfinite(d(0, .6)):
                continue
            moved = d(0, .6) > d(-2, -1.4)
            t = int(second)*10**6
            # Brute-force set filters, without the forecast's bisection logic.
            future = min((c for c in allmarks[1] if c >= t), default=t+4*10**6)
            if future >= t+2400000:
                cat = 1
            elif future in first[1] and future >= t+800000:
                cat = 0
            else:
                cat = 2
            cue = any(t-1200000 <= a < t-200000 and
                      all(abs(b-a) > 1000 for b in allmarks[1] if b < t)
                      for a in first[0])
            result.append((day, int(second), cat, bool(moved), cue))
    return result


def newton(x, y, train):
    xx, yy = x[train], y[train].astype(int)
    if not yy.size or np.ptp(yy) == 0:
        return np.full(len(x), (yy.sum()+1)/(len(yy)+2))
    # Penalise raw coefficients in proportion to training variances.
    # Centring leaves the free intercept invariant.
    mu = xx.mean(0)
    use = np.ptp(xx, axis=0) > 0
    design = np.column_stack((np.ones(len(x)), (x-mu)[:, use]))
    u = design[train]
    penalty = np.diag(4*u.var(0))
    coef = np.zeros(u.shape[1])
    for _ in range(80):
        z = u @ coef
        prob = expit(z)
        g = u.T @ (prob-yy) + penalty @ coef
        h = (u.T*(prob*(1-prob))) @ u + penalty
        step = np.linalg.solve(h, g)
        if np.max(abs(u @ step)) < 1e-10:
            break
        coef -= step / max(1., np.linalg.norm(step @ g)**.5/8)
    else:
        raise ArithmeticError('Newton fit failed')
    return expit(design @ coef)


def probability(p, q, odds, cat, moved):
    lo, hi = np.maximum(0, p+q-1), np.minimum(p, q)
    for _ in range(52):
        x = (lo+hi)/2
        low = x*(1-p-q+x) < odds*(p-x)*(q-x)
        lo, hi = np.where(low, x, lo), np.where(low, hi, x)
    return np.where(cat == 0, np.where(moved, x, p-x), np.where(moved, q-x, 1-p-q+x))


def recalc(windows):
    g = np.array([v.day for v in windows])
    cat = np.array([v.category for v in windows])
    m = np.array([v.moved for v in windows])
    x = np.array([v.features for v in windows])
    c = x[:, 0].astype(bool)
    x = np.column_stack((x, c*x[:, 2], c*x[:, 7], c*x[:, -2]))
    scores = []
    for day in np.unique(g):
        train = (g != day) & (cat != 2)
        p = newton(x, cat == 0, train).clip(.01, .99)
        q = newton(x, m, train).clip(.01, .99)

        def loss(j, keep):
            return -np.log(probability(p[keep], q[keep], 2**(j*.25),
                                       cat[keep], m[keep])).sum()

        best = min(range(-12, 13), key=lambda k: (loss(k, train & ~c), abs(k), k))
        keep = (g == day) & c & (cat != 2)
        scores.append((loss(best, keep)-loss(best+4, keep))/(g == day).sum())
    return scores


def prefix_checks():
    """Cutoff outcomes, coincident clicks and later row details must not alter X."""
    def row(role, *marks):
        return role, marks, (False,)*3, ()

    history = [row(1, 5000000, 5500000), row(0, 9300000, 9999500)]
    altered = [row(1, 5000000, 5500000, 10800000),
               row(0, 9300000, 9999500, 10200000), row(1, 10000000), row(0, 11100000)]
    t = 10000000
    first, after = Archive(history), Archive(altered)
    assert first.features(t) == after.features(t)
    assert first.outcome(t) == 1 and after.outcome(t) == 2
    assert Archive([row(1, t+800000)]).outcome(t) == 0
    assert Archive([row(1, t+2400000)]).outcome(t) == 1
    test = Motion.__new__(Motion)
    test.time = np.arange(120)*100000
    test.depth = np.ones(120)*10
    test.step = np.arange(119, dtype=float)
    test.valid = np.full(120, True)
    before = test.window(t)[0]
    test.step[99:] = 0  # first difference touching the forecast cutoff
    test.depth[100:] = 0
    changed = test.window(t)[0]
    assert before[0] == changed[0] and before[1] != changed[1]


def main(args):
    prefix_checks()
    plan, _ = forecast.prepare(args.source, args.directory, args.tools, args.labels, args.all_files)
    sample = forecast.build(plan)[0][0]
    expected = [(v.day, v.second, v.category, v.moved, bool(v.features[0])) for v in sample]
    other = reconstruct(args)
    assert expected == other, (len(expected), len(other), len(set(expected)^set(other)))
    scores = recalc(sample)
    g, _, _, _, _, _, gain, *_ = forecast.fit(sample)
    delta = max(abs(forecast.mean_by_group(g, gain[:, 0])-scores))
    assert delta < 1e-7
    print('cutoff checks passed, matched', len(other), 'opportunities')
    print('Newton and bisection', f'{np.mean(scores):+.8f}', 'max difference < 1e-7')


if __name__ == '__main__':
    main(forecast.parse())
