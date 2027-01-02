"""One preassigned family, without revealing reviewer one's answer to reviewer two."""
from fractions import Fraction as Q
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio


def compute(samples):
    """Second extraction. Independently generate windows, compare every original score."""
    amplitudes = [0] + [1 << i for i in range(15)] + [-1, -8192]
    base = [0, 5, 9, 10, 9, 5, 0, -5, -9, -10, -9, -5]
    shape = [base[i % 12]*min(1+2*(i//12), 9-2*(i//12)) for i in range(60)]

    def rounded(x):
        return (2*abs(x)+50)//100 * (-1 if x < 0 else 1)

    waves = np.array([[rounded(k*v) for v in shape] for k in amplitudes], dtype=np.int64)
    assert np.array_equal(waves[:16], audio.ADDS)
    out = np.empty((2, 2, 4, len(waves), 32), dtype=np.int8)
    for channel in (0, 1):
        a = samples[:, channel]
        ref = a[:12000].reshape(-1, 60)
        e = np.sort(np.einsum('ij,ij->i', ref, ref))[-3]
        t = np.sort(abs(np.sum(ref*shape, axis=1)))[-3]
        clips = np.stack([a[s:s+60] for phi in range(32)
                          for i in (18000, 26760, 39840, 50760, 64800)
                          for s in (i+1536*phi+3*channel,)])
        raw = clips[None, :, :] + waves[:, None, :]
        for sat in (0, 1):
            z = np.minimum(32767, np.maximum(-32768, raw)) if sat else raw
            energy = np.einsum('ijk,ijk->ij', z, z).reshape(-1, 32, 5)
            template = np.sum(z*shape, axis=-1).reshape(-1, 32, 5)
            low = (template < 0).sum(axis=-1)
            high = (template > 0).sum(axis=-1)
            out[sat, channel] = ((energy > e).sum(axis=-1),
                                 (abs(template) > t).sum(axis=-1),
                                 high >= 3, (low >= 4) | (high >= 4))
    assert np.array_equal(out[:, :, :2, :16], audio.score(samples))
    return out[:, :, :, [0, 1, 14, 16, 17]]


def summaries(folder):
    # For each clip keep just the four coefficients needed for each report.
    # Shape after stacking: clip, saturation, channel, level, history, coefficient.
    totals = []
    for path in audio.inputs(folder):
        panel = compute(audio.read(path))
        e = panel[:, :, 0]
        t = panel[:, ::-1, 1]
        coherent = panel[:, ::-1, 3].astype(bool)
        p = np.where(e >= 3, 88, 18)
        w = np.stack([100-p, p], axis=-2)
        always = (t == 5) | ((t >= 2) & coherent)
        r, s = (t == 1) & coherent, (t == 0) & coherent
        assert np.all(always.astype(int) + r + s <= 1)
        totals.append(np.stack([w.sum(axis=-1)] +
                               [(w*f[..., None, :]).sum(axis=-1) for f in (always, r, s)],
                               axis=-1))
    v = np.stack(totals)
    full = v.sum(axis=0, keepdims=True)
    by_deletion = np.concatenate([full, full-v], axis=0)
    pos = by_deletion[:, :, :, [0, 1, 2]]
    neg = by_deletion[:, :, :, [0, 3, 4]]
    # Each law gives the sham, weak and loud counts with the same denominator.
    return np.stack([pos, pos+neg]).reshape(-1, 3, 2, 4)


def constraints(array, truth):
    """Rows [D,a,b,c] encode the error (a+br+cs)/D. r,s are in percent."""
    out = []
    for tab in array:
        total = tab[:, 0].sum()
        out.append([total, tab[1-truth, 0], 0, 0])
        for d, a, b, c in tab:
            if truth:
                a, b, c = d-a, -b, -c
            out.append([100*d, 100*a, b, c])
    return np.array(out, dtype=np.int64)


def choose(sham, weak, loud):
    grid = [(r, s) for r in range(101) for s in range(r+1)]
    x, y = np.array(grid, dtype=np.int64).T
    num, den = np.zeros_like(x), np.ones_like(x)
    rows = np.concatenate([sham, weak+9*loud])
    # Each candidate numerator is a probability times its denominator.
    assert int(max(rows[:, 0]))**2 < 2**63
    for d, a, b, c in rows:
        n = a+b*x+c*y
        assert n.min() >= 0 and n.max() <= d
        update = n*den > d*num
        num[update], den[update] = n[update], d
    scores = [Q(int(i), int(j)) for i, j in zip(num, den)]
    keys = [z for z in scores if z <= Q(1, 5)]
    best = min(scores)
    print('Feasible settings out of', len(grid), len(keys))
    print('First minimizer r,s (percent)', *grid[scores.index(best)])
    print('Worst error', best, float(best))
    return grid[scores.index(best)], best


def range_for(sham, weak, loud, rule, best):
    r, s = rule

    def applied(mat):
        d, a, b, c = mat.T
        return d, a+b*r+c*s

    def slack(mat):
        d, n = applied(mat)
        return d - 5*n

    worst = max(Q(int(n), int(d)) for m in (sham, weak+9*loud)
                for d, n in zip(*applied(m)))
    assert best == worst
    if min(slack(sham)) < 0:
        print('No mix passes sham')
        return
    lo, hi = Q(0), Q(1)
    for v, w in zip(slack(loud).tolist(), slack(weak).tolist()):
        # v + p(w-v) >= 0 for weak probability p.
        if w > v:
            lo = max(lo, Q(-v, w-v))
        elif w < v:
            hi = min(hi, Q(v, v-w))
        elif w < 0:
            lo = Q(2)
    if lo > hi:
        print('No common weak fraction')
        return
    assert (lo <= Q(1, 10) <= hi) == (worst <= Q(1, 5))
    print('Closed weak fraction interval', lo, hi, float(lo), float(hi))


if __name__ == '__main__':
    data = summaries(sys.argv[1])
    print('Second extraction agrees on all original counts')
    print('Laws including the full panel and deletions', len(data))
    args = [constraints(data[:, k], int(k > 0)) for k in range(3)]
    choice, value = choose(*args)
    range_for(*args, choice, value)
