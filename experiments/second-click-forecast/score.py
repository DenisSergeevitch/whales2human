"""Score the middle click at every T-2712 deadline. No network or raw data output."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

SOURCE = Path(__file__).resolve().parents[1] / 'shared-tempo-audit' / 'field.py'
if sha256(SOURCE.read_bytes()).hexdigest() != '2fcfc70f362ac79f4e83a015c0fa4e9fee5834455fca724be5344268a523160c':
    raise ValueError('Use the T-2712 revision in plan.md')
spec = importlib.util.spec_from_file_location('field', SOURCE)
field = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = field
spec.loader.exec_module(field)


def curve(call):
    a, b = call.gaps[:2]
    return float((b-a)/(a+b))


def inputs(q, shift=0):
    s = q.cue.start
    times = [t for t in q.cue.marks if t < s+1]
    return q.history + q.motion[shift] + (curve(q.prior), q.cue.pace(), abs(curve(q.cue)),
                                          len(times), times[-1]-s)


def records(csv, folder, transform=None):
    tags = field.read(csv)
    if transform is not None:
        transform(tags)
    limits, segments = field.intervals()
    bad = field.disputed(tags)
    tally = Counter()
    issues, targets, moved, labels = [], [], [], []
    for tag in field.TAGS:
        calls = tags[tag]
        block = field.issue(calls, field.sensor(folder, tag), *limits[tag], tally)
        eligible = field.outcomes(block, calls, bad, segments[tag], tally)
        clean = {case.x.cue.line: case.target.line for case in eligible if case.clean}
        for q in block:
            d = q.cue.start + 1
            t = next((c for c in calls if c.focal == '1.0' and d <= c.start <= d+10), None)
            good = q.cue.line in clean
            if good:
                assert t.line == clean[q.cue.line]
            labels.append([int(t is not None), int(good),
                           int(curve(t) > 0) if t and len(t.gaps) >= 2 else -1])
            moved.append(any(l <= d+12 and r > d-12.5 for l, r in segments[tag]))
            issues.append(q)
            targets.append(t.line if t else 0)
    assert len(set(targets)-{0}) == sum(bool(t) for t in targets)
    print('CSV, selected rows', sum(map(len, tags.values())), sum(len(tags[t]) for t in field.TAGS))
    print('gates', sorted(tally.items()))
    print('issues, blocks, dates', len(issues), len({q.cue.block for q in issues}),
          len({q.tag for q in issues}))
    print('R U L (missing opening=-1)', sorted(Counter(map(tuple, labels)).items()))
    return tags, issues, targets, np.array(moved), np.array(labels)


def fit(train, y, test):
    if not len(y):
        return np.zeros(len(test)), 0.
    mean, sd = train.mean(0), train.std(0)
    sd[sd < 1e-10] = 1
    x = np.column_stack((np.ones(len(y)), (train-mean)/sd))
    w = np.zeros(x.shape[1])
    penalty = np.full_like(w, 10.)
    penalty[0] = .1
    for _ in range(60):
        p = expit(x @ w)
        grad = x.T @ (p-y) + penalty*w
        if abs(grad).max() < 1e-9:
            break
        hessian = (x.T * (p*(1-p))) @ x + np.diag(penalty)
        w -= np.linalg.solve(hessian, grad)
    else:
        raise ArithmeticError('fit did not converge')
    return (test-mean)/sd @ w[1:] + w[0], w[-1]


def masks(y):
    return np.column_stack((np.ones(len(y), bool), y[:, 0] == 1, y[:, 1] == 1))


def predict(x, y, g, stages=(0, 1, 2)):
    at_risk = masks(y)
    logits = np.zeros(y.shape, float)
    slopes = []
    for group in np.unique(g):
        test = g == group
        for j in stages:
            train = ~test & at_risk[:, j]
            logits[test, j], slope = fit(x[train], y[train, j], x[test])
            if j == 2:
                slopes.append(slope)
    return logits, np.array(slopes)


def loss(logits, y):
    return np.where(masks(y), np.logaddexp(0, (1-2*y)*logits)/np.log(2), 0.)


def average(v, g):
    return np.mean([v[g == k].mean(axis=0) for k in np.unique(g)], axis=0)


def show(label, v):
    print(label, ' '.join(f'{a:+.8f}' for a in np.append(v, np.sum(v))))


def compare(x, z, y, g, label=''):
    base, _ = predict(x, y, g)
    full, slopes = predict(np.column_stack((x, z)), y, g)
    gain = loss(base, y)-loss(full, y)
    if label:
        show(f'{label} {len(g)} {len(set(g))}', average(gain, g))
    return gain, base, full, slopes


def bounds(base, full, y, g, gain):
    # Independent binary completions make both endpoints attainable for fixed forecasts.
    unresolved = (y[:, 0] == 1) & (y[:, 1] == 0)
    possible = []
    for sign in (1, -1):
        delta = np.logaddexp(0, sign*base[:, 2])-np.logaddexp(0, sign*full[:, 2])
        possible.append(gain[:, 0]+gain[:, 2]+unresolved*delta/np.log(2))
    print('fixed R+L, all completions', unresolved.sum(),
          *(f'{average(fn(possible, axis=0), g):+.8f}' for fn in (np.min, np.max)))


def rotate(issues, x, y, g, z, base, observed):
    blocks = defaultdict(list)
    for i, q in enumerate(issues):
        blocks[q.cue.block].append(i)
    order = [blocks[k] for k in sorted(blocks)]
    movable = sum(len(i) for i in order if np.ptp(z[i]))
    rng = np.random.default_rng(251225)
    dist = []
    for _ in range(199):
        trial = z.copy()
        for i in order:
            trial[i] = np.roll(z[i], rng.integers(len(i)))
        full, _ = predict(np.column_stack((x, trial)), y, g)
        dist.append(average(loss(base, y)-loss(full, y), g).sum())
    print('rotations movable, median, p95, >= actual /199', movable,
          *(f'{v:+.8f}' for v in np.quantile(dist, [.5, .95])), sum(v >= observed for v in dist))

def instrument(x, z, y, g, other):
    rng = np.random.default_rng(251226)
    plus = np.column_stack((x, z))
    print('fixed-design L only: a, all hits/errors, without 061b hits/errors, of 200')
    for a in (0., .10, .25, .50):
        hits, errors = [0, 0], [0, 0]
        for _ in range(200):
            draw = y.copy()
            draw[:, 2] = rng.random(len(g)) < .5+a*z
            for k, keep in enumerate((np.ones(len(g), bool), other)):
                dy, dg = draw[keep], g[keep]
                try:
                    base, _ = predict(x[keep], dy, dg, (2,))
                    full, slopes = predict(plus[keep], dy, dg, (2,))
                except ArithmeticError:
                    errors[k] += 1
                    continue
                gain = average(loss(base, dy)-loss(full, dy), dg)[2]
                hits[k] += int(gain >= .01 and (slopes > 0).mean() > .5)
        print(a, hits[0], errors[0], hits[1], errors[1])


def run(csv, folder):
    tags, qs, targets, moved, y = records(csv, folder)
    dates = np.array([q.tag for q in qs])
    splits = [field.grouping(tags, flag) for flag in (False, True)]
    g, idn = [np.array([split[d] for d in dates]) for split in splits]
    x = np.array([inputs(q) for q in qs])
    c = np.array([curve(q.cue) for q in qs])
    z = np.sign(c)
    print('A -/0/+ counts', *(int(sum(z == v)) for v in (-1, 0, 1)))
    print('comparison N groups R U L total in bits per issue')
    gain, base, full, slopes = compare(x, z, y, g, 'primary')
    observed = average(gain, g).sum()
    for name, logits in [('baseline', base), ('order', full)]:
        prod = expit(logits)
        r, u, l = prod.T
        joint = np.column_stack((1-r, r*(1-u), r*u*(1-l), r*u*l))
        assert np.allclose(joint.sum(1), 1)
        which = y[:, 0]+y[:, 1]*(1+y[:, 2])
        assert np.allclose(loss(logits, y).sum(1), -np.log2(joint[np.arange(len(y)), which]))
        show(name, average(loss(logits, y), g))
        for j, keep in enumerate(masks(y).T):
            print(name, 'conditional', 'RUL'[j], keep.sum(), len(set(g[keep])),
                  f'{average(loss(logits, y)[keep, j], g[keep]):.8f}')
    print('L slope positives', sum(slopes > 0), 'of', len(slopes))
    print('group N R U L total, then delete and refit')
    for k, slope in zip(np.unique(g), slopes):
        idx = g == k
        show(str(k)+' '+str(idx.sum()), gain[idx].mean(0))
        keep = ~idx
        deletion = compare(x[keep], z[keep], y[keep], g[keep])[0]
        print(k, 'slope and omission', f'{slope:+.5f}', f'{average(deletion, g[keep]).sum():+.8f}')
    print('tag issues starts clean R U L total')
    for k in field.TAGS:
        idx = dates == k
        if idx.any():
            show(f'{k} {idx.sum()} {y[idx,0].sum()} {y[idx,1].sum()}', gain[idx].mean(0))
        else:
            print(k, 0)
    for i in (gain.sum(1).argmin(), gain.sum(1).argmax(), abs(gain.sum(1)).argmax()):
        show(f'case cue {qs[i].cue.line} target {targets[i]}', gain[i])
    bounds(base, full, y, g, gain)
    compare(x, z, y, idn, 'wearer')
    for j in (1, 2):
        compare(np.array([inputs(q, j) for q in qs]), z, y, g, 'shift'+str(field.SHIFTS[j]))
    other = dates != '061b'
    for name, keep in [('without061b', other), ('stable', ~moved)]:
        compare(x[keep], z[keep], y[keep], g[keep], name)
    broad = y.copy()
    broad[:, 1] = y[:, 2] >= 0
    compare(x, z, broad, g, 'any-opening')
    compare(x, c, y, g, 'continuous')
    sharp = np.array([abs(q.cue.gaps[1]-q.cue.gaps[0]) > Decimal('.002') for q in qs])
    compare(x, z*sharp, y, g, 'deadband')
    compare(np.delete(x, [5, 6, 7], axis=1), z, y, g, 'acoustic')
    keep = np.array([q.stale is not None for q in qs])
    stale = np.sign([curve(q.stale) for q in qs if q.stale is not None])
    for name, cue in [('fresh', z[keep]), ('stale', stale)]:
        compare(x[keep], cue, y[keep], g[keep], name)
    rotate(qs, x, y, g, z, base, observed)
    instrument(x, z, y, g, other)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('s06', type=Path)
    args = parser.parse_args()
    run(args.s19a, args.s06)
