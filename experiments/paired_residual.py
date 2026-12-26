"""Replay paired-residual-plan.md. Redirect stdout for the JSON lines audit."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
EPS = 1e-10
FEATURES = ('duration', 'opening', 'closing', 'balance', 'unevenness')
MODES = ('one', 'sign', 'speed', 'momentum')


def log(kind, **fields):
    print(json.dumps(dict(kind=kind, **fields), default=lambda a: a.tolist(),
                     allow_nan=False, separators=(',', ':')))


def flags(gaps):
    a, b, c, d = gaps
    return b > a, d > c, b+c > a+d, b+d > a+c


def features(gaps):
    a, b, c, d = map(float, gaps)
    total = a+b+c+d
    return [np.log(total), np.log(b/a), np.log(d/c), np.log((b+c)/(a+d)),
            float(max(gaps)-min(gaps))/total]


def windows(data, end, count, means=False):
    start = end+1-50*count
    if start < 0 or end >= len(data):
        return None
    raw = data[start:end+1].reshape(count, 5, 10)
    if np.isfinite(raw).all():
        return (np.mean if means else np.median)(raw, axis=2)


def cohort(calls, depths, name, dt=0, spacing=50, limit=.5, means=False, use_a=False):
    rows = {}
    for x, y, offset in q['PAIRS']:
        audit = StringIO()
        with redirect_stdout(audit):
            links = q['links'](calls[x], calls[y], D(offset), D(limit))
        log('links', run=name, tags=[x, y], audit=audit.getvalue().splitlines())
        for caller, tag in ((x, y), (y, x)):
            pairs = [(a, b) if caller == x else (b, a) for a, b in links]
            last = -np.inf
            for a, b in sorted(pairs, key=lambda p: (ctx['tick'](p[1]), p[1].line)):
                if a.role != 'A':
                    continue
                t = ctx['tick'](b)+dt
                key = f'{caller}:{a.line}/{tag}:{b.line}'
                data = depths[tag]
                w = windows(data, t+50, 4, means)
                if flags(a.gaps) != flags(b.gaps):
                    reason = 'disagree'
                elif w is None:
                    reason = 'coverage'
                elif t-last < spacing:
                    reason = 'spacing'
                else:
                    np.testing.assert_array_equal(w[:3], windows(data[:t+1], t, 3, means))
                    last = t
                    rows[key] = (tag, features(a.gaps if use_a else b.gaps), w)
                    log('case', run=name, key=key, t=t, x=rows[key][1], windows=w,
                        starts=[m.line for m in calls[tag] if t < 10*m.start <= t+50])
                    continue
                log('exclude', run=name, key=key, t=t, reason=reason)
    return rows


def groups(labels):
    return {k: np.flatnonzero(labels == k) for k in np.unique(labels)}


def roll(x, tags, rng=None):
    out = x.copy()
    offsets = {}
    for tag, idx in groups(tags).items():
        step = 1 if rng is None else int(rng.integers(len(idx)))
        offsets[tag] = step
        out[idx] = np.roll(x[idx], step, axis=0)
    return out, offsets


def paths(w):
    prior, now, future = w.transpose(1, 0, 2)
    u, v = [(a[:, -1]-a[:, 0])/4 for a in (prior, now)]
    m = np.column_stack((np.ones_like(v), np.sign(v), v, v-u))
    return m, v[:, None]*np.arange(1, 6), future-now[:, -1:]


def fit(dates, x, m, p, target, ridge=.25, label=None):
    """Columns in feature-major order. x=None gives the four raw m fits."""
    folds = groups(dates)
    y = target-p
    count = 1 if x is None else x.shape[1]
    pred = np.empty((len(y), 4*count, 5))
    base = np.empty_like(y)
    constant = np.zeros(count, bool)
    for held, test in folds.items():
        train = np.concatenate([idx for d, idx in folds.items() if d != held])
        weights = np.array([.5/len(folds[d]) for d in dates[train]])

        def avg(a):
            return np.einsum('i,ij->j', weights, a[train])

        scale = {}
        if x is None:
            z = m
        else:
            mu = avg(x)
            sd = np.sqrt(avg((x-mu)**2))
            constant |= sd <= EPS
            scaled = np.divide(x-mu, sd, out=np.zeros_like(x), where=sd > EPS)
            z = (scaled.clip(-3, 3)[:, :, None]*m[:, None, :]).reshape(len(y), -1)
            scale = dict(mu=mu, sd=sd)
        center, intercept = avg(z), avg(y)
        dz = z-center
        cov = np.einsum('i,ij,ik->jk', weights, dz[train], y[train]-intercept)
        beta = cov/(avg(dz**2)[:, None]+ridge)
        base[test] = p[test]+intercept
        pred[test] = base[test, None, :]+dz[test, :, None]*beta
        if label:
            log('fit', label=label, held=held, intercept=intercept, center=center,
                beta=beta, ridge=ridge, **scale)
    return pred, base, constant.repeat(4)


def errors(pred, target):
    return np.abs(pred-target[:, None, :]).mean(axis=2)


def balanced(values, dates):
    return np.mean([values[idx].mean(axis=0) for idx in groups(dates).values()], axis=0)


def planted():
    dates = np.repeat(np.arange(3), 6)
    x = np.tile(np.arange(-3., 3.), 3)[:, None]
    m = np.ones((18, 4))
    p = np.zeros((18, 5))
    y = x*np.arange(1, 6)
    pred, base, _ = fit(dates, x, m, p, y)
    for d in range(3):
        held = dates == d
        changed = y.copy()
        changed[held] += 1000
        other = fit(dates, x, m, p, changed)[0]
        np.testing.assert_array_equal(pred[held], other[held])
        assert errors(pred, y)[held].mean() < np.abs(base-y)[held].mean()
    return float(np.abs(base-y).mean()-errors(pred, y).mean())


def verdict(insufficient, gain, baseline, rivals, earlier, shifted, checks, fraction):
    if insufficient:
        return 'insufficient'
    if gain <= max(0, *rivals)+EPS:
        return 'retire'
    if (gain >= .05*baseline and gain > max(earlier, shifted)+EPS
            and min(checks) > EPS and fraction <= .05):
        return 'candidate'
    return 'inconclusive'


def score(name, rows, ridge=.25, earlier=False):
    tags, x, w = map(np.asarray, zip(*rows.values()))
    dates = np.array([tag[:3] for tag in tags])
    m, p, target = paths(w[:, :3] if earlier else w[:, 1:])
    pred, base, constant = fit(dates, x, m, p, target, ridge, name)
    forecasts = dict(model=pred, intercept=base[:, None], persistence=p[:, None])
    if name == 'main':
        for control, cue in [('m', None), ('change', abs(m[:, 3:])),
                             ('shift', roll(x, tags)[0])]:
            forecasts[control] = fit(dates, cue, m, p, target, label=control)[0]
    err = {k: errors(v, target) for k, v in forecasts.items()}
    for i, key in enumerate(rows):
        log('forecast', run=name, key=key, target=target[i], m=m[i],
            predictions={k: v[i] for k, v in forecasts.items()},
            errors={k: v[i] for k, v in err.items()})
    gains = err['intercept']-err['model']
    overall = balanced(gains, dates)
    log('gain', run=name, gain=overall, constant=constant)
    if name != 'main':
        return overall

    maxima = []
    rng = np.random.default_rng(3488)
    for rep in range(499):
        rotated, offsets = roll(x, tags, rng)
        simulated = fit(dates, rotated, m, p, target)[0]
        null = balanced(err['intercept']-errors(simulated, target), dates)
        maxima.append(null.max())
        log('rotation', rep=rep+1, offsets=offsets, gains=null, maximum=null.max())
    return dates, tags, err, gains, overall, constant, np.array(maxima)


def main(root):
    log('planted', gain=planted(), leakage=False)
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    rows = cohort(calls, data, 'main')
    dates, tags, err, gains, overall, constant, maxima = score('main', rows)
    earlier = score('earlier', rows, earlier=True)
    reruns = {}
    for name, opts in dict(A=dict(use_a=True), means=dict(means=True),
                           minus=dict(dt=-5), plus=dict(dt=5), tight=dict(limit=.1),
                           spacing=dict(spacing=100), low=dict(ridge=.05),
                           high=dict(ridge=1.)).items():
        ridge = opts.pop('ridge', .25)
        other = cohort(calls, data, name, **opts)
        log('membership', run=name, n=len(other), added=sorted(other.keys()-rows.keys()),
            lost=sorted(rows.keys()-other.keys()))
        reruns[name] = score(name, other, ridge)

    counts = {d: len(idx) for d, idx in groups(dates).items()}
    mae = {k: balanced(v, dates) for k, v in err.items()}
    for i, gain in enumerate(overall):
        losses = {k: v[i % len(v)] for k, v in mae.items()}
        baseline = losses['intercept']
        controls = {k: baseline-losses[k] for k in ('persistence', 'm', 'change', 'shift')}
        by_date = {d: gains[idx, i].mean() for d, idx in groups(dates).items()}
        by_tag = {t: gains[idx, i].mean() for t, idx in groups(tags).items()}
        omit = {d: np.mean([v for k, v in by_date.items() if k != d]) for d in counts}
        checks = {k: v[i] for k, v in reruns.items()}
        equal = gains[:, i].mean()
        fraction = (1+np.sum(maxima >= gain-EPS))/500
        decision = verdict(len(counts) != 3 or min(counts.values()) < 2 or constant[i],
                           gain, baseline, [controls[k] for k in ('persistence','m','change')],
                           earlier[i], controls['shift'], [equal, *by_date.values(),
                           *checks.values()], fraction)
        g = gains[:, i]
        log('summary', cycle=i+1, feature=FEATURES[i//4], mode=MODES[i%4],
            counts=counts, mae=losses, gain=gain, controls=controls, earlier=earlier[i],
            dates=by_date, tags=by_tag, omitted=omit, equal_call=equal, reruns=checks,
            rotation=fraction, verdict=decision,
            wtl=[sum(g > EPS), sum(abs(g) <= EPS), sum(g < -EPS)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
