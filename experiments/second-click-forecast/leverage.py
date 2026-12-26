"""Post-score checks of how the common features affect a directional contrast."""
from csv import DictReader
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, permutations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import average, compare, curve, field, fit, inputs, loss, masks, records, show


def collapse(c):
    if not c.complete:
        return c
    gaps = tuple(v for v in c.gaps if v >= Decimal('.001'))
    times = tuple(accumulate(map(float, gaps), initial=c.start))
    return replace(c, gaps=gaps, marks=times)


def link(csv, s01):
    if sha256(s01.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError('Use the pinned dialogue release')
    with csv.open(encoding='utf-8-sig', newline='') as f:
        rows = list(enumerate(DictReader(f), 2))

    def key(v):
        return v['REC'], Decimal(v['TsTo'])

    ref = key(dict(rows)[3462])
    assert sum(key(v) == ref for _, v in rows) == 1
    with s01.open(encoding='utf-8-sig', newline='') as f:
        (line, row), = [(i, r) for i, r in enumerate(DictReader(f), 2) if key(r) == ref]
    print('S01 exact match line', line)
    return tuple(Decimal(row['ICI'+str(i)]) for i in range(1, int(row['nClicks'])))


def effects(x, z, y, g, i):
    gain, base, full, _ = compare(x, z, y, g)
    direct, slopes, clipped = (np.zeros_like(base) for _ in range(3))
    for group in np.unique(g):
        test = g == group
        for j, mask in enumerate(masks(y).T):
            train = ~test & mask
            a, b, label = x[train], x[test], y[train, j]
            model = np.column_stack((a, z[train]))
            _, slope = fit(model, label, np.column_stack((b, z[test])))
            # Check the algebraic sign flip against a fresh held-out prediction.
            mirrored, _ = fit(model, label, np.column_stack((b, -z[test])))
            sd = z[train].std()
            beta = slope / (sd if sd >= 1e-10 else 1.)
            direct[test, j] = beta*(z[test]-z[train].mean())
            assert np.allclose(full[test, j]-2*beta*z[test], mirrored, atol=1e-10, rtol=0)
            slopes[test, j] = beta
            bounded = np.clip(b, a.min(0), a.max(0))
            c0, _ = fit(a, label, bounded)
            c1, _ = fit(model, label, np.column_stack((bounded, z[test])))
            def bits(value):
                return np.logaddexp(0, (1-2*y[test, j])*value)/np.log(2)
            clipped[test, j] = (bits(c0)-bits(c1))*mask[test]
    # Reversal: logit minus twice the raw slope times the observed sign.
    neutral = full-direct
    reverse = full-2*z[:, None]*slopes
    limit = 2*abs(slopes)/np.log(2)
    identity = loss(base, y)-loss(neutral, y)
    term = loss(neutral, y)-loss(full, y)
    flip = loss(reverse, y)-loss(full, y)
    assert np.allclose(gain, identity+term)
    assert (abs(flip) <= limit+1e-12).all()
    for name, v in [('joint', gain), ('shared refit', identity), ('order term', term),
                    ('observed over mirror', flip), ('mirror limit', limit*masks(y)),
                    ('clip baseline inputs', clipped)]:
        show('3462 '+name, v[i])
        show('mean '+name, average(v, g))
    for name, logits in [('baseline', base), ('mean order', neutral), ('observed', full), ('mirror', reverse)]:
        print('3462', name, 'realized stage probabilities', *(f'{p:.7f}' for p in 2**-loss(logits, y)[i]))


def vary(x, z, y, g, i, new):
    values = []
    for bits in range(16):
        alt = x.copy()
        cols = [9+j for j in range(4) if bits & (1 << j)]
        alt[i, cols] = new[cols]
        score = compare(alt, z, y, g)[0]
        values.append(average(score, g).sum())
        print('replace mask', f'{bits:04b}', f'{values[-1]:+.9f}', 'case', f'{score[i].sum():+.9f}')
    gains = np.zeros(4)
    for order in permutations(range(4)):
        prev = 0
        for j in order:
            nxt = prev | (1 << j)
            gains[j] += (values[nxt]-values[prev])/24
            prev = nxt
    assert np.isclose(gains.sum(), values[15]-values[0])
    print('allocation log pace, |c|, count, span', *(f'{v:+.9f}' for v in gains))


def run(root):
    csv = root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv'
    s06 = root/'S06'
    for mode in ('original', '3462', 'all'):
        def transform(tags):
            changed = 0
            for calls in tags.values():
                for k, call in enumerate(calls):
                    if mode == 'all' or str(call.line) == mode:
                        calls[k] = collapse(call)
                        changed += call != calls[k]
            print(mode, 'changed complete rows', changed)
        tags, q, t, _, y = records(csv, s06, transform)
        split = field.grouping(tags)
        g = np.array([split[r.tag] for r in q])
        x = np.array([inputs(r) for r in q])
        z = np.sign([curve(r.cue) for r in q])
        pairs = {r.cue.line: v for r, v in zip(q, t)}
        if mode == 'original':
            original = pairs
            i = next(j for j, r in enumerate(q) if r.cue.line == 3462)
            a = collapse(q[i].cue)
            assert a.gaps == link(csv, root/'S01'/'sperm-whale-dialogues.csv')
            assert z[i] == np.sign(curve(a)) == -1
            effects(x, z, y, g, i)
            vary(x, z, y, g, i, np.array(inputs(replace(q[i], cue=a))))
        else:
            common = pairs.keys() & original.keys()
            print(mode, 'lost, added, retargeted', len(original)-len(common), len(pairs)-len(common),
                  sum(pairs[k] != original[k] for k in common))
            compare(x, z, y, g, mode)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
