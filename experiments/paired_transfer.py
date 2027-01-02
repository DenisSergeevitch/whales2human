"""Replay paired-transfer-plan.md. Redirect stdout for the JSON lines audit."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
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


def reference(a, b, pool, age):
    valid = ((u, v) for u, v in pool if 0 <= a.start-u.end <= age
             and 0 <= b.start-v.end <= age)
    return max(valid, key=lambda pair: (pair[1].end, -pair[1].line), default=None)


def times(pair):
    return [str(k) for mark in pair for k in (mark.start, mark.end)]


def effective_count(times):
    """One plus inverse gap concentration, for one block of clicks."""
    if not times:
        return 0.
    ordered = sorted(times)
    span = ordered[-1]-ordered[0]
    if not span:
        return 1.
    squares = sum((b-a)**2 for a, b in zip(ordered, ordered[1:]))
    return float(1+span**2/squares)


def timing(pair, ref, streams, clock='B', retention=.5):
    index = 0 if clock == 'A' else 1
    now, prior = pair[index], ref[index]
    elapsed = float(now.start-prior.start)
    assert elapsed > 0
    current, previous = (np.asarray(features(mark.gaps)) for mark in (now, prior))
    # Decimal starts and gaps throughout. Keep coincident rows distinct.
    marks = sorted((m for m in streams[index] if prior.end <= m.start < now.start),
                   key=lambda m: (m.start, m.line))
    blocks = [[t for t in accumulate(m.gaps, initial=m.start) if t < now.start]
              for m in marks]
    counts = {m.line: len(block) for m, block in zip(marks, blocks)}
    included = [t for block in blocks for t in block]
    bc = sum(map(effective_count, blocks))
    # Rotate across row boundaries before sorting within each new block.
    rotated = included[1:] + included[:1]
    fp = 0.
    start = 0
    for block in blocks:
        end = start + len(block)
        fp += effective_count(rotated[start:end])
        start = end
    # Divide once so symmetric placements stay on the equality boundary.
    displacement = sum(t-prior.end for t in included)
    late = float(2*displacement/(now.start-prior.end)) if counts else 0.
    effective = effective_count(included)
    weight = retention**(bc/5)
    return current-weight*previous, current, previous, elapsed, counts, late, effective, bc, fp


def proportional(current, previous):
    denom = abs(current)+abs(previous)
    return np.divide(current-previous, denom, out=np.zeros_like(denom, dtype=float),
                     where=denom > 0)


def overlap(current, previous):
    return np.median([np.zeros_like(current), current, previous], axis=0)


def cohort(calls, depths, name, dt=0, ds=0, spacing=50, limit=.5,
           age=60, means=False, clock='B', retention=.5):
    rows = {}
    for x, y, offset in q['PAIRS']:
        audit = StringIO()
        with redirect_stdout(audit):
            links = q['links'](calls[x], calls[y], D(offset), D(limit))
        log('links', run=name, tags=[x, y], audit=audit.getvalue().splitlines())
        for caller, tag in ((x, y), (y, x)):
            pairs = [(a, b) if caller == x else (b, a) for a, b in links]
            pool = [(a, b) for a, b in pairs if a.role == 'A' and flags(a.gaps) == flags(b.gaps)]
            last = -np.inf
            for a, b in sorted(pairs, key=lambda p: (ctx['tick'](p[1]), p[1].line)):
                if a.role != 'A':
                    continue
                t = ctx['tick'](b)+dt
                s = floor(10*(a.start-1))+ds
                key = f'{caller}:{a.line}/{tag}:{b.line}'
                info = dict(run=name, key=key, t=t, s=s, times=times((a, b)))
                ref = reference(a, b, pool, age)
                if flags(a.gaps) != flags(b.gaps) or ref is None:
                    reason = 'disagree' if flags(a.gaps) != flags(b.gaps) else 'no reference'
                    log('exclude', **info, reason=reason)
                    continue
                info.update(reference_key=f'{caller}:{ref[0].line}/{tag}:{ref[1].line}',
                            reference_times=times(ref))
                aw = windows(depths[caller], s, 2, means)
                data = depths[tag]
                w = windows(data, t+50, 5, means)
                if w is None:
                    reason = 'B coverage'
                elif aw is None:
                    reason = 'A coverage'
                elif t-last < spacing:
                    reason = 'spacing'
                else:
                    np.testing.assert_array_equal(w[:4], windows(data[:t+1], t, 4, means))
                    np.testing.assert_array_equal(aw, windows(depths[caller][:s+1], s, 2, means))
                    last = t
                    streams = calls[caller], calls[tag]
                    x_new, current, previous, elapsed, counts, late, effective, bc, fp = timing(
                        (a, b), ref, streams, clock, retention)
                    n, clicks = len(counts), sum(counts.values())
                    rows[key] = (tag, x_new, w, aw, current, previous, elapsed, n, clicks, late, effective, bc, fp)
                    log('case', **info, a_windows=aw, current=current, reference=previous,
                        x=x_new, P=elapsed, L=late, E=effective, Bc=bc, Fp=fp, windows=w, N=n, intervening=list(counts),
                        M=n, I=clicks, click_counts=list(counts.values()),
                        starts=[m.line for m in calls[tag] if t < 10*m.start <= t+50])
                    continue
                log('exclude', **info, reason=reason)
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
    tags, x, w, aw, current, previous, elapsed, n, clicks, late, effective, bc, fp = map(np.asarray, zip(*rows.values()))
    dates = np.array([tag[:3] for tag in tags])
    prior, now, future = (w[:, 1:4] if earlier else w[:, 2:]).transpose(1, 0, 2)
    u, v = speed(prior), speed(now)
    r, recent = speed(aw[:, 0]), speed(aw[:, 1])
    h = aw[:, -1, -1]-now[:, -1]
    m = abs(np.column_stack((recent, r, recent-r, v, u, v-u, recent-v, r-u,
                             (recent-r)-(v-u), h)))
    signs = np.sign(np.column_stack((v, recent, v-u, recent-r, recent-v, r-u, h,
                                     recent*v, (recent-r)*(v-u), h*v)))
    return (tags, dates, x, m, signs.T, travel(prior, now), travel(now, projection(now)),
            travel(now, projection(now, prior)), travel(now, future), current, previous, elapsed, n, clicks, late, effective, bc, fp)


def products(x, m):
    return (x[:, :, None]*m[:, None, :]).reshape(len(m), -1)


def mae(a, y):
    # Per-call absolute errors, averaged after grouping by date.
    return abs(a.reshape(len(y), -1, 20)-y[:, None]).reshape(a.shape)


def fit(dates, z, projected, y, shrink=.8, label=None, x=None, clip=True, method="agree", zeros=None):
    """Cross-fit every predictor against every target, target varying fastest."""
    folds = groups(dates)
    background = np.empty_like(y, dtype=float)
    pred = np.empty((len(y), z.shape[1], y.shape[1]))
    unsupported = np.zeros(z.shape[1], bool)
    for held, test in folds.items():
        train = np.flatnonzero(dates != held)
        weights = np.array([1/((len(folds)-1)*len(folds[d])) for d in dates[train]])
        mean = weights @ y[train]
        background[test] = mean
        residual = y[train]-projected[train]
        wz = weights[:, None]*z[train]
        denom = (wz*z[train]).sum(axis=0)
        unsupported |= denom <= 1e-12
        if method in ('original', 'half'):
            cross = wz.T @ residual
            beta = np.divide(shrink*cross, denom[:, None], out=np.zeros_like(cross),
                             where=denom[:, None] > 1e-12)
            if method == 'half':
                beta /= 2
        else:
            # Keep dates separate, even if one contributes only a few cases.
            slopes = []
            for day, idx in folds.items():
                if day == held:
                    continue
                moment = np.mean(z[idx]**2, axis=0)[:, None]
                cross = (z[idx].T @ (y[idx]-projected[idx]))/len(idx)
                slopes.append(np.divide(cross, moment, out=np.zeros_like(cross),
                                        where=moment > 1e-12))
            a, b = slopes
            reduce = np.maximum if method == 'larger' else np.minimum
            agree = ((a > 0) & (b > 0)) | ((a < 0) & (b < 0))
            beta = np.where(agree, shrink*np.sign(a)*reduce(abs(a), abs(b)), 0.)
        if zeros is not None:
            zeros[held] = (beta == 0).ravel()
        pred[test] = projected[test][:, None]+z[test, :, None]*beta
        stats = {}
        if x is not None:
            var = weights @ ((x[train]-weights @ x[train])**2)
            unsupported |= (var <= 1e-12).repeat(z.shape[1]//x.shape[1])
            stats['variance'] = var
        if label:
            log('fit', label=label, held=held, beta=beta.ravel(), shrink=shrink,
                denominator=denom, mean=mean, **stats)
    if clip:
        pred[:, :, :15] = np.maximum(pred[:, :, :15], 0)
    return pred.reshape(len(y), -1), background, unsupported.repeat(y.shape[1])


def balanced(values, dates):
    return np.mean([values[idx].mean(axis=0) for idx in groups(dates).values()], axis=0)


def planted(rows):
    _, dates, x, m, signs, *_ = inputs(rows)
    for batch, g in enumerate(signs, 1):
        check_plants(batch, dates, products(x, m)*g[:, None])


def check_plants(batch, dates, predictors):
    for i, z in enumerate(predictors.T):
        y = np.repeat(z[:, None], 20, axis=1)
        projected = np.zeros_like(y)

        def predict(target):
            return fit(dates, z[:, None], projected, target, clip=False)

        pred, _, unsupported = predict(y)
        for held in groups(dates).values():
            train = np.delete(z, held)
            train_dates = np.delete(dates, held)
            if all(np.mean(train[idx]**2) > 1e-12 for idx in groups(train_dates).values()):
                np.testing.assert_allclose(pred[held], .8*y[held], atol=EPS, rtol=0)
            changed = y.copy()
            changed[held] += 1000
            np.testing.assert_array_equal(pred[held], predict(changed)[0][held])
        for j in range(20):
            log('planted', batch=batch, cycle=20*i+j+1, unsupported=unsupported[j], leakage=False,
                max_error=abs(pred[:, j]-.8*z).max())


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


def sign_support(dates, g):
    counts = {d: [int(sum(g[idx] == k)) for k in (-1, 0, 1)]
              for d, idx in groups(dates).items()}
    ok = all(np.any(g[dates != d] < 0) and np.any(g[dates != d] > 0) for d in counts)
    return counts, ok


def signed_controls(sign, m, current, previous, elapsed, n, clicks, late, effective, bc, fp):
    delta = current-previous
    period = elapsed[:, None]
    stronger = np.where(abs(current) >= abs(previous), current, previous)
    shared = overlap(current, previous)
    weight = .5**(bc[:, None]/5)
    late_weight = .5**(late[:, None]/5)
    cluster = .5**((2*clicks-effective)[:, None]/5)
    uniform = .5**(clicks[:, None]/5)
    mirror = .5**((2*clicks-late)[:, None]/5)
    return dict(time=sign*products(current-2**(-period/5)*previous, m),
                count=sign*m*weight,
                calls=sign*products(current-.5**n[:, None]*previous, m),
                uniform=sign*products(current-uniform*previous, m),
                mirror=sign*products(current-mirror*previous, m),
                late=sign*products(current-late_weight*previous, m),
                cluster=sign*products(current-cluster*previous, m),
                pooled=sign*products(current-.5**(effective[:, None]/5)*previous, m),
                false_boundary=sign*products(current-.5**(fp[:, None]/5)*previous, m),
                fixed=sign*products(current-.5*previous, m),
                growing=sign*products(current-(1-weight)*previous, m),
                proportional=sign*products(proportional(current, previous), m),
                introduced=sign*products(current-shared, m),
                direction=sign*products(np.sign(delta), m),
                shared=sign*products(shared, m),
                discarded=sign*products(previous-shared, m),
                average=sign*products((current+previous)/2, m),
                stronger=sign*products(stronger, m),
                change=sign*products(delta, m), size=sign*products(abs(delta), m),
                rate=sign*products(delta/period, m),
                pace=sign*m/period)


def score(name, rows, shrink=.8, earlier=False):
    tags, dates, x, m, signs, history, projected, accel, y, current, previous, elapsed, n, clicks, late, effective, bc, fp = inputs(rows, earlier)
    log('nonzero', run=name, features=FEATURES,
        dates={day: np.count_nonzero(x[idx], axis=0) for day, idx in groups(dates).items()})
    log('separation', run=name, dates={
        day: {str(k): int(sum(n[idx] == k)) for k in np.unique(n[idx])}
        for day, idx in groups(dates).items()})
    base = np.tile(mae(projected, y), (1, 100))
    xm = products(x, m)
    main = name == 'main'
    results = []
    if main:
        shifted = products(roll(x, tags)[0], m)
        fixed = dict(baseline=projected, H=history, K=accel)
        for key, z in [('unsigned', xm), ('constant', np.ones_like(x[:, :1]))]:
            fixed[key], fixed['mean'], _ = fit(dates, z, projected, y, label=key)
        common = {k: balanced(mae(v, y), dates) for k, v in fixed.items()}
    for batch, g in enumerate(signs, 1):
        support, ok = sign_support(dates, g)
        log('support', run=name, batch=batch, negative_zero_positive=support, supported=ok)
        sign = g[:, None]
        zeros = {}
        pred, _, unsupported = fit(dates, sign*xm, projected, y, shrink,
                                   f'{batch}/model' if main else None, x, zeros=zeros)
        errors = mae(pred, y)
        gains = base-errors
        overall = balanced(gains, dates)
        if not main:
            results.append(overall)
            continue
        singles = []
        case_controls = {}
        losses = dict(common, model=balanced(errors, dates))
        for method in ('original', 'half', 'larger'):
            rival = fit(dates, sign*xm, projected, y, method=method, label=f'{batch}/{method}')[0]
            losses[method] = balanced(mae(rival, y), dates)
        for key, z in [('m', sign*m), ('x', sign*x), ('sign', sign), ('shift', sign*shifted),
                       ('current', sign*products(current, m)),
                       ('reference', sign*products(previous, m)),
                       *signed_controls(sign, m, current, previous, elapsed, n, clicks, late, effective, bc, fp).items()]:
            forecast = fit(dates, z, projected, y, label=f'{batch}/{key}')[0]
            error = mae(forecast, y)
            losses[key] = balanced(error, dates)
            if key in ('calls', 'uniform', 'mirror', 'late', 'cluster', 'pooled', 'false_boundary'):
                case_controls[key] = base-error
            if key in ('current', 'reference'):
                singles.append(error)
        results.append((losses, gains, overall, unsupported | (not ok),
                        single_wins(dates, errors, *singles), case_controls, zeros))
    return results


def rotations(rows):
    tags, dates, x, m, signs, _, projected, _, y, *_ = inputs(rows)
    base = np.tile(mae(projected, y), (1, 100))
    baseline = balanced(base, dates)
    maxima = np.empty((999, len(signs)))
    rng = np.random.default_rng(3525)
    for rep, row in enumerate(maxima):
        rotated, offsets = roll(x, tags, rng)
        xm = products(rotated, m)
        for b, g in enumerate(signs):
            simulated = fit(dates, g[:, None]*xm, projected, y)[0]
            row[b] = relative(balanced(base-mae(simulated, y), dates), baseline).max()
        log('rotation', rep=rep+1, offsets=offsets, maximum=row.max(), batches=row)
    return maxima


def fractions(maxima, b, ratio):
    exceed = maxima >= ratio-EPS
    return tuple((1+int(mask.sum()))/(1+len(mask))
                 for mask in (exceed.any(axis=1), exceed[:, b]))


def select(scores, i):
    # g*x omits the middle (motion) index. g*m drops the leading timing index.
    return {k: v[(i//200)*20+i%20] if k == 'x' else v[i % len(v)]
            for k, v in scores.items()}


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    rows = cohort(calls, data, 'main')
    planted(rows)
    results = score('main', rows)
    maxima = rotations(rows)
    earlier = score('earlier', rows, earlier=True)
    reruns = {}
    for name, opts in dict(A=dict(clock='A'), quarter=dict(retention=.25),
                           three_quarters=dict(retention=.75), means=dict(means=True),
                           minus=dict(dt=-5), plus=dict(dt=5), s_minus=dict(ds=-5),
                           s_plus=dict(ds=5), tight=dict(limit=.1),
                           recent=dict(age=30), spacing=dict(spacing=100), low=dict(shrink=.5),
                           high=dict(shrink=1.)).items():
        shrink = opts.pop('shrink', .8)
        other = cohort(calls, data, name, **opts)
        log('membership', run=name, n=len(other), added=sorted(other.keys()-rows.keys()),
            lost=sorted(rows.keys()-other.keys()))
        reruns[name] = score(name, other, shrink)

    for b, result in enumerate(results):
        summarize(rows, b, result, maxima, earlier[b], {k: v[b] for k, v in reruns.items()})


RIVALS = ('original', 'half', 'larger', 'H', 'K', 'mean', 'constant', 'unsigned', 'm', 'x', 'sign',
          'current', 'reference', 'time', 'count', 'calls', 'uniform', 'mirror', 'late', 'cluster', 'pooled', 'false_boundary', 'fixed', 'growing', 'proportional',
          'introduced', 'direction', 'shared', 'discarded', 'average', 'stronger', 'change', 'size', 'rate', 'pace')


def by_direction(delta, gains):
    return subsets(np.sign(delta), gains, ('negative', 'zero', 'positive'), -1)


def subsets(labels, gains, names, start=0):
    result = {}
    for value, name in enumerate(names, start):
        subset = gains[labels == value]
        result[name+'_n'] = len(subset)
        result[name+'_gain'] = subset.mean() if len(subset) else None
    return result


def single_wins(dates, model, current, reference):
    wins = np.zeros(model.shape[1], dtype=int)
    for idx in groups(dates).values():
        best = np.minimum(current[idx].mean(axis=0), reference[idx].mean(axis=0))
        wins += best-model[idx].mean(axis=0) > EPS
    return wins


def summarize(rows, b, result, maxima, earlier, reruns):
    tags, dates, *_, current, previous, elapsed, n, clicks, late, effective, bc, fp = inputs(rows)
    delta = current-previous
    mae_scores, gains, overall, unsupported, wins, case_controls, zeros = result
    dg, tg = groups(dates), groups(tags)
    counts = {d: len(idx) for d, idx in dg.items()}
    for i, gain in enumerate(overall):
        losses = select(mae_scores, i)
        baseline = losses['baseline']
        controls = {k: baseline-v for k, v in losses.items() if k not in ('model', 'baseline')}
        by_date = {d: gains[idx, i].mean() for d, idx in dg.items()}
        by_tag = {t: gains[idx, i].mean() for t, idx in tg.items()}
        omit = {d: np.mean([v for k, v in by_date.items() if k != d]) for d in counts}
        checks = {k: v[i] for k, v in reruns.items()}
        g = gains[:, i]
        ratio = relative(gain, baseline)
        fraction, local = fractions(maxima, b, ratio)
        decision = verdict(len(counts) != 3 or min(counts.values()) < 2 or unsupported[i],
                           gain, baseline, [controls[k] for k in RIVALS],
                           [earlier[i], controls['shift']],
                           [g.mean(), *by_date.values(), *checks.values()], fraction)
        log('summary', batch=b+1, cycle=i+1, global_id=2000*b+i+1,
            batch_rotation=local, shifted=controls['shift'], unsupported=unsupported[i],
            feature=FEATURES[i//200], mode=MODES[i//20%10],
            measure=MEASURES[i//5%4], window=SPANS[i%5], relative=ratio,
            counts=counts, zeros={day: int(a[i]) for day,a in zeros.items()}, **by_direction(delta[:, i//200], g),
            **subsets(n >= 2, g, ('clear', 'interrupted')),
            **{k+'_case_gains': v[:, i] for k, v in case_controls.items()},
            mae=losses, gain=gain, controls=controls, earlier=earlier[i],
            margin=gain-max(controls['current'], controls['reference']), single_dates=wins[i],
            dates=by_date, tags=by_tag, omitted=omit, equal_call=g.mean(), reruns=checks,
            rotation=fraction, verdict=decision, case_gains=g,
            best=list(rows)[g.argmax()], worst=list(rows)[g.argmin()],
            wtl=[sum(g > EPS), sum(abs(g) <= EPS), sum(g < -EPS)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
