"""Replay paired-panel-plan.md. Redirect stdout to keep the full audit."""
import json
from pathlib import Path
import runpy
import sys

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
EPS = 1e-10
PATHS = ('Brake', 'Delay', 'Hold', 'Recover', 'Surge')
SHAPES = np.array([[-.2, -.4, -.6, -.8, -1], [0, 0, 0, -.5, -1],
                   [-.5, -1, -1, -1, -1], [-.5, -1, -.5, 0, 0], [.5, 1, .5, 0, 0]])
RUNS = dict(main={}, means=dict(means=True), minus5=dict(dt=-5), plus5=dict(dt=5),
            spacing100=dict(spacing=100), tight=dict(limit=.1),
            peak05=dict(peak=.05), peak20=dict(peak=.20))


def log(kind, **values):
    print(kind, json.dumps(values, default=lambda x: x.tolist(), allow_nan=False))


def flags(gaps):
    a, b, c, d = gaps
    return b > a, d > c, b+c > a+d, b+d > a+c


def windows(depth, t, means=False, future=True):
    stop = t + 1 + 50*future
    if t < 149 or stop > len(depth):
        return None
    samples = depth[t-149:stop].reshape(-1, 5, 10)
    if np.isfinite(samples).all():
        return (np.mean if means else np.median)(samples, axis=2)


def cohort(calls, data, means=False, dt=0, spacing=50, limit=.5):
    rows = []
    for x, y, offset in q['PAIRS']:
        print('pair', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(limit))
        for caller, tag in ((x, y), (y, x)):
            pairs = [(a, b) if caller == x else (b, a) for a, b in links]
            directed = [(ctx['tick'](b)+dt, b.line, a, b) for a, b in pairs if a.role == 'A']
            last = -spacing
            for t, line, a, b in sorted(directed):
                w = windows(data[tag], t, means)
                if flags(a.gaps) != flags(b.gaps):
                    reason = 'flags'
                elif w is None:
                    reason = 'coverage'
                elif t-last < spacing:
                    reason = 'spacing'
                else:
                    np.testing.assert_array_equal(w[:3], windows(data[tag][:t+1], t, means, False))
                    rows.append(dict(id=line, caller=caller, A=a.line, tag=tag, t=t,
                                     start=str(b.start), end=str(b.end), flags=flags(b.gaps), w=w))
                    last = t
                    continue
                print('excluded', tag, a.line, line, t, reason, flags(a.gaps), flags(b.gaps))
    return rows


def groups(labels):
    return {k: np.flatnonzero(labels == k) for k in sorted(set(labels))}


def balanced(values, dates):
    return np.mean([values[i].mean(axis=0) for i in groups(dates).values()], axis=0)


def rotate(labels, tags, offsets):
    out = labels.copy()
    for i, shift in zip(tags.values(), offsets, strict=True):
        out[i] = np.roll(labels[i], shift, axis=0)
    return out


def forecast(history, peak):
    v = (history[:, -1]-history[:, 0])/4
    base = v[:, None, None]*np.arange(1, 6)
    delta = peak*np.sign(v)[:, None, None]*np.tile(SHAPES, (4, 1))
    return v, base, delta


def mae(pred, target):
    return np.abs(pred-target).mean(axis=-1)


def plant(base, delta, gate, dates):
    cue = base + delta*gate[:, :, None]
    bound = balanced(mae(cue, base), dates)
    for truth, expected in ((base, -bound), (cue, bound)):
        gain = balanced(mae(base, truth)-mae(cue, truth), dates)
        np.testing.assert_allclose(gain, expected, atol=EPS, rtol=0)
    log('planted', bound=bound)


