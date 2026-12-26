"""Replay paired-coordination-plan.md. Redirect stdout for the JSON lines audit."""
from contextlib import redirect_stdout
from io import StringIO
import json
from math import floor
from pathlib import Path
import runpy
import sys

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
EPS = 1e-10
FEATURES = ('duration', 'opening', 'closing', 'balance', 'unevenness')
MODES = ('q', 'r', 'q-r', 'q-v', 'r-v', '(q-r)-(v-u)', 'sign(h)', 'sign(h)*abs(q-v)')
PATHS = ('ramp', 'early', 'late', 'pulse', 'return')
F = np.array([[.2, .4, .6, .8, 1], [.5, 1, 1, 1, 1], [0, 0, 0, .5, 1],
              [.5, 1, .5, 0, 0], [0, 0, .5, 1, .5]])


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


def cohort(calls, depths, name, dt=0, ds=0, spacing=50, limit=.5, means=False, use_a=False):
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
                s = floor(10*(a.start-1))+ds
                aw = windows(depths[caller], s, 2, means)
                key = f'{caller}:{a.line}/{tag}:{b.line}'
                data = depths[tag]
                w = windows(data, t+50, 4, means)
                if flags(a.gaps) != flags(b.gaps):
                    reason = 'disagree'
                elif w is None:
                    reason = 'B coverage'
                elif aw is None:
                    reason = 'A coverage'
                elif t-last < spacing:
                    reason = 'spacing'
                else:
                    np.testing.assert_array_equal(w[:3], windows(data[:t+1], t, 3, means))
                    np.testing.assert_array_equal(aw, windows(depths[caller][:s+1], s, 2, means))
                    last = t
                    rows[key] = (tag, features(a.gaps if use_a else b.gaps), w, aw)
                    log('case', run=name, key=key, t=t, s=s, a_windows=aw,
                        times=[str(k) for mark in (a, b) for k in (mark.start, mark.end)],
                        x=rows[key][1], windows=w,
                        starts=[m.line for m in calls[tag] if t < 10*m.start <= t+50])
                    continue
                log('exclude', run=name, key=key, t=t, s=s, reason=reason)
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


def paths(w, aw):
    prior, now, future = w.transpose(1, 0, 2)
    u, v = [(a[:, -1]-a[:, 0])/4 for a in (prior, now)]
    r, recent = ((aw[:, :, -1]-aw[:, :, 0])/4).T
    direction = np.sign(aw[:, -1, -1]-now[:, -1])
    m = np.column_stack((recent, r, recent-r, recent-v, r-v, (recent-r)-(v-u),
                         direction, direction*abs(recent-v)))
    return m, v[:, None]*np.arange(1, 6), future-now[:, -1:]


def products(x, m):
    return (x[:, :, None]*m[:, None, :]).reshape(len(m), -1)


def fit(dates, x, m, p, target, shrink=.8, label=None):
    """Columns ordered by feature, movement, then path. None selects m alone."""
    folds = groups(dates)
    y = target-p
    z = m if x is None else products(x, m)
    pred = np.empty((len(y), z.shape[1], len(F), 5))
    insufficient = np.zeros(z.shape[1], bool)
    for held, test in folds.items():
        train = np.flatnonzero(dates != held)
        weights = np.array([1/((len(folds)-1)*len(folds[d])) for d in dates[train]])

        def avg(a):
            return weights @ a[train]

        stats = {}
        if x is not None:
            var = avg((x-avg(x))**2)
            insufficient |= (var <= 1e-12).repeat(m.shape[1])
            stats = dict(variance=var)
        denom = avg(z**2)
        insufficient |= denom <= 1e-12
        cross = (z[train].T*weights) @ y[train] @ F.T
        norm = denom[:, None]*(F**2).sum(axis=1)
        beta = np.divide(shrink*cross, norm, out=np.zeros_like(cross),
                         where=denom[:, None] > 1e-12)
        pred[test] = p[test, None, None, :]+(z[test, :, None]*beta)[..., None]*F
        if label:
            log('fit', label=label, held=held, beta=beta.ravel(), shrink=shrink,
                denominator=denom, **stats)
    return pred.reshape(len(y), -1, 5), insufficient.repeat(len(F))


def errors(pred, target):
    return np.abs(pred-target[:, None, :]).mean(axis=2)


def balanced(values, dates):
    return np.mean([values[idx].mean(axis=0) for idx in groups(dates).values()], axis=0)


def inputs(rows, earlier=False):
    tags, x, w, aw = map(np.asarray, zip(*rows.values()))
    dates = np.array([tag[:3] for tag in tags])
    return tags, dates, x, *paths(w[:, :3] if earlier else w[:, 1:], aw)


