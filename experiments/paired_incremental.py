"""Replay paired-incremental-plan.md. Redirect stdout for the JSON lines audit."""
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
FEATURES = ('tempo', 'b/a', 'c/b', 'd/c', 'middle', 'late', 'alternation',
            'spread', 'roughness', 'mirror')
MODES = ('q', 'r', 'q-r', 'v', 'u', 'v-u', 'q-v', 'r-u', '(q-r)-(v-u)', 'h')
MEASURES = ('descent', 'ascent', 'total', 'net')
SPANS = (1, 2, 3, 4, 5)


def log(kind, **fields):
    print(json.dumps(dict(kind=kind, **fields), default=lambda a: a.tolist(),
                     allow_nan=False, separators=(',', ':')))


def flags(gaps):
    a, b, c, d = gaps
    return b > a, d > c, b+c > a+d, b+d > a+c


def features(gaps):
    a, b, c, d = map(float, gaps)
    total = a+b+c+d
    return [np.log(total), np.log(b/a), np.log(c/b), np.log(d/c),
            np.log((b+c)/(a+d)), np.log((c+d)/(a+b)), np.log((a+c)/(b+d)),
            float(max(gaps)-min(gaps))/total, (abs(a-b)+abs(b-c)+abs(c-d))/total,
            (abs(a-d)+abs(b-c))/total]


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
                w = windows(data, t+50, 5, means)
                if flags(a.gaps) != flags(b.gaps):
                    reason = 'disagree'
                elif w is None:
                    reason = 'B coverage'
                elif aw is None:
                    reason = 'A coverage'
                elif t-last < spacing:
                    reason = 'spacing'
                else:
                    np.testing.assert_array_equal(w[:4], windows(data[:t+1], t, 4, means))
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


def speed(w):
    return (w[:, -1]-w[:, 0])/4


def travel(u, v):
    steps = np.diff(v, prepend=u[:, -1:], axis=1)
    return np.hstack([a.cumsum(axis=1) for a in
                      (steps.clip(min=0), (-steps).clip(min=0), abs(steps), steps)])


def projection(now, prior=None):
    j = np.arange(1, 6)
    v = speed(now)[:, None]
    path = now[:, -1:]+v*j
    if prior is not None:
        path += j*(j+1)*(v-speed(prior)[:, None])/10
    return path


def inputs(rows, earlier=False):
    tags, x, w, aw = map(np.asarray, zip(*rows.values()))
    dates = np.array([tag[:3] for tag in tags])
    prior, now, future = (w[:, 1:4] if earlier else w[:, 2:]).transpose(1, 0, 2)
    u, v = speed(prior), speed(now)
    r, recent = speed(aw[:, 0]), speed(aw[:, 1])
    h = aw[:, -1, -1]-now[:, -1]
    m = abs(np.column_stack((recent, r, recent-r, v, u, v-u, recent-v, r-u,
                             (recent-r)-(v-u), h)))
    return (tags, dates, x, m, travel(prior, now), travel(now, projection(now)),
            travel(now, projection(now, prior)), travel(now, future), np.column_stack((v, v-u)))


def folds(dates):
    by_date = groups(dates)
    for held, test in by_date.items():
        train = np.flatnonzero(dates != held)
        weights = np.array([1/((len(by_date)-1)*len(by_date[d])) for d in dates[train]])
        yield held, test, train, weights


def standardize(values, train, weights):
    centered = values - weights @ values[train]
    var = weights @ (centered[train]**2)
    good = var > 1e-12
    return np.divide(centered, np.sqrt(var), where=good, out=np.zeros_like(centered)), good


def design(x, m, speed_terms, train, weights):
    """Pair x call x column. Timing varies slowest."""
    raw = np.column_stack((speed_terms, x, m))
    norm, good = standardize(raw, train, weights)
    i, k = np.indices((x.shape[1], m.shape[1])).reshape(2, -1)
    i += 2
    k += 2+x.shape[1]
    z, supported = standardize(norm[:, i]*norm[:, k], train, weights)
    d = np.stack(np.broadcast_arrays(norm[:, :1], norm[:, 1:2],
                                     norm[:, i], norm[:, k], z), axis=-1)
    return d.transpose(1, 0, 2), supported & good[i] & good[k]


