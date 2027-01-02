"""Second count from cached probabilities, without the primary evaluator."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import math
import sys
import numpy as np


def blocks(folder, split):
    start, n = {'cal': (15200000, 500), 'dev': (15300000, 250),
                'check': (15400000, 1000)}[split]
    result = {}
    with np.load(folder / (split + '-scores.npz'), allow_pickle=False) as data:
        for (panel, arm, i), scores, alt in zip(data['keys'], data['p'], data['alt'], strict=True):
            key = (str(panel) + arm[0].upper(), int(i))
            assert key not in result and start <= i < start+n
            result[key] = (scores.reshape(2, 20).tolist(), bool(alt))
    for c in ('NF', 'ND', 'VF', 'VD'):
        assert all((c, i) in result for i in range(start, start+n))
    assert len(result) == 4*n
    return result


def view_cut(data):
    high = []
    for c in ('NF', 'ND', 'VF', 'VD'):
        v = [x[0] for (name, _), (x, _) in data.items() if name == c]
        high.append([sorted(a, reverse=True)[2] for a in zip(*v)])
    return list(map(max, zip(*high)))


def sensitivity(rows):
    n = len(rows)
    observed = Fraction(rows.count(0), n)
    expected = math.prod(Fraction(sum(not (v >> j & 1) for v in rows), n)
                         for j in range(20))
    return float(observed), float(expected), float(observed - expected)


def sample_size(b, t):
    prob = Fraction(1)
    for k in range(t + b + 1):
        if prob <= Fraction(1, 20):
            return k
        if k < t+b:
            prob *= Fraction(b-k, b+t-k)
    return '-'


def bootstrap(rows):
    # Reweight the joint distribution of votes with multiplicities of group draws.
    means = np.zeros(2000)
    rng = np.random.default_rng(151009)
    for p in 'NV':
        draws = rng.integers(500, size=(2000, 500))
        weight = np.array([np.bincount(d, minlength=500) for d in draws]) / 500
        for arm in 'FD':
            x = rows[p+arm, 'weak']
            marginal = weight @ np.array([[not (v >> j & 1) for j in range(20)] for v in x])
            all_missed = weight @ (np.array(x) == 0)
            means += (all_missed - marginal.prod(axis=1)) / 4
    means.sort()
    def linear(p):
        j, a = divmod(p * 1999, 1)
        return means[int(j)] * (1-a) + means[int(j)+1] * a
    return linear(.025), linear(.975)


def recount(folder, transcript):
    cut = view_cut(blocks(folder, 'cal'))
    lines = transcript.read_text().splitlines()
    assert [float(x) for line in lines[1:5] for x in line.split()[1:]] == cut
    for name in ('dev', 'check'):
        part = lines[lines.index(name) + 1:lines.index('check') if name == 'dev' else None]
        rows = defaultdict(list)
        for (c, i), (pair, alt) in sorted(blocks(folder, name).items()):
            for j, score in enumerate(pair):
                label = 'background' if j == 0 else ('strong' if i % 2 else 'weak')
                vote = sum(1 << k for k, s in enumerate(score) if s > cut[k])
                rows[c, label].append(vote)
        gaps = []
        for c in ('NF', 'ND', 'VF', 'VD'):
            for label in ('background', 'weak', 'strong'):
                x = rows[c, label]
                totals = [sum(v >> j & 1 for v in x) for j in range(20)]
                for k in range(4):
                    assert ' '.join(map(str, [c, label, k, len(x)] + totals[5*k:5*k+5])) in part
                hist = [sum(v.bit_count() >= k for v in x) for k in (1, 2, 5, 10, 15, 20)]
                assert ' '.join(map(str, [c, label, 'votes >= 1 2 5 10 15 20', *hist])) in part
                if label != 'background':
                    obs, product, gap = sensitivity(x)
                    assert f'{c} {x.count(0)} {obs:.8f} {product:.8f} {gap:.8f}' in part
                    if label == 'weak':
                        gaps.append(gap)
            b = rows[c, 'background'].count(0)
            t = rows[c, 'weak'].count(0) + rows[c, 'strong'].count(0)
            for ratio in (1, 19):
                a, = [l for l in part if l.startswith(f'{c} {ratio} {ratio*b+t} {t} ')]
                assert a.split()[-1] == str(sample_size(ratio*b, t))
        print(name, 'cell counts, votes, products, sample sizes verified. Weak excess %.8f'
              % (sum(gaps) / 4))
        if name == 'check':
            lo, hi = bootstrap(rows)
            result = sum(gaps)/4 > .05 and min(gaps) > 0 and lo > 0
            assert f'bootstrap {lo:.8f} {hi:.8f} material {result}' in part
            print('cluster check %.8f %.8f' % (lo, hi))


if __name__ == '__main__':
    recount(Path(sys.argv[1]), Path(sys.argv[2]))
