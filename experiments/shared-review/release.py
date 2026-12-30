"""One released answer, an independent coin and a second score."""
from fractions import Fraction as Q
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boundary
import info
import review


CAP = Q(1, 5)


def vote(tab, energy):
    """Counts of second scores by raw first decision."""
    if energy:
        return tab[:3].sum(axis=0).ravel(), tab[3:].sum(axis=0).ravel()
    return tab[:, :3].sum(axis=(1, 2)), tab[:, 3:].sum(axis=(1, 2))


def response(tabs, energy, randomized):
    grouped = [vote(tab, energy) for tab in tabs]
    f, g = [Q(int(p.sum()), int(n.sum()+p.sum())) for n, p in grouped]
    if max(f, 1-g) > CAP:
        return None
    slope = (1-2*CAP)/(g-f) if randomized else Q(1)
    offset = CAP-slope*f if randomized else Q(0)
    assert 0 <= offset <= offset+slope <= 1
    rates, rules = [], []
    for h in (0, 1):
        probs = (offset, offset+slope) if h else (1-offset, 1-offset-slope)
        hist = []
        for y, (n, p) in enumerate(grouped):
            q = [probs[0]*i+probs[1]*j for i, j in zip(n.tolist(), p.tolist())]
            total = sum(q)
            if randomized:
                assert total/int(tabs[y].sum()) == (1-CAP if h == y else CAP)
            hist.append([v/total for v in q])
        law = list(zip(*hist))
        cells = [i for i, row in enumerate(law) if sum(row)]
        support = [law[i] for i in cells]
        gain = info.upper(support, CAP)
        assert gain == info.dual(support, CAP)
        rates.append(gain)
        # Reconstruct a second randomized classifier and verify both errors.
        rule = [Q()]*len(law)
        left = CAP
        for i in sorted(cells, key=lambda j: law[j][0]/sum(law[j])):
            x, y = law[i]
            rule[i] = Q(1) if not x else min(Q(1), left/x)
            left -= rule[i]*x
        assert left == 0
        assert sum(r*c for r, c in zip(rule, hist[1])) == gain
        rules.append(tuple(rule))
    passed = min(rates) >= 1-CAP
    if not randomized:
        assert boundary.staged(*tabs, energy)[1] == passed
    return (offset, offset+slope), rates, passed, rules


def report(folder):
    sign, coherent = boundary.extra(folder), boundary.extra(folder, invariant=True)
    assert np.array_equal(sign.sum(axis=-1), coherent.sum(axis=-1))
    print('Reported values: pooled best++ and best--; sequential TPR ceilings after -, +')
    for ch in (0, 1):
        for random in (False, True):
            print('energy channel', ch, 'symmetric polarity', random)
            for name, table in [('counts', sign.sum(axis=-1, keepdims=True)),
                                ('positive', sign), ('coherent', coherent)]:
                raw = table[ch]
                tabs = [raw[0], raw[1] + int(random)*raw[2]]
                best, ok = info.criterion(info.laws(*tabs))
                print(' ', name, 'pooled', review.fmt(best), ok)
                for energy in (True, False):
                    a, b = [response(tabs, energy, how) for how in (False, True)]
                    if a is None:
                        print('  first fails', 'E' if energy else 'T')
                        continue
                    print('  ', 'E' if energy else 'T', 'fixed', review.fmt(a[1]), a[2],
                          'random', review.fmt(b[1]), b[2])
                    if not random and not ch and energy and name == 'positive':
                        print('  release probabilities given raw -, +', *b[0])
                        print('  optimal second rules in (count,bit) order 00,01,10,...,51')
                        for h, row in enumerate(b[3]):
                            print('  after', h, *row)


if __name__ == '__main__':
    report(sys.argv[1])