def score(rows, peak, calls):
    w = np.stack([r['w'] for r in rows])
    tags = groups(np.array([r['tag'] for r in rows]))
    dates = np.array([r['tag'][:3] for r in rows])
    labels = np.array([r['flags'] for r in rows])
    gate = labels.repeat(5, axis=1)
    shifted = rotate(labels, tags, [1]*len(tags)).repeat(5, axis=1)
    v, base, delta = forecast(w[:, 2], peak)
    prev, old, change = forecast(w[:, 1], peak)
    motion = np.abs(v) < np.abs(prev)
    plant(base, delta, gate, dates)
    target = (w[:, 3]-w[:, 2, -1:])[:, None, :]
    earlier = (w[:, 2]-w[:, 1, -1:])[:, None, :]
    err = dict(base=mae(base, target), always=mae(base+delta, target),
               pre_base=mae(old, earlier))
    for name, select in dict(cue=gate, opposite=~gate, shifted=shifted,
                             motion=motion[:, None]).items():
        err[name] = np.where(select, err['always'], err['base'])
    err['pre_cue'] = np.where(gate, mae(old+change, earlier), err['pre_base'])
    for i, r in enumerate(rows):
        later = [m.line for m in calls[r['tag']] if r['t'] < 10*m.start <= r['t']+50]
        log('case', **r, later=later, v=v[i], prev=prev[i], motion=motion[i],
            shifted=shifted[i, ::5], baseline=base[i, 0], target=target[i, 0],
            errors={k: a[i] for k, a in err.items()})
    gains = {k: err['base']-err[k] for k in ('cue', 'always', 'opposite', 'shifted', 'motion')}
    gains['earlier'] = err['pre_base']-err['pre_cue']
    return dates, tags, labels, gains, err['base']


def rotations(labels, tags, dates, always):
    rng = np.random.default_rng(3353)
    maxima = []
    for rep in range(999):
        offsets = [rng.integers(len(i)) for i in tags.values()]
        rolled = rotate(labels, tags, offsets)
        gains = balanced(rolled.repeat(5, axis=1)*always, dates)
        maxima.append(gains.max())
        log('rotation', rep=rep, offsets=offsets, gains=gains, maximum=maxima[-1])
    return np.array(maxima)


def verdict(counts, gain, relative, controls, positives, fraction):
    counts = np.array(counts)
    if (sum(counts.sum(axis=1) >= 2) < 3 or min(counts.sum(axis=0)) < 10
            or sum(counts.min(axis=1) > 0) < 2):
        return 'insufficient'
    if gain <= max(0, controls['always'], controls['opposite'], controls['motion']) + EPS:
        return 'retire'
    if (relative >= .05-EPS and gain > max(controls['shifted'], controls['earlier'])+EPS
            and min(positives) > EPS and fraction <= .05+EPS):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('verified', {tag: (len(calls[tag]), len(data[tag])) for tag in calls})
    reruns = {}
    for name, options in RUNS.items():
        print('scenario', name)
        params = options.copy()
        peak = params.pop('peak', .10)
        rows = cohort(calls, data, **params)
        result = score(rows, peak, calls)
        ids = [r['id'] for r in rows]
        if name == 'main':
            original, nominal = ids, result
        else:
            reruns[name] = balanced(result[3]['cue'], result[0])
            log('membership', run=name, lost=sorted(set(original)-set(ids)),
                added=sorted(set(ids)-set(original)), gains=reruns[name])
    dates, tags, labels, gains, base = nominal
    maxima = rotations(labels, tags, dates, gains['always'])
    cue = gains['cue']
    omit = {}
    for key in [*groups(dates), *original]:
        keep = dates != key if isinstance(key, str) else np.array(original) != key
        omit[str(key)] = balanced(cue[keep], dates[keep])
    baseline = balanced(base, dates)[0]
    for j in range(20):
        def breakdown(indices):
            g = cue[indices, j]
            n = labels[indices, j//5].sum()
            return dict(classes=[len(g)-n, n], gain=g.mean(),
                        wtl=[sum(g > EPS), sum(abs(g) <= EPS), sum(g < -EPS)])

        daily = {k: breakdown(i) for k, i in groups(dates).items()}
        controls = {k: balanced(a[:, j], dates) for k, a in gains.items()}
        gain = controls.pop('cue')
        fraction = (1+sum(maxima >= gain-EPS))/1000
        equal = breakdown(slice(None))
        checks = [equal['gain'], *(d['gain'] for d in daily.values()),
                  *(a[j] for a in omit.values()), *(a[j] for a in reruns.values())]
        relative = gain/baseline if baseline else 0
        decision = verdict([d['classes'] for d in daily.values()], gain, relative,
                           controls, checks, fraction)
        log('summary', cycle=j+1, flag='OLME'[j//5], path=PATHS[j%5], baseline=baseline,
            gain=gain, relative=relative, controls=controls, dates=daily, equal=equal,
            tags={k: breakdown(i) for k, i in tags.items()}, rotation=fraction,
            deletions={k: a[j] for k, a in omit.items()},
            reruns={k: a[j] for k, a in reruns.items()}, verdict=decision)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
