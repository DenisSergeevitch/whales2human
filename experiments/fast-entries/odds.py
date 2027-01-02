"""Cross-fitted history baseline and a fixed 1.5x odds wager, early-plan.md."""

from collections import defaultdict
from itertools import product

import numpy as np
from scipy.special import expit


def history(x, y, train, test):
    z = x[train]
    target = y[train]
    mean = z.mean(axis=0)
    scale = np.where(np.ptp(z, axis=0) > 0, z.std(axis=0), np.inf)
    a = np.ones((len(z), z.shape[1]+1))
    a[:, 1:] = (z-mean)/scale
    penalty = np.eye(a.shape[1])*10
    penalty[0, 0] = 0
    beta = np.zeros(a.shape[1])
    for _ in range(50):
        p = expit(a @ beta)
        curvature = (a.T * (p*(1-p))) @ a + penalty
        change = np.linalg.solve(curvature, a.T @ (p-target) + penalty @ beta)
        beta -= change
        if max(abs(change)) < 1e-10:
            return expit(beta[0] + ((x[test]-mean)/scale) @ beta[1:])
    raise ArithmeticError('History model did not converge')


def rotations(rows, fast, y, gain, weights):
    # A shift reassigns only the binary cue, never the history or outcome.
    strata = defaultdict(list)
    for i, r in enumerate(rows):
        strata[r.piece, r.a.role].append(i)
    draws = np.zeros(4999)
    rng = np.random.default_rng(20270102)
    observed = weights @ (gain*fast)
    expected = 0.
    movable = mixed = hits = 0
    for key in sorted(strata):
        ix = strata[key]
        f = fast[ix]
        if not f.any():
            continue
        contribution = weights[ix]*gain[ix]
        expected += f.mean()*contribution.sum()
        if f.all():
            draws += contribution.sum()
            continue
        mixed += 1
        movable += f.sum()
        hits += y[ix][f].sum()
        by_offset = np.array([contribution @ np.roll(f, d) for d in range(len(ix))])
        draws += by_offset[rng.integers(len(ix), size=len(draws))]
    upper = 1 + np.count_nonzero(draws >= observed-1e-12)
    print(f'  mixed strata={mixed} movable fast={movable} hits={hits}',
          f'rotation mean={expected:+.7f} upper={upper}/5000')


def report(rows, y, fast, p, detail):
    groups = np.array([r.group for r in rows])
    names = sorted(set(groups))
    boosted = 1.5*p/(1+.5*p)
    loss = (y-p)**2
    gain = loss - (y-boosted)**2
    delta = gain*fast
    counts = {name: np.flatnonzero(groups == name) for name in names}
    weights = np.array([1/(len(names)*len(counts[g])) for g in groups])
    means = np.array([delta[i].mean() for i in counts.values()])
    keys = {(r.piece[0], r.b) for r in rows if r.b is not None}
    print(f'  {names[0][0]} n={len(y)} hits={y.sum()} unique B={len(keys)}',
          f'fast={fast.sum()} hits={y[fast].sum()} E={p[fast].sum():.3f}',
          f'Brier={weights @ loss:.7f}->{weights @ (loss-delta):.7f}',
          f'gain={means.mean():+.7f} pooled={delta.mean():+.7f}',
          'fast-only=' + (f'{gain[fast].mean():+.7f}' if fast.any() else 'NA'))
    if not detail:
        return
    print('  block/tag n hits fast hits Efast mean-gain fast-only')

    def line(label, i):
        j = i[fast[i]]
        print(' ', label, len(i), y[i].sum(), len(j), y[j].sum(), f'{p[j].sum():.3f}',
              f'{delta[i].mean():+.7f}', f'{gain[j].mean():+.7f}' if len(j) else 'NA')

    tags = np.array([r.piece[0][:6] for r in rows])
    for name, ix in counts.items():
        line(name, ix)
        for tag in sorted(set(tags[ix])):
            line('  '+tag, ix[tags[ix] == tag])
    print('  fixed predictions, drop one:', ' '.join(
        f'{g}:{means[np.arange(len(names)) != i].mean():+.7f}' for i, g in enumerate(names)))
    upper = sum(np.dot(means, signs) >= means.sum()-1e-12
                for signs in product((-1, 1), repeat=len(means)))
    print(f'  sign flips upper={upper}/{2**len(means)}')
    rotations(rows, fast, y, gain, weights)


def compare(title, rows, detail=False, extra=None):
    print(title)
    x = np.asarray([r.history + (extra[r.key] if extra else ()) for r in rows])
    y = np.array([int(r.b is not None) for r in rows])
    fast = np.array([r.fast for r in rows])
    group = np.array([r.group for r in rows])
    source = np.array([g.startswith('G') for g in group])
    p = np.empty(len(y))
    for name in sorted(set(group[source])):
        test = group == name
        p[test] = history(x, y, source & ~test, test)
    if not source.all():
        p[~source] = history(x, y, source, ~source)
    for test in (source, ~source):
        if test.any():
            report([r for r, keep in zip(rows, test) if keep], y[test], fast[test], p[test], detail)
    return p


def ceiling(rows, p):
    """What if the fixed increase was too large? Descriptive, not a held-out fit."""
    for prefix in ('G', 'M'):
        blocks = defaultdict(list)
        alternatives = defaultdict(list)
        for i, r in enumerate(rows):
            if r.group.startswith(prefix):
                blocks[r.group].append(i)
                if not r.fast:
                    alternatives[r.piece, r.a.role].append(r.a.clicks[3]-r.a.t)
        if not blocks:
            continue
        linear = quadratic = 0.
        support = hits = total = 0
        for indices in blocks.values():
            for i in indices:
                r = rows[i]
                if not r.fast:
                    continue
                total += 1
                y = int(r.b is not None)
                span = r.a.clicks[3]-r.a.t
                if any(abs(span-s) <= 50_000_000 for s in alternatives[r.piece, r.a.role]):
                    support += 1
                    hits += y
                d = 1.5*p[i]/(1+.5*p[i])-p[i]
                weight = 1/(len(blocks)*len(indices))
                linear += weight*2*d*(y-p[i])
                quadratic += weight*d*d
        f = np.clip(linear/(2*quadratic), 0, 1)
        print(f'{prefix} L={linear:+.9f} Q={quadratic:.9f} oracle fraction={f:.6f}',
              f'ceiling={f*(linear-f*quadratic):+.9f} span support={support}/{total} hits={hits}')