def planted(rows):
    _, dates, x, m, p, _ = inputs(rows)
    z = products(x, m)
    for i in range(z.shape[1]*len(F)):
        signal = z[:, i//5, None]*F[i%5]
        target = p+signal
        pred, unsupported = fit(dates, x, m, p, target)
        if unsupported[i]:
            log('planted', cycle=i+1, unsupported=True)
            continue
        delta = pred[:, i]-p
        np.testing.assert_allclose(delta, .8*signal, atol=EPS, rtol=0)
        gain = balanced((abs(signal)-abs(signal-delta)).mean(axis=1), dates)
        if not gain > EPS:
            raise ValueError(f'No planted improvement for cycle {i+1}')
        for held in groups(dates).values():
            changed = target.copy()
            changed[held] += 1000
            other = fit(dates, x, m, p, changed)[0]
            np.testing.assert_array_equal(pred[held], other[held])
        log('planted', cycle=i+1, gain=gain, leakage=False,
            max_error=abs(delta-.8*signal).max())


def verdict(insufficient, gain, baseline, rivals, guards, checks, fraction):
    if insufficient:
        return 'insufficient'
    if gain <= max(0, *rivals)+EPS:
        return 'retire'
    if (gain >= .05*baseline and gain > max(guards)+EPS
            and min(checks) > EPS and fraction <= .05):
        return 'candidate'
    return 'inconclusive'


def score(name, rows, shrink=.8, earlier=False):
    tags, dates, x, m, p, target = inputs(rows, earlier)
    pred, constant = fit(dates, x, m, p, target, shrink, name)
    forecasts = dict(model=pred, persistence=p[:, None])
    if name == 'main':
        for control, cue, motion in [('m', None, m), ('x', x, np.ones_like(m[:, :1])),
                                     ('xv', x, p[:, :1]), ('shift', roll(x, tags)[0], m)]:
            forecasts[control] = fit(dates, cue, motion, p, target, label=control)[0]
    err = {k: errors(v, target) for k, v in forecasts.items()}
    for i, key in enumerate(rows):
        log('forecast', run=name, key=key, target=target[i], m=m[i],
            predictions={k: v[i] for k, v in forecasts.items()},
            errors={k: v[i] for k, v in err.items()})
    gains = err['persistence']-err['model']
    overall = balanced(gains, dates)
    log('gain', run=name, gain=overall, constant=constant)
    if name != 'main':
        return overall

    maxima = []
    rng = np.random.default_rng(3494)
    for rep in range(999):
        rotated, offsets = roll(x, tags, rng)
        simulated = fit(dates, rotated, m, p, target)[0]
        null = balanced(err['persistence']-errors(simulated, target), dates)
        maxima.append(null.max())
        log('rotation', rep=rep+1, offsets=offsets, gains=null, maximum=null.max())
    return dates, tags, err, gains, overall, constant, np.array(maxima)


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    rows = cohort(calls, data, 'main')
    planted(rows)
    dates, tags, err, gains, overall, constant, maxima = score('main', rows)
    earlier = score('earlier', rows, earlier=True)
    reruns = {}
    for name, opts in dict(A=dict(use_a=True), means=dict(means=True),
                           minus=dict(dt=-5), plus=dict(dt=5), s_minus=dict(ds=-5),
                           s_plus=dict(ds=5), tight=dict(limit=.1),
                           spacing=dict(spacing=100), low=dict(shrink=.5),
                           high=dict(shrink=1.)).items():
        shrink = opts.pop('shrink', .8)
        other = cohort(calls, data, name, **opts)
        log('membership', run=name, n=len(other), added=sorted(other.keys()-rows.keys()),
            lost=sorted(rows.keys()-other.keys()))
        reruns[name] = score(name, other, shrink)

    counts = {d: len(idx) for d, idx in groups(dates).items()}
    mae = {k: balanced(v, dates) for k, v in err.items()}
    for i, gain in enumerate(overall):
        losses = {k: v[(i//40)*5+i%5] if k in ("x", "xv") else v[i % len(v)] for k, v in mae.items()}
        baseline = losses['persistence']
        controls = {k: baseline-losses[k] for k in ('m', 'x', 'xv', 'shift')}
        by_date = {d: gains[idx, i].mean() for d, idx in groups(dates).items()}
        by_tag = {t: gains[idx, i].mean() for t, idx in groups(tags).items()}
        omit = {d: np.mean([v for k, v in by_date.items() if k != d]) for d in counts}
        checks = {k: v[i] for k, v in reruns.items()}
        equal = gains[:, i].mean()
        fraction = (1+np.sum(maxima >= gain-EPS))/1000
        decision = verdict(len(counts) != 3 or min(counts.values()) < 2 or constant[i],
                           gain, baseline, [controls['m'], controls['x'], controls['xv']],
                           [earlier[i], controls['shift']],
                           [equal, *by_date.values(), *checks.values()], fraction)
        g = gains[:, i]
        log('summary', cycle=i+1, feature=FEATURES[i//40], mode=MODES[i//5%8], path=PATHS[i%5],
            counts=counts, mae=losses, gain=gain, controls=controls, earlier=earlier[i],
            dates=by_date, tags=by_tag, omitted=omit, equal_call=equal, reruns=checks,
            rotation=fraction, verdict=decision,
            best=list(rows)[g.argmax()], worst=list(rows)[g.argmin()],
            wtl=[sum(g > EPS), sum(abs(g) <= EPS), sum(g < -EPS)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
