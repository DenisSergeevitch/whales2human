"""Audit the size of the T-515 repeat correction. See buzz-ceiling-plan.md."""
import itertools
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import effort_shift as parent
from repeated_buzz import TEST, Tag, load


def prefix(tag, end):
    # Only the depth, time, locator and period mask exist at the boundary.
    return Tag(**{k: v[:end + int(k not in ('strokes', 'buzz'))]
                  for k, v in vars(tag).items()})


def event(b, i):
    def strokes(k):
        return b.strokes[k] + b.strokes[k+1]

    def travel(k):
        x, y, z = b.depth[k:k+3]
        return abs(y-x) + abs(z-y)

    return int(strokes(i) > strokes(i-2) and travel(i) < travel(i-2))


def decision(a, j, b, i):
    if not (a.covered(j) and b.covered(i) and a.buzz[j-2] == 1):
        return
    step = b.depth[i] - b.depth[i-1]
    if b.depth[i] < 100 or abs(step) < 10:
        return
    gap = a.depth[j] - b.depth[i]
    prior = event(b, i-2)
    x = (b.history(i) + a.history(j, donor=True) + [abs(gap), float(gap*step > 0)]
         + [*parent.block(b, i-2), prior])
    return int(a.buzz[j-1]), prior, x


def collect(tags, offset):
    """Second clock join, starting from A. Keep exclusions after decision separate."""
    rows, lost = [], Counter()
    for group, names in TEST.items():
        for A, B in itertools.permutations(names):
            a, b = tags[A], tags[B]
            for j in range(5, len(a.time)):
                end = a.time[j] + offset
                i = int(b.time.searchsorted(end+60))
                if i < 5 or i >= len(b.time) or b.time[i] >= end+120:
                    continue
                call = decision(a, j, b, i)
                if call is None:
                    continue
                assert call == decision(prefix(a, j), j, prefix(b, i), i)
                cue, prior, x = call
                if (i+2 >= len(b.time) or not b.use[i+1:i+3].all()
                        or not np.isfinite(b.depth[i+1:i+3]).all()
                        or not np.isfinite(b.strokes[i:i+2]).all()):
                    lost[group, cue] += 1
                    continue
                # End the placebo outcome before the second A bin starts.
                k = int(b.time.searchsorted(end-60, side='right')) - 1
                pre = event(b, k-2) if k >= 4 and b.covered(k) else np.nan
                rows.append(dict(group=group, A=A, B=B, cue=a.row[j-1], row=b.row[i],
                                 lag=b.time[i]-end, repeat=cue, prior=prior, pre=pre,
                                 y=event(b, i), X=x))
    print('offset', offset, 'lost by group, flag', dict(lost))
    return pd.DataFrame(rows)


def weights(df):
    return 1 / (df.group.nunique() * df.groupby('group').y.transform('size').to_numpy())


def optimum(df, p, flag=None):
    """Return smallest optimal size and its contribution to equal-pair gain."""
    w = weights(df)
    if flag is not None:
        w = w * (df.repeat.to_numpy() == flag)
    sign = 2*df.repeat.to_numpy()-1
    cap = np.where(sign > 0, 1-p, p)
    r = sign*(df.y.to_numpy()-p)
    knots = np.unique(np.r_[0., cap, 1.])
    candidates = list(knots)
    for left, right in zip(knots, knots[1:]):
        active = w * (cap > left)
        if active.sum():
            candidates.append(np.clip(active @ r / active.sum(), left, right))

    def gain(d):
        step = np.minimum(d, cap)
        return w @ (step*(2*r-step))

    best = max(sorted(candidates), key=gain)
    return best, gain(best)


def grid_check(df, p, target, flag=None):
    # Direct clipped losses every .0001. All k/40 breakpoints are on the grid.
    sizes = np.arange(10001)/10000
    loss = np.zeros_like(sizes)
    for group, g in df.assign(p=p).groupby('group'):
        for (c, prob), part in g.groupby(['repeat', 'p']):
            if flag is not None and flag != c:
                continue
            q = np.clip(prob + (1 if c else -1)*sizes, 0, 1)
            loss += ((q-part.y.mean())**2 - (prob-part.y.mean())**2)*len(part)/len(g)
    assert abs(-loss.min()/df.group.nunique() - target) < 2.51e-9


