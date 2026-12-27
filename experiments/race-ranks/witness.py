"""Recount a fine-grid mixture using the independent reader and C's density."""

import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import VIEWS, choices, curves, train


def evaluate(group, n, inverse, order):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    answers = np.zeros(len(inverse))
    for t, rates, cumulative in group:
        w, c = pair = -np.expm1(-cumulative[-1])
        d = w+c-w*c
        answers += c*(1-w)/d
        if not w*c:
            continue
        quantiles = -np.log1p(-np.arange(1, n)[:, None]*pair/n)
        edges = [np.interp(b, h, t) for b, h in zip(quantiles.T, cumulative.T)]
        cuts = np.unique(np.concatenate([t]+edges))
        widths = np.diff(cuts)
        arguments = (cuts[:-1, None] + widths[:, None]*(nodes+1)/2).ravel()
        h, k = [np.interp(arguments, t, y) for y in cumulative.T]
        col = np.clip(np.floor(-np.expm1(-k)*n/c).astype(int), 0, n-1)
        threshold = -np.expm1(-h)*n/w
        density = np.exp(-k)*rates[np.searchsorted(t, arguments, side='left')-1, 1]
        contribution = w/d * density * (widths[:, None]*weights/2).ravel()
        for i, permutation in enumerate(inverse):
            # Given C's bin, which W bin is paired with it? What fraction
            # of that W interval has not yet returned by this C time?
            remaining = (1-threshold/n if permutation is None else
                         np.clip(permutation[col]+1-threshold, 0., 1.))
            answers[i] += (contribution*remaining).sum()
    return answers/len(group)


def main():
    payload = json.loads(Path(sys.argv[2]).read_text())
    n = payload['n']
    weights, picks = zip(*payload['mixture'])
    assert min(weights) >= 0 and abs(sum(weights)-1) < 1e-12
    for p in picks:
        assert p is None or sorted(p) == list(range(n))
    # Each permutation maps a uniform marginal onto a uniform marginal.
    inverse = [np.argsort(p) if p is not None else None for p in picks]
    print('bins', n, 'mixture weights', *(f'{x:.12f}' for x in weights))
    history, rows = choices(Path(sys.argv[1]))
    clocks = {tag: train(tag, history, rows) for tag in VIEWS}
    vertices, targets = [], []
    for cue in (True, False):
        selected = [r for r in rows if r[2] == cue and r[5] is not None]
        group = [curves(r[3], clocks[r[0]]) for r in selected]
        values = evaluate(group, n, inverse, 10)
        other = evaluate(group, n, inverse, 6)
        assert abs(values-other).max() < 1e-9
        vertices.append(values)
        total = sum(r[5] for r in selected)
        goal = total/len(group)
        targets.append(goal)
        print('component C fractions', *(f'{x:.12f}' for x in values))
        result = values @ weights
        print('observed %d/%d expected %.12f absolute fraction error %.3g' %
              (total, len(group), result*len(group), abs(result-goal)))
        assert abs(result-goal) <= 1e-6
    if len(weights) == 3:
        # Distance from the target to each infinite edge line in max norm.
        relative = (np.array(vertices).T-targets)
        signs = []
        for a, b in zip(relative, np.roll(relative, -1, axis=0)):
            signs.append((a[0]*b[1]-a[1]*b[0]) / abs(a-b).sum())
        assert min(signs) > 0 or max(signs) < 0
        print('distance to nearest edge %.10f' % min(map(abs, signs)))


if __name__ == '__main__':
    main()