def ridge(d, residual, train, weights, penalty):
    # Batch all pairs, solving the twenty right-hand sides together.
    a = d[:, train]
    b = residual[:, train]
    center = weights @ a
    intercept = weights @ b
    a = a-center[:, None]
    wt = a.transpose(0, 2, 1)*weights
    beta = np.linalg.solve(wt @ a + penalty*np.eye(a.shape[-1]), wt @ (b-intercept[:, None]))
    return intercept-(center[:, None] @ beta)[:, 0], beta


def predict(d, residual, projected, test, train, weights, penalty, audit=None):
    intercept, beta = ridge(d, residual, train, weights, penalty)
    if audit is not None:
        log('fit', held=audit[0], model=audit[1], intercept=intercept, beta=beta)
    pred = projected[test]+intercept[:, None]+d[:, test] @ beta
    pred[:, :, :15] = pred[:, :, :15].clip(min=0)
    return pred.transpose(1, 0, 2).reshape(len(test), -1)


def fit(dates, x, m, speed_terms, projected, y, penalty=.25, main=False):
    pairs = x.shape[1]*m.shape[1]
    residual = (y-projected)[None]
    models = dict(baseline=[0, 1, 2, 3], model=[0, 1, 2, 3, 4])
    if main:
        models['m'] = [0, 1, 3]
    forecasts = {k: np.empty((len(y), pairs*20)) for k in models}
    unsupported = np.zeros(pairs, bool)
    for held, test, train, weights in folds(dates):
        d, supported = design(x, m, speed_terms, train, weights)
        unsupported |= ~supported
        for key, cols in models.items():
            forecasts[key][test] = predict(d[:, :, cols], residual, projected, test, train,
                                           weights, penalty, (held, key) if main else None)
    return forecasts, unsupported.repeat(20)


def balanced(values, dates):
    return np.mean([values[idx].mean(axis=0) for idx in groups(dates).values()], axis=0)


def planted(rows):
    _, dates, x, m, _, projected, _, _, speed_terms = inputs(rows)
    for held, test, train, weights in folds(dates):
        d, supported = design(x, m, speed_terms, train, weights)
        residual = np.repeat(d[:, :, -1:], 20, axis=2)
        changed = residual.copy()
        changed[:, test] += 1000
        losses = []
        for a in (d[:, :, :4], d):
            intercept, beta = ridge(a, residual, train, weights, .25)
            errors = residual[:, train]-intercept[:, None]-a[:, train] @ beta
            losses.append(weights @ (errors**2)+.25*(beta**2).sum(axis=1))
            args = projected, test, train, weights, .25
            np.testing.assert_array_equal(predict(a, residual, *args), predict(a, changed, *args))
        delta = losses[0]-losses[1]
        np.testing.assert_array_less(EPS, delta[supported])
        log('planted', held=held, supported=supported, improvement=delta, leakage=False)


def relative(gain, baseline):
    return np.divide(gain, baseline, out=np.zeros_like(gain), where=baseline > 1e-12)


def verdict(insufficient, gain, baseline, rivals, guards, checks, fraction):
    if insufficient or baseline <= 1e-12:
        return 'insufficient'
    if gain <= max(0, *rivals)+EPS:
        return 'retire'
    if (gain >= .05*baseline and gain > max(guards)+EPS
            and min(checks) > EPS and fraction <= .05):
        return 'candidate'
    return 'inconclusive'


def errors(forecasts, y):
    return {k: abs(v.reshape(len(y), -1, 20)-y[:, None]).reshape(v.shape)
            for k, v in forecasts.items()}


