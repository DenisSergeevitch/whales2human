"""Fixed decision array order is pair, label, phase, model."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import MODELS, keys, np


def load(folder, split):
    with np.load(folder / (split + '-scores.npz')) as x:
        p, alt, key = x['p'], x['alt'], x['keys']
    assert np.array_equal(key, keys(split))
    assert p.shape == (len(key), 2, 4, 5)
    assert np.isfinite(p).all() and ((0 <= p) & (p <= 1)).all()
    return p, alt, key


def cells(key):
    for panel in 'NV':
        for arm in ('free', 'double'):
            yield panel + arm[0].upper(), (key['panel'] == panel) & (key['arm'] == arm)


def calibrate(folder):
    p, _, key = load(folder, 'cal')
    cut = np.maximum.reduce([np.sort(p[m, 0], axis=0)[-3] for _, m in cells(key)])
    print('thresholds F0 F1 F2 F3 R')
    for k, row in enumerate(cut):
        print(k, *[format(v, '.17g') for v in row])
    for name, mask in cells(key):
        votes = p[mask, 0] > cut
        assert votes.sum(axis=0).max() <= 2 and mask.sum() == 500
        print('cal', name, 'max single', votes.sum(axis=0).max(),
              'union', votes.any(axis=(1, 2)).sum())
    return cut


def matrix(votes, key):
    print('panel-arm label phase n F0 F1 F2 F3 R')
    for cell, mask in cells(key):
        for label, m, side in [('background', mask, 0), ('weak', mask & (key['index'] % 2 == 0), 1),
                               ('strong', mask & (key['index'] % 2 == 1), 1)]:
            v = votes[m, side]
            for k in range(4):
                print(cell, label, k, len(v), *v[:, k].sum(axis=0))
            count = v.sum(axis=(1, 2))
            print(cell, label, 'votes >= 1 2 5 10 15 20',
                  *[(count >= k).sum() for k in (1, 2, 5, 10, 15, 20)])


def switches(votes, alt, key):
    print('cell label lost gained (F0 phase 0 to 1), union extras, unchanged extras, erased')
    for cell, mask in cells(key):
        for side, label, m in [(0, 'background', mask),
                               (1, 'weak', mask & (key['index'] % 2 == 0)),
                               (1, 'strong', mask & (key['index'] % 2 == 1))]:
            x = votes[m, side]
            a, b = x[:, 0, 0], x[:, 1, 0]
            lost, gained = (a & ~b).sum(), (~a & b).sum()
            assert a.sum() - lost + gained == b.sum()
            extra = ~a & x.any(axis=(1, 2))
            unchanged = ~alt[m] & extra
            removed = unchanged & ~votes[m, 0].any(axis=(1, 2))
            print(cell, label, lost, gained, extra.sum(),
                  unchanged.sum() if side else '-', removed.sum() if side else '-')


def excess(x):
    """Last two axes are windows and readers."""
    all_miss = (~x.any(axis=-1)).mean(axis=-1)
    product = np.prod((~x).mean(axis=-2), axis=-1)
    return all_miss, product, all_miss - product


def panel(votes, key, parity):
    a = [votes[m & (key['index'] % 2 == parity), 1].reshape(-1, 20)
         for _, m in cells(key)]
    return np.stack(a)


def evaluate(x, parity):
    observed, product, gap = excess(x)
    print(('weak', 'strong')[parity], 'n', x.shape[1], 'cell missed observed product difference')
    for j in range(len(x)):
        print(('NF', 'ND', 'VF', 'VD')[j], (~x[j].any(axis=1)).sum(),
              '%.8f %.8f %.8f' % (observed[j], product[j], gap[j]))
    print('equal mean %.8f %.8f %.8f' % (observed.mean(), product.mean(), gap.mean()))
    return gap


def interval(x):
    n = x.shape[1]
    rng = np.random.default_rng(151009)
    values = np.zeros(2000)
    for first in (0, 2):
        take = rng.integers(0, n, size=(len(values), n))
        for start in range(0, len(values), 50):
            s = slice(start, start + 50)
            values[s] += excess(x[first:first+2, take[s]])[2].sum(axis=0) / 4
    return np.quantile(values, [.025, .975], method='linear')


def decision(x, gap):
    low, high = interval(x)
    ok = gap.mean() > .05 and np.all(gap > 0) and low > 0
    print('bootstrap %.8f %.8f material %s' % (low, high, bool(ok)))


def controls(x):
    same = np.repeat(np.array([[True], [False]], dtype=bool), 20, axis=1)
    assert excess(same)[2] == .5 - .5**20
    rng = np.random.default_rng(151010)
    draws = []
    for _ in range(200):
        shuffled = rng.permuted(x, axis=1)
        assert np.array_equal(shuffled.sum(axis=1), x.sum(axis=1))
        draws.append(excess(shuffled)[2].mean())
    print('copied %.8f shuffled mean %.8f sd %.8f' %
          (excess(same)[2], np.mean(draws), np.std(draws, ddof=1)))


def budget(n, missed):
    """Probability of at least one discovery. Keep the 95% crossing exact."""
    from math import comb
    if not 0 <= missed <= n:
        raise ValueError('inconsistent census')
    def qualifies(k):
        return 20 * comb(n - missed, k) <= comb(n, k)
    need = '-'
    if missed:
        lo, hi = 0, 1
        while not qualifies(min(hi, n)):
            hi *= 2
        hi = min(hi, n)
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if qualifies(mid):
                hi = mid
            else:
                lo = mid
        need = str(hi)
    prob = ['%.6f' % (1 - comb(n - missed, k) / comb(n, k)) if k <= n else '-'
            for k in (1, 5, 10, 25)]
    return n, missed, *prob, need


def review(votes, key):
    count = votes.sum(axis=(2, 3))
    negative = count == 0
    print('census: background, target counts within negative / mixed / positive')
    for name, mask in cells(key):
        print(name, *[int(q[mask, side].sum()) for q in
                       (negative, (count > 0) & (count < 20), count == 20) for side in range(2)])
    print('budget: units missed P1 P5 P10 P25 first95')
    for name, mask in cells(key):
        b, t = map(int, negative[mask].sum(axis=0))
        for ratio in (1, 19):
            print(name, ratio, *budget(b * ratio + t, t))
    for p in 'NV':
        m = key['panel'] == p
        d = negative[m].reshape(2, -1, 2)
        assert np.array_equal(*key['index'][m].reshape(2, -1))
        print(p, 'group', *budget(int(d.any(axis=(0, 2)).sum()),
                                  int(d[:, :, 1].any(axis=0).sum())))


def stress(x):
    print('arm gaps Free Double', *['%.8f' % g for g in
          excess(x)[2].reshape(2, 2).mean(axis=0)])
    for h, sub in enumerate(np.array_split(x, 2, axis=1)):
        print('index half', h+1, sub.shape[1], '%.8f' % excess(sub)[2].mean())
    for i, label in enumerate(MODELS):
        print('without', label, '%.8f' % excess(x[:, :, np.arange(20) % 5 != i])[2].mean())


def run(folder):
    cut = calibrate(folder)
    for name in ('dev', 'check'):
        print(name)
        p, alt, key = load(folder, name)
        votes = p > cut
        matrix(votes, key)
        switches(votes, alt, key)
        for parity in (0, 1):
            x = panel(votes, key, parity)
            gap = evaluate(x, parity)
            if name == 'check' and parity == 0:
                decision(x, gap)
                controls(x)
                stress(x)
        review(votes, key)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
