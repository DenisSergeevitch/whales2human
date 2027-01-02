"""Independent support and mean check. Shares only parent events and fitted model."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise, product
from math import log, prod
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog
from scipy.special import softmax

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import ev, classifier


def check_shape(model, duration, k):
    """Three pairwise margins can certify probability below or above .95."""
    lo, hi, slopes, intercept = model
    rivals = np.array([j for j in range(4) if j != k])
    diff = slopes[:, k:k+1] - slopes[:, rivals]
    bias = intercept[k] - intercept[rivals] + duration * diff[4]
    # Maximize the worst of the three margins on the box/simplex.
    fit = linprog([0, 0, 0, 0, -1], A_ub=np.c_[-diff[:4].T, np.ones(3)], b_ub=bias,
                  A_eq=[[1, 1, 1, 1, 0]], b_eq=[1],
                  bounds=list(zip(lo[:4], hi[:4])) + [(None, None)])
    assert fit.success
    q = fit.x[:4]
    assert (lo[:4] - 1e-10 <= q).all() and (q <= hi[:4] + 1e-10).all()
    assert abs(q.sum() - 1) <= 1e-10
    lower = min(q @ diff[:4] + bias)
    if lower > log(57) + 1e-8:
        return True, lower  # each rival at most 1/57 of target
    # Weighted average dominates the worst margin at every profile.
    mixture = np.maximum(-fit.ineqlin.marginals, 0)
    mixture /= mixture.sum()
    gradient = diff[:4] @ mixture
    # Subtract a multiple of sum(q)-1. Any multiple is a valid box bound.
    upper = min(bias @ mixture + shift
                + np.maximum(lo[:4] * (gradient - shift),
                             hi[:4] * (gradient - shift)).sum() for shift in gradient)
    assert upper < log(19) - 1e-8, 'margin test unresolved'
    return False, upper


def variable(calls, cut):
    """Enumerate binary placements and filter full words, without a walk."""
    runs = []
    active = {}
    previous = None
    for c in calls:
        if (not previous or c.file != previous.file or c.bout != previous.bout
                or not c.bout or c.t - previous.t > 20):
            active.clear()
        previous = c
        if not c.bout or c.kind == 4 or c.line in cut:
            active.pop(c.role, None)
            continue
        if c.role not in active:
            active[c.role] = []
            runs.append(active[c.role])
        active[c.role].append(c)
    for run in runs:
        seq = tuple(c.kind for c in run)
        kinds = set(seq)
        if len(kinds) < 2:
            continue
        def place(left, prefix):
            if not left:
                yield prefix
                return
            k = min(left)
            for idx in combinations((j for j,v in enumerate(prefix) if v < 0), seq.count(k)):
                yield from place(left - {k}, tuple(k if j in idx else old
                                                   for j, old in enumerate(prefix)))
        candidates = place(kinds, (-1,) * len(seq))
        original = Counter(pairwise(seq))
        options = [x for x in candidates if x[0] == seq[0] and Counter(pairwise(x)) == original]
        if len(options) > 1:
            yield run, options


def recount(calls, cut, pairs, rows, model):
    summaries = {key: [] for key in ('parent', 'any', 'donors')}
    counts = Counter()
    _, _, slopes, b = model
    for run, options in variable(calls, cut):
        x = np.array([ev.features(rows[c.line]) for c in run])
        kinds = np.array([c.kind for c in run])
        forbidden = set()
        for i, column in enumerate(zip(*options)):
            for k in set(column) - {kinds[i]}:
                yes, bound = check_shape(model, x[i, 4], k)
                if not yes:
                    forbidden.add((i, k))
                counts[ev.TYPES[kinds[i]], ev.TYPES[k], yes] += 1
                if run[i].line in (779, 2970):
                    print(run[i].line, ev.TYPES[kinds[i]], 'to', ev.TYPES[k],
                          'min margin', '>=' if yes else '<=', f'{bound:.6f}')
        lp = softmax(x[None, :, :4] @ slopes[:4] + x[:, None, 4:] * slopes[4] + b, axis=-1)
        ok = lp[:, np.arange(len(run)), kinds] >= .95
        shapes = []
        for word in options:
            cost = (~ok | (np.array(word)[:, None] != kinds)).astype(int)
            if cost[linear_sum_assignment(cost)].sum() == 0:
                shapes.append(word)
        feasible = [w for w in options if forbidden.isdisjoint(enumerate(w))]
        for key, group in zip(summaries, (options, feasible, shapes)):
            summaries[key].append((run, group))
    for (a, b, yes), count in sorted(counts.items()):
        print(a, 'to', b, 'supported' if yes else 'excluded', count)
    for key, groups in summaries.items():
        marginal = {}
        for run, group in groups:
            for c, column in zip(run, zip(*group)):
                marginal[c.line] = [Fraction(column.count(k), len(group)) for k in range(4)]
        def probabilities(c):
            return marginal.get(c.line, [int(c.kind == k) for k in range(4)])
        touched = {line for line, p in marginal.items() if max(p) < 1}
        stats = defaultdict(lambda: [0, 0, 0, Fraction(0)])
        for a, b, _ in pairs:
            assert a.role != b.role  # different strings, independent draws
            s = stats[a.day]
            s[0] += 1
            s[1] += bool(touched & {a.line, b.line})
            s[2] += int(a.kind == b.kind)
            s[3] += sum(x * y for x, y in zip(probabilities(a), probabilities(b)))
        print(key, 'ways', prod(len(g) for _, g in groups), 'move', len(touched))
        for day, s in sorted(stats.items()):
            print(' ', day, *s[:3], f'{float(s[3]):.6f}')
        print('  pairs touched matches expectation', *map(sum, zip(*stats.values())))
        # Additional direct tail verification after scoring, small donor space only.
        if key == 'donors':
            original = sum(a.kind == b.kind for a, b, _ in pairs)
            upper = 0
            for paths in product(*(g for _, g in groups)):
                current = {c.line: k for (run, _), path in zip(groups, paths)
                           for c, k in zip(run, path)}
                upper += sum(current.get(a.line, a.kind) == current.get(b.line, b.kind)
                             for a, b, _ in pairs) >= original
            print('  upper', upper)


if __name__ == '__main__':
    rows, train, _ = ev.inputs(*sys.argv[1:])
    model = classifier(train)
    calls, pairs, _, strict, bad = ev.panels(*sys.argv[1:])
    recount(calls, set(), pairs, rows, model)
    recount(calls, bad, strict, rows, model)
