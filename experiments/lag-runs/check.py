"""Recount the primary audit via T-3816's independent clock coordinates."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise, product
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
reference = runpy.run_path(str(HERE.parent / 'lag-parity' / 'check.py'))
audit = runpy.run_path(str(HERE / 'run.py'))


def reorder(ix, labels, lags):
    # Recursively peel the final run. The seventh (masked) value stays outside.
    if not ix:
        yield ()
        return
    start = len(ix)-1
    while (start and labels[start] and labels[start] == labels[start-1]
           and ix[start] == ix[start-1]+1):
        start -= 1
    tail = lags[start:]
    for earlier in reorder(ix[:start], labels[:start], lags[:start]):
        yield earlier + tail
        if len(tail) > 1:
            yield earlier + tail[::-1]


def synthetic():
    for labels, steps in product(('aabbcc', 'aaaaaa', 'ababab', ('',)*6),
                                 product((1, 2), repeat=5)):
        ix = (0, *np.cumsum(steps))
        a = tuple(range(6))
        assert Counter(reorder(ix, labels, a)) == Counter(audit['histories'](a, labels, steps))
    print('128 synthetic role and skip patterns agree')


def verify(root):
    fields, rows = reference['load'](root/'s.csv', audit['model']['HASHES']['s.csv'])
    _, links = reference['load'](root/'pairs.csv', audit['model']['HASHES']['pairs.csv'])
    rows = {i: dict(zip(fields, r)) for i, r in enumerate(rows, 2)}
    def key(i, j):
        return tuple(rows[k][f] for k in (i, j) for f in ('Tag', 'REC', 'Bout'))
    current = {(side, w.pair): (w, names) for side, w, names in audit['cases'](root)}
    forward, reverse = [{pair for direction, pair in current if direction == side}
                        for side in (0, 1)]
    print('shared targets', len(forward & reverse), 'forward only', len(forward - reverse),
          'reverse only', len(reverse - forward))
    for side in (0, 1):
        # Resolve historical labels by clock values, without backtracking steps.
        lookup = defaultdict(set)
        for tab, _, a, _, b, *_ in links:
            if tab == 'S19A':
                i, j = (int(b), int(a)) if side else (int(a), int(b))
                t, u = Decimal(rows[i]['TsTo']), Decimal(rows[j]['TsTo'])
                lookup[key(i, j), t, u-t].add(rows[i]['Whale'])
        daily = defaultdict(list)
        count = 0
        for day, pair, ix, t, y in reference['recount'](root, side):
            group = key(pair[side], pair[1-side])
            labels = []
            for clock, lag in zip(t[:-1], y[:-1]):
                candidates = lookup[group, clock, lag]
                assert len(candidates) == 1
                labels.append(next(iter(candidates)))
            w, names = current.pop((side, pair))
            assert names == labels and audit['model']['DATES'][day] == w.day
            assert tuple(b-a for a, b in pairwise(ix)) == w.steps
            assert tuple(float(b-a) for a, b in pairwise(t)) == w.elapsed
            assert tuple(v*1000 for v in y) == w.lag
            orbit, values = audit['evaluate'](w, names, w.lag)
            histories = list(reorder(ix[:-1], labels, y[:-1]))
            assert histories == [tuple(Decimal(v.numerator)/v.denominator/1000 for v in sample)
                                 for sample in orbit]
            sequences = [past + y[-1:] for past in histories + [y[:-1][::-1]]]
            # Altering the target lag cannot affect any prefix density.
            original = [sample + w.lag[-1:] for sample in orbit]
            shifted = [sample + (w.lag[-1]+13,) for sample in orbit]
            np.testing.assert_array_equal(audit['scores'](w, original)[0],
                                          audit['scores'](w, shifted)[0])
            result = []
            for sequence in sequences:
                past = reference['joint'](ix[:-1], t[:-1], sequence[:-1])
                full = reference['joint'](ix, t, sequence)
                result.append((full-past)[3:5])
            np.testing.assert_allclose(values, result, atol=1e-8, rtol=0)
            gain = np.subtract(*np.array(result).T)
            np.testing.assert_allclose(values[:, 0]-values[:, 1], gain, atol=1e-8, rtol=0)
            daily[day].append([gain[0], gain[:-1].mean(), gain[-1]])
            count += len(result)
        means = np.mean([np.mean(v, axis=0) for v in daily.values()], axis=0)
        print(('forward', 'reverse')[side], sum(map(len, daily.values())), 'targets,',
              count, 'scores compared, gains', *(f'{x:+.7f}' for x in means))
    assert not current
    print('primary roles, multiplicities, scores and gains agree within 1e-8')


if __name__ == '__main__':
    synthetic()
    verify(Path(sys.argv[1]))