def score(df):
    if set(df.group) != set(TEST) or any(
            len(g) < 20 or g.repeat.nunique() < 2 for _, g in df.groupby('group')):
        raise ValueError('Inconclusive: support')
    p = parent.forecast(df)
    own = parent.forecast(df.assign(X=[x[:10]+x[-3:] for x in df.X]))
    d = np.empty(len(df))
    for group in TEST:
        train = df[df.group != group]
        # forecast() loops over TEST, skipping empty evaluation folds.
        d[df.group == group] = optimum(train, parent.forecast(train))[0]
    c, y = df.repeat.to_numpy(), df.y.to_numpy()
    q = np.clip(p+d*(2*c-1), 0, 1)
    return df.assign(p=p, d=d, q=q, own=(own-y)**2, history=(p-y)**2,
                     fixed=(parent.update(p, c)-y)**2, learned=(q-y)**2,
                     gain=(p-y)**2-(q-y)**2, miss=(q >= .5) != y)


def report(df):
    print(df.groupby(['group', 'repeat']).agg({'y':['size','sum'], 'pre':['sum','count'],
                                               'prior':'sum', 'gain':'mean'}))
    stats = df.groupby('group')[['d','own','history','fixed','learned','gain']].mean()
    print(stats.to_string(float_format='%.9f'))
    print(stats.mean().to_string(float_format='%.9f'))
    gains = stats.gain.to_numpy()
    print('omit', (gains.sum()-gains)/3, 'resamples',
          np.percentile(np.mean(list(itertools.product(gains, repeat=4)), axis=1), [2.5, 97.5]))
    print('prior zero', df[df.prior == 0].groupby('group').gain.mean().mean())
    print('help tie hurt misses', (df.gain > 0).sum(), (df.gain == 0).sum(),
          (df.gain < 0).sum(), df.miss.sum(), 'lag', df.lag.min(), df.lag.max())
    for _, g in df.groupby('repeat'):
        print(g.nsmallest(1, 'gain').drop(columns='X').to_string(index=False))
    p = df.p.to_numpy()
    ceilings = {}
    for flag in (None, 0, 1):
        size, gain = optimum(df, p, flag)
        ceilings[flag] = gain
        grid_check(df, p, gain, flag)
        print('hindsight flag, size, gain', flag, size, gain)
    print('best asymmetric loss', stats.history.mean()-ceilings[0]-ceilings[1])
    for group in TEST:
        kept = df[df.group != group]
        bound = sum(optimum(kept, kept.p.to_numpy(), flag)[1] for flag in (0, 1))
        print('asymmetric ceiling omitting', group, bound)
    rng = np.random.default_rng(508)
    groups = df.groupby(['A','B']).indices.values()
    c = df.repeat.to_numpy()
    shifted, null = c.copy(), []
    w, y, d = weights(df), df.y.to_numpy(), df.d.to_numpy()
    for _ in range(999):
        for idx in groups:
            shifted[idx] = np.roll(c[idx], rng.integers(1, len(idx)))
        q = np.clip(p+d*(2*shifted-1), 0, 1)
        null.append(w @ ((p-y)**2-(q-y)**2))
    print('shift tail', sum(null >= gains.mean()-1e-12), '95th', np.percentile(null, 95))


if __name__ == '__main__':
    tags = load(Path(sys.argv[1]), True)
    for name, tag in tags.items():
        print(name, len(tag.time), *(datetime.fromtimestamp(t, UTC).isoformat()
                                    for t in tag.time[[0, -1]]))
    df = collect(tags, 0)
    cols = ['group','A','B','cue','row','repeat','prior','y','X']
    # Source indices may be int32 here and int64 via itertuples in #515.
    pd.testing.assert_frame_equal(df[cols], parent.select(tags)[cols],
                                  check_exact=True, check_dtype=False)
    scored = score(df)
    scored.drop(columns='X').to_csv(sys.argv[2], index=False)
    report(scored)
    for offset in (-20, 20):
        alt = score(collect(tags, offset))
        common = alt.merge(df, on=['cue','row'])
        print(offset, len(alt), 'same', len(common), 'gain', alt.groupby('group').gain.mean().mean())
