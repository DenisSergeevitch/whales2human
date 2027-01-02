"""When can the exact type shuffle also hold every coda's duration fixed?"""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, pairwise, product
from math import log, prod
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

PARENT = Path(__file__).resolve().parents[1] / 'coherent-dialogues'
if sha256((PARENT / 'events.py').read_bytes()).hexdigest() != (
        '6b105ee7fc461eae25851082ac20fd35fe708c3fe4563aed76d9f3e61b80d03a'):
    raise ValueError('Need events.py from #5615 (see README)')
sys.path.insert(0, str(PARENT))
import events as ev

BLOCKS = '106 114 119 061 078 085 090+091 097+100 115 133+134'.split()
CUTOFF = -log(.95)


def classifier(train):
    """Fit as in #5615. Keep the logits as functions of the raw features."""
    data = [r for r in train if r['Clan'] == 'EC1' and r['CodaType'] in ev.TYPES]
    x = np.array([ev.features(r) for r in data])
    y = np.array([ev.TYPES.index(r['CodaType']) for r in data])
    mean, sd = x.mean(0), x.std(0)
    design = np.column_stack(((x - mean) / sd, np.ones(len(x))))
    w = 1 / (4 * np.bincount(y)[y])
    target = np.arange(len(y)), y

    def objective(flat):
        beta = flat.reshape(6, 4)
        lp = log_softmax(design @ beta, axis=1)
        residual = np.exp(lp)
        residual[target] -= 1
        reg = beta / len(y)
        reg[-1] = 0
        value = -w @ lp[target] + (reg * beta).sum() / 2
        return value, (design.T @ (residual * w[:, None]) + reg).ravel()

    result = minimize(objective, np.zeros(24), method='L-BFGS-B', jac=True,
                      options=dict(gtol=1e-4, ftol=64 * np.finfo(float).eps,
                                   maxls=50, maxiter=2000))
    if not result.success:
        raise ArithmeticError(result.message)
    beta = result.x.reshape(6, 4)
    slopes = beta[:-1] / sd[:, None]
    return x.min(0), x.max(0), slopes, beta[-1] - mean @ slopes


def support(model, profile, k):
    """Return signed margin and a certificate ('yes', 'no', or 'open')."""
    lo, hi, slopes, intercept = model
    low, high = lo[:4], hi[:4]
    fixed = intercept + profile[4] * slopes[4]

    def f(q):
        lp = log_softmax(fixed + q @ slopes[:4])
        return -lp[k], slopes[:4] @ np.exp(lp) - slopes[:4, k]

    # A convex function lies above its tangent everywhere, including on
    # this slice of the box. A local solver's failure alone proves nothing.
    fit = minimize(f, profile[:4], method='SLSQP', jac=True,
                   bounds=list(zip(low, high)),
                   constraints=dict(type='eq', fun=lambda q: q.sum() - 1,
                                    jac=lambda q: np.ones(4)),
                   options=dict(ftol=1e-13, maxiter=300))
    q = np.clip(fit.x, low, high)
    for i in range(4):
        q[i] = np.clip(q[i] + 1 - q.sum(), low[i], high[i])
    if not np.all(np.isfinite(q)) or abs(q.sum() - 1) > 1e-10:
        return 'open', 0.
    value, grad = f(q)
    if value <= CUTOFF:
        return 'yes', CUTOFF - value
    vertex = low.copy()
    for i in np.argsort(grad):
        vertex[i] += min(1 - vertex.sum(), high[i] - low[i])
    lower = value + grad @ (vertex - q)
    if lower > CUTOFF + 1e-9:
        return 'no', CUTOFF - lower
    return 'open', 0.


def orders(word):
    """Enumerate a string by its remaining multiset of directed edges."""
    edges = Counter(pairwise(word))
    def visit(prefix):
        if len(prefix) == len(word):
            yield prefix
        for k in range(4):
            edge = prefix[-1], k
            if edges[edge]:
                edges[edge] -= 1
                yield from visit(prefix + (k,))
                edges[edge] += 1
    return list(visit(word[:1]))


def streams(calls, cut):
    series = defaultdict(list)
    piece = 0
    last = None
    for c in calls:
        if (last is None or c.file != last.file or c.bout != last.bout
                or c.t - last.t > 20):
            piece += 1
        last = c
        if c.bout:
            series[piece, c.role].append(c)
    for seq in series.values():
        for keep, group in groupby(seq, lambda c: c.kind < 4 and c.line not in cut):
            if keep:
                rows = list(group)
                word = tuple(c.kind for c in rows)
                if len(set(word)) > 1:
                    paths = orders(word)
                    if len(paths) > 1:
                        yield rows, paths


def assign(word, donors):
    """Augment positions one at a time. A shape can serve at most once."""
    takes = {}
    def visit(i, seen):
        for j in donors[i, word[i]]:
            if j not in seen:
                seen.add(j)
                if j not in takes or visit(takes[j], seen):
                    takes[j] = i
                    return True
        return False
    return all(visit(i, set()) for i in range(len(word)))


