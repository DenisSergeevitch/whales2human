"""Post-score robustness to the mixing probability, precision and reviewer order."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import info
import review


def segment(block):
    """The weak fraction varies continuously. Both requirements use a fixed sham budget."""
    n = int(block[0].sum())
    counts = zip(*[x.ravel().tolist() for x in
                   (block[0], block[audio.LOUD], block[audio.WEAK])])
    rows = [(x, y, z-y) for x, y, z in counts if x+y+z]
    bounds = {Q(0), Q(1)}
    for (x, y, d), (u, v, t) in combinations(rows, 2):
        slope = u*d-x*t
        if slope:
            crossing = Q(x*v-u*y, slope)
            if 0 < crossing < 1:
                bounds.add(crossing)

    def vals(p):
        return [(Q(x, n), (y+p*d)/n) for x, y, d in rows if x or y+p*d]

    def margins(p):
        law = vals(p)
        return (info.upper(law, Q(1, 25))-Q(16, 25),
                info.upper(law, Q(9, 25))-Q(24, 25))

    # Intersect the two affine inequalities on each interval of constant ranking.
    cuts = sorted(bounds)
    pieces = []
    for left, right in zip(cuts, cuts[1:]):
        lo, hi = left, right
        for a, b in zip(margins(left), margins(right)):
            if a < 0 and b < 0:
                lo, hi = 1, 0
            elif a < 0 or b < 0:
                root = left - a*(right-left)/(b-a)
                if a < 0:
                    lo = max(lo, root)
                else:
                    hi = min(hi, root)
        if lo <= hi:
            if pieces and pieces[-1][1] == lo:
                pieces[-1] = pieces[-1][0], hi
            else:
                pieces.append((lo, hi))
    # Verify both directions directly at every endpoint and a dense finite grid.
    for p in set(cuts + [Q(i, 100) for i in range(101)]
                 + [x for piece in pieces for x in piece]):
        l = vals(p)
        if l:
            direct = (info.upper(l, Q(1, 25)) >= Q(16, 25)
                      and info.upper([(y, x) for x, y in l], Q(1, 25)) >= Q(16, 25))
            assert direct == any(lo <= p <= hi for lo, hi in pieces)
    return pieces


def report_bound(block):
    pieces = segment(block)
    assert len(pieces) == 1 and not pieces[0][0]
    p = pieces[0][1]
    lo = review.errors(block[audio.LOUD], 1)
    hi = review.errors(block[audio.WEAK], 1)
    assert max(review.errors(block[0], 0)[:2]) <= Q(1, 5)
    assert all(lo[i] < Q(1, 5) < hi[i] for i in range(2))
    m = min((Q(1, 5)-lo[i])/(hi[i]-lo[i]) for i in range(2))
    assert 0 < p < m < 1
    print(f'weak fraction, joint pass [0,{p}] through {float(p):.9f}')
    print(f'fixed marginal pass, joint failure ({p},{m}] through {float(m):.9f}')
    law = info.laws(block[0], review.mixture(block))
    low, high = 1, 499999
    while low+1 < high:
        at = (low+high)//2
        e = Q(at, 10**6)
        if info.simulate(law, e) is None:
            low = at
        else:
            high = at
    assert not info.criterion(law, Q(low, 10**6))[1]
    assert info.criterion(law, Q(high, 10**6))[1]
    print(f'minimal joint error in ({low}/1000000,{high}/1000000]')


def extra(directory, invariant=False):
    # Axes are channel assignment, sham / same-polarity plant / reversed-polarity
    # plant, energy score, template score and template sign bit.
    h = np.zeros((2, 3, 6, 6, 2), dtype=np.int64)
    for path in audio.inputs(directory):
        y = audio.read(path)
        for channel in range(2):
            x = y[:, channel]
            z = y[:, 1-channel]
            e0 = np.sort(audio.stats(x[:12000].reshape(200, 60))[0])[197]
            t0 = np.sort(audio.stats(z[:12000].reshape(200, 60))[1])[197]
            for kind, polarity in enumerate((0, 1, -1)):
                for level, weight in ((audio.WEAK, 1), (audio.LOUD, 9)):
                    a = audio.ADDS[level] * polarity
                    slot = x[audio.SLOTS+3*channel] + a
                    signed = (z[audio.SLOTS+3*(1-channel)] + a) @ audio.T
                    energy = ((slot*slot).sum(axis=-1) > e0).sum(axis=-1)
                    template = (np.abs(signed) > t0).sum(axis=-1)
                    pos = (signed > 0).sum(axis=-1)
                    if invariant:
                        neg = (signed < 0).sum(axis=-1)
                        bit = (np.maximum(pos, neg) >= 4).astype(int)
                    else:
                        bit = (pos >= 3).astype(int)
                    np.add.at(h[channel, kind], (energy, template, bit), weight)
    return h


def staged(first, cond, energy):
    """Best use of the other score after the fixed count decision."""
    tabs = [first, cond]
    p = int(not energy)
    marginal = max(review.errors(tab.sum(axis=2), y)[p] for y, tab in enumerate(tabs))
    rates = []
    for history in [slice(0, 3), slice(3, 6)]:
        a, b = [v[history, :, :].sum(axis=0) if energy
                else v[:, history, :].sum(axis=(1, 2)) for v in tabs]
        if a.sum() and b.sum():
            law = info.laws(a, b)
            gain = info.upper(law, Q(1, 5))
            assert gain == info.dual(law, Q(1, 5))
            rates.append(gain)
        else:
            rates.append(None)
    ok = marginal <= Q(1, 5) and all(t is None or t >= Q(4, 5) for t in rates)
    return review.fmt((marginal, *rates)), ok


if __name__ == '__main__':
    folder = sys.argv[1]
    base = audio.collect(folder)[0][0]
    sign = extra(folder)
    for c in range(2):
        print('energy channel', c, 'template channel', 1-c)
        report_bound(base[c])
        assert np.array_equal(sign[c, 0].sum(axis=2), 10*base[c, 0])
        assert np.array_equal(sign[c, 1].sum(axis=2), review.mixture(base[c]))
        for name, alt in [('positive', sign[c, 1]), ('symmetric', sign[c, 1]+sign[c, 2])]:
            for bit in (False, True):
                pair = [tab if bit else tab.sum(axis=2, keepdims=True)
                        for tab in (sign[c, 0], alt)]
                caps, ok = info.criterion(info.laws(*pair))
                print(name, 'bit', bit, 'best++ best--', review.fmt(caps), 'joint', ok)
                for energy in (True, False):
                    values, good = staged(*pair, energy)
                    print(' ', 'E' if energy else 'T', 'first max error,'
                          ' conditional TPR ceilings after -, +', values, 'pass', good)