def score(name, rows, penalty=.25, earlier=False):
    tags, dates, x, m, history, projected, accel, y, speed_terms = inputs(rows, earlier)
    forecasts, unsupported = fit(dates, x, m, speed_terms, projected, y, penalty, name == 'main')
    if name == 'main':
        mean = np.empty_like(y)
        for _, test, train, weights in folds(dates):
            mean[test] = weights @ y[train]
        shifted, _ = fit(dates, roll(x, tags)[0], m, speed_terms, projected, y)
        forecasts.update(J=projected, H=history, K=accel, mean=mean,
                         shift=shifted['model'], shift_baseline=shifted['baseline'])
    err = errors(forecasts, y)
    gains = err['baseline']-err['model']
    overall = balanced(gains, dates)
    log('gain', run=name, gain=overall, unsupported=unsupported,
        baseline=balanced(err['baseline'], dates), model=balanced(err['model'], dates))
    if name != 'main':
        return overall

    for i, key in enumerate(rows):
        log('forecast', run=name, key=key, target=y[i], m=m[i], speed_terms=speed_terms[i],
            predictions={k: v[i] for k, v in forecasts.items()},
            errors={k: v[i] for k, v in err.items()}, gain=gains[i])
    maxima = []
    rng = np.random.default_rng(3509)
    for rep in range(999):
        rotated, offsets = roll(x, tags, rng)
        simulated, _ = fit(dates, rotated, m, speed_terms, projected, y)
        e = errors(simulated, y)
        null = relative(balanced(e['baseline']-e['model'], dates), balanced(e['baseline'], dates))
        maxima.append(null.max())
        log('rotation', rep=rep+1, offsets=offsets, maximum=null.max(), cycle=null.argmax()+1)
    return dates, tags, err, gains, overall, unsupported, np.array(maxima)


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    rows = cohort(calls, data, 'main')
    planted(rows)
    dates, tags, err, gains, overall, unsupported, maxima = score('main', rows)
    earlier = score('earlier', rows, earlier=True)
    reruns = {}
    for name, opts in dict(A=dict(use_a=True), means=dict(means=True),
                           minus=dict(dt=-5), plus=dict(dt=5), s_minus=dict(ds=-5),
                           s_plus=dict(ds=5), tight=dict(limit=.1),
                           spacing=dict(spacing=100), low=dict(penalty=.1),
                           high=dict(penalty=1.)).items():
        penalty = opts.pop('penalty', .25)
        other = cohort(calls, data, name, **opts)
        log('membership', run=name, n=len(other), added=sorted(other.keys()-rows.keys()),
            lost=sorted(rows.keys()-other.keys()))
        reruns[name] = score(name, other, penalty)

    counts = {d: len(idx) for d, idx in groups(dates).items()}
    mae_scores = {k: balanced(v, dates) for k, v in err.items()}
    for i, gain in enumerate(overall):
        losses = {k: v[i % len(v)]
                  for k, v in mae_scores.items()}
        baseline = losses['baseline']
        controls = {k: baseline-v for k, v in losses.items() if k in ('J', 'H', 'K', 'mean', 'm')}
        controls['shift'] = losses['shift_baseline']-losses['shift']
        by_date = {d: gains[idx, i].mean() for d, idx in groups(dates).items()}
        by_tag = {t: gains[idx, i].mean() for t, idx in groups(tags).items()}
        omit = {d: np.mean([v for k, v in by_date.items() if k != d]) for d in counts}
        checks = {k: v[i] for k, v in reruns.items()}
        g = gains[:, i]
        ratio = relative(gain, baseline)
        fraction = (1+np.sum(maxima >= ratio-EPS))/1000
        decision = verdict(len(counts) != 3 or min(counts.values()) < 2 or unsupported[i],
                           gain, baseline, [controls[k] for k in ('J', 'H', 'K', 'mean', 'm')],
                           [earlier[i], controls['shift']],
                           [g.mean(), *by_date.values(), *checks.values()], fraction)
        log('summary', cycle=i+1, feature=FEATURES[i//200], mode=MODES[i//20%10],
            measure=MEASURES[i//5%4], window=SPANS[i%5], relative=ratio,
            counts=counts,
            mae=losses, gain=gain, controls=controls, earlier=earlier[i],
            dates=by_date, tags=by_tag, omitted=omit, equal_call=g.mean(), reruns=checks,
            rotation=fraction, verdict=decision, case_gains=g,
            best=list(rows)[g.argmax()], worst=list(rows)[g.argmin()],
            wtl=[sum(g > EPS), sum(abs(g) <= EPS), sum(g < -EPS)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