def restrict(options, profiles, model):
    lo, hi, slopes, intercept = model
    tests = {}
    kept = defaultdict(list)
    for rows, paths in options:
        x = np.array([profiles[c.line] for c in rows])
        if (x < lo).any() or (x > hi).any():
            raise ArithmeticError('outside training box')
        types = np.array([c.kind for c in rows])
        donors, absent, uncertain = {}, set(), set()
        for i, possible in enumerate(zip(*paths)):
            # donor j contributes only its normalized gaps, at duration i
            logits = x[:, :4] @ slopes[:4] + x[i, 4] * slopes[4] + intercept
            lp = log_softmax(logits, axis=1)
            for k in sorted(set(possible)):
                donors[i, k] = np.flatnonzero((types == k) & (lp[:, k] >= -CUTOFF))
                if k == rows[i].kind:
                    if i not in donors[i, k]:
                        raise ArithmeticError('failed identity assignment')
                    continue
                status, margin = support(model, x[i], k)
                if len(donors[i, k]):
                    if status == 'no':
                        raise ArithmeticError('inconsistent certificate')
                    status = 'yes'
                tests[rows[i].line, k] = (status, margin)
                if status == 'no':
                    absent.add((i, k))
                if status == 'open':
                    uncertain.add((i, k))
        broad = [w for w in paths if absent.isdisjoint(enumerate(w))]
        sure = [w for w in broad if uncertain.isdisjoint(enumerate(w))]
        shapes = [w for w in paths if assign(w, donors)]
        assert set(shapes) <= set(sure) <= set(broad)
        for key, group in [('any', broad), ('witness', sure), ('donors', shapes)]:
            kept[key].append((rows, group))
    return tests, kept


def movable(options):
    return {c.line for rows, paths in options for c, column in zip(rows, zip(*paths))
            if len(set(column)) > 1}


def histogram(options, pairs):
    # Count connected strings jointly. Unconnected components add scores.
    changes = movable(options)
    origin = {c.line: i for i, (rows, _) in enumerate(options) for c in rows if c.line in changes}
    graph = defaultdict(set)
    edges = defaultdict(list)
    offset = 0
    for a, b, _ in pairs:
        left, right = origin.get(a.line), origin.get(b.line)
        if left is None and right is None:
            offset += a.kind == b.kind
            continue
        if left is not None and right is not None:
            graph[left].add(right)
            graph[right].add(left)
        edges[left if left is not None else right].append((a, b))
    total = Counter({offset: 1})
    pending = set(range(len(options)))
    while pending:
        group, todo = set(), {pending.pop()}
        while todo:
            i = todo.pop()
            group.add(i)
            todo.update(graph[i] - group)
        pending.difference_update(group)
        component = [options[i] for i in group]
        cases = [pair for i in group for pair in edges[i]]
        hist = Counter()
        for words in product(*(paths for _, paths in component)):
            value = {c.line: k for (rows, _), word in zip(component, words)
                     for c, k in zip(rows, word)}
            hist[sum(value.get(a.line, a.kind) == value.get(b.line, b.kind)
                     for a, b in cases)] += 1
        combined = Counter()
        for k, v in total.items():
            for h, w in hist.items():
                combined[k + h] += v * w
        total = combined
    assert total.total() == prod(len(p) for _, p in options)
    return total


def report(name, options, pairs):
    moved = movable(options)
    affected = sum(bool({a.line, b.line} & moved) for a, b, _ in pairs)
    hist = histogram(options, pairs)
    observed = sum(a.kind == b.kind for a, b, _ in pairs)
    mean = sum(k * n for k, n in hist.items()) / hist.total()
    tail = sum(n for k, n in hist.items() if k >= observed)
    print(f'{name}: pairs={len(pairs)} strings={sum(len(p)>1 for _, p in options)} '
          f'move={len(moved)} touch={affected} ways={hist.total()} '
          f'matches={observed} expected={mean:.6f} '
          f'range={min(hist)}..{max(hist)} upper={tail} ({tail/hist.total():.6f})')
    return len(moved), affected, hist.total(), tail, observed


def synthetic():
    opts = orders((0, 0, 1, 0))
    assert sorted(opts) == [(0, 0, 1, 0), (0, 1, 0, 0)]
    moved = (0, 1, 0, 0)
    candidates = {(0, 0): [0], (1, 1): [2], (2, 0): [1], (3, 0): [3]}
    assert assign(moved, candidates)
    candidates[2, 0] = [0]  # both positions require the very same donor
    assert not assign(moved, candidates)


def main(d, t, r):
    synthetic()
    dataset, catalogue, _ = ev.inputs(d, t, r)
    calls, primary, _, strict, bad = ev.panels(d, t, r)
    options = list(streams(calls, set()))
    parent = report('parent', options, primary)
    if (parent != (125, 107, 24190451712, 10103582336, 955)
            or (len(options), len(primary), len(strict)) != (13, 1095, 463)):
        raise ArithmeticError('parent mismatch')
    model = classifier(catalogue)
    profiles = {c.line: ev.features(dataset[c.line]) for c in calls if c.kind < 4}
    for label, pairs, choices in [('primary', primary, options),
                                   ('strict', strict, list(streams(calls, bad)))]:
        print(label)
        tests, kept = restrict(choices, profiles, model)
        counts = Counter(s for s, _ in tests.values())
        print('changed row/label tests:', dict(sorted(counts.items())))
        for status in sorted(counts):
            print(status, 'closest margin:', f'{min(abs(v) for s, v in tests.values() if s == status):.7f}')
            print('  first (line, target):',
                  [(i, ev.TYPES[k]) for (i, k), (s, _) in sorted(tests.items()) if status == s][:5])
        groups = {'parent': choices, 'any': kept['any'], 'donors': kept['donors']}
        if counts['open']:
            groups['witness'] = kept['witness']
        for name, variants in groups.items():
            report(name, variants, pairs)
        print('first line, day, rows, ways and movable rows by test')
        for i, (rows, _) in enumerate(choices):
            print(rows[0].line, rows[0].day, len(rows),
                  *(f'{key}={len(v[i][1])}/{len(movable([v[i]]))}' for key, v in groups.items()))
        if label == 'primary':
            for block in BLOCKS:
                days = block.split('+')
                for name, variants in groups.items():
                    report('omit ' + block + ' ' + name,
                           [x for x in variants if x[0][0].day not in days],
                           [p for p in pairs if p.b.day not in days])


if __name__ == '__main__':
    main(*sys.argv[1:])
