"""Regression targets from the original synthetic runs and independent arithmetic tests."""
import hashlib
import json

import numpy as np
from scipy.stats import binom

# Scores can vary at the last bit across machines. Check integer results separately.
REFERENCE = {
    'D2_features.npy': 'faa39dbbb7d033bf9f6e8d620a5f78b894002599e7c6b3ffb0ef143f75f3e110',
    'D2_meta.npy': '1512c1ee26c11f2f09a1f630b83f60d07e37d4303a8bb05f996e729f86b31da7',
    'T.npy': '6d913dba2b2287927bff56862bbb7da41b79659390b3c3dfff2107920cc8d4e7',
    'add_N.npy': 'a8426ceb9328be0ae1702e997d8336d2d514cab765acc3ebf4413c978a0f509a',
    'add_V.npy': '02132b3527d287e71390009e75647465787103c7fad05a1ae1b89500569ac9f8',
    'angle_N.npy': 'a19ec1e44c781d057e7d55bbcfee966b68e2da55cff317dd174eacf72becdc42',
    'angle_V.npy': '9f885b0bbfdfa2c967481d3d5f8b290cce9fd1769b88dae31fc675208e326fe0',
    'fit_local.npy': '3dd85bd0da6ccc326f8b99fb2abec07a07b296fc4d428ca281bebb1e4eec18ef',
    'neighbor_N.npy': 'a4773624649c78807f9d1cd499124b3143a63541c3c768851eebbcb14adf6f61',
    'neighbor_V.npy': 'a594ec24f1a2368ecdc45f3cd483b7d313c537ba8ec7ee6145246fb942d108cf',
    'strict_N.npy': '3f45662a1ad465bba4c0ce7b62d69137a684317bcb63f9c2c6e8a9902d831ed2',
    'strict_V.npy': '70a38f00341dfb92974cfb2cc0f1bb3736adc91b853c94ad723cf287895ee83f',
}

# Each tuple gives counts on N, then V. Add, strict and angle list targets first.
ADD = [((51, 3), (536, 1)), ((12, 1), (145, 2))]
STRICT = [((154, 9), (1375, 4)), ((69, 3), (940, 8))]
ANGLE = [((111, 1), (67, 2), (63, 1)), ((43, 1), (20, 2), (27, 1))]
FRONTIER = [(226, 746), (119, 1055)]
NEIGHBOR = [(322 / 3000, -21 / 1500), (244 / 3000, 44 / 1500)]


def check_fixed(work, tag, panel, name, target):
    """Recount pairs by strength, then invert the reported bounds via binomial tails."""
    p = np.load(work / f'{name}_{tag}.npy', allow_pickle=False).reshape(-1, 2, 2, 3)
    calls = p[:, :, :, 2] >= .93
    if name == 'add':
        calls &= (p[:, :, :, 0] < .5) & (p[:, :, :, 1] < .5)
        lo, hi = 'lower_gain', 'upper_added_fp'
    else:
        lo, hi = 'lower_tp', 'upper_fp'
    for i, key in enumerate(('weak', 'strong')):
        r = panel[name][key]
        bg, tp = calls[:, i, :].sum(axis=0)
        assert (tp, bg) == target[i]
        assert abs(binom.sf(tp - 1, len(p), r[lo]) - .05 / 8) < 1e-10
        assert abs(binom.cdf(bg, len(p), r[hi]) - .05 / 8) < 1e-10
    for k in (lo, hi):
        assert panel[name]['total'][k] == (panel[name]['weak'][k] + panel[name]['strong'][k]) / 2


def check(work):
    results = json.loads((work / 'results.json').read_text())
    for i, tag in enumerate('NV'):
        panel = results[tag]
        check_fixed(work, tag, panel, 'add', ADD[i])
        check_fixed(work, tag, panel, 'strict', STRICT[i])
        assert panel['add']['passes'] and not panel['strict']['passes']
        for key, pair in zip(('opposite', '90', '45'), ANGLE[i]):
            row = panel['angle'][key]
            assert (row['gained'], row['added_fp']) == pair
        q = panel['neighbor']
        np.testing.assert_allclose([q['lower_all'], q['lower_weak']], NEIGHBOR[i],
                                   atol=1e-14, rtol=0)
        assert q['passes'] == (tag == 'V')
        for k in ('R', 'M'):
            row = q[k]['total']
            assert row['fp'] + row['tp'] == row['old_fp'] + row['old_tp']
        # The 41st-largest background score must be excluded, including its ties.
        m = np.load(work / f'strict_{tag}.npy', allow_pickle=False)[:, 2]
        bg, weak = np.sort(m[::2]), np.sort(m[1::4])
        limits = (int(sum(weak > bg[-41])), int(sum(bg >= weak[-1000])))
        f = panel['frontier']
        assert limits == FRONTIER[i] == (f['max_weak_with_at_most_40_fp'],
                                         f['minimum_fp_at_1000_or_more_weak'])
        assert not f['possible']
    changed = [name for name, h in REFERENCE.items()
               if hashlib.sha256((work / name).read_bytes()).hexdigest() != h]
    print('Reference counts, paired bounds, binomial tails and threshold frontier verified.')
    if changed:
        print('WARNING: non-identical array bytes:', ', '.join(changed))
    else:
        print('All', len(REFERENCE), 'generated arrays match the reference SHA-256 digests.')
