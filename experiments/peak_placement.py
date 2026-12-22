"""Predict the position of a local stroke peak. Keep decision CSV private."""
import runpy
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

source = runpy.run_path(str(Path(__file__).with_name("peak_order.py")))


def history(tag, i):
    _, z, s, mark, use, _ = tag
    w = slice(i-5, i)
    if i < 5 or not use[w].all() or not np.isin(mark[w], [0, 1]).all():
        return
    row = [z[i], *np.diff(z[i-5:i+1]), *s[w], *mark[w]]
    if np.isfinite(row).all():
        return row


def placement(w):
    left, first, second, right = w
    return int(first >= max(left, second)+2) - int(second >= max(first, right)+2)


def sample(tags, shift):
    records, own, both = [], [], []
    for pair in source["PAIRS"]:
        for a, b in (pair, pair[::-1]):
            at, _, _, _, _, ar = tags[a]
            bt, z, s, _, use, br = tags[b]
            counts = Counter()
            for j, t in enumerate(bt):
                i = at.searchsorted(t-30-shift, side="right")-1
                if i < 0 or t-at[i]-shift >= 90:
                    counts["unaligned"] += 1
                    continue
                lag = t-at[i]-shift
                x, h = history(tags[a], i), history(tags[b], j)
                if x is None or h is None or z[j] < 20:
                    counts["history/depth"] += 1
                    continue
                if x[-2]:
                    counts["prior start"] += 1
                    continue
                # Only depth and timestamps may extend through the boundary.
                for name, k, expected in [(a, i, x), (b, j, h)]:
                    prefix = tuple(v[:k+int(n < 2)] for n, v in enumerate(tags[name]))
                    assert history(prefix, k) == expected
                cue = int(x[-1])
                if j+3 > len(bt) or not use[j:j+3].all() or not np.isfinite(s[j:j+3]).all():
                    counts[f"lost{cue}"] += 1
                    continue
                counts[f"kept{cue}"] += 1
                own.append(h)
                both.append(h + x[:-1] + [abs(x[0]-h[0]), lag])
                records.append(dict(group=pair[0], A=a, B=b, endA=ar[i-1], startB=br[j],
                                    block=int(t//1800), lag=lag, cue=cue, rising=s[j-1]>s[j-2],
                                    pre=placement(s[j-5:j-1]), y=placement(s[j-1:j+3])))
            if not shift:
                print(a, b, len(bt), counts)
    return pd.DataFrame(records), np.array(own), np.array(both)


def ridge(x, y, test):
    train = x[~test]
    sd = train.std(axis=0)
    v = (x-train.mean(axis=0))/np.where(sd == 0, 1, sd)
    m = v[~test]
    avg = y[~test].mean()
    coef = np.linalg.solve(m.T@m + 10*np.eye(m.shape[1]), m.T@(y[~test]-avg))
    return avg + v[test]@coef


def score(tags, shift):
    d, h, c = sample(tags, shift)
    for group in d.group.unique():
        test = d.group.to_numpy() == group
        for key, x, target in [('H', h, d.y), ('C', c, d.y), ('expected', c, d.cue)]:
            d.loc[test, key] = ridge(x, target.to_numpy(), test)
    d['F'] = d.C + .05*(d.cue-d.expected)
    for key in 'HCF':
        d['loss'+key] = (d[key]-d.y)**2
    d['gain'] = d.lossC-d.lossF
    print('shift', shift, len(d), d.groupby('group').gain.mean().to_dict())
    return d


def audit(d):
    groups = d.groupby('group')
    losses = groups[['lossH', 'lossC', 'lossF', 'gain']].mean()
    print(losses.round(8), losses.mean().round(8), sep='\n')
    print('delete', [(k, losses.drop(k).gain.mean()) for k in losses.index])
    print('stable/falling', (~d.rising).sum(), d[~d.rising].groupby('group').gain.mean().mean())
    print(pd.crosstab([d.group, d.cue], d.y))
    print(pd.crosstab(d.cue, d.pre))
    print('helped', (d.gain > 0).sum(), 'hurt', (d.gain < 0).sum())
    print(d.nsmallest(2, 'gain').to_string(index=False))
    rng = np.random.default_rng(241)
    flags = d.cue.to_numpy()
    weights = 1/(4*groups.cue.transform('size').to_numpy())
    draws = np.empty((999, len(d)))
    for idx in d.groupby(['A', 'block']).indices.values():
        offsets = rng.integers(len(idx), size=(999, 1))
        draws[:, idx] = flags[idx[(np.arange(len(idx))-offsets) % len(idx)]]
    err = (d.C-d.y).to_numpy()
    rotated = err + .05*(draws-d.expected.to_numpy())
    null = (err**2-rotated**2) @ weights
    print('rotations >= observed', (null >= losses.gain.mean()).sum(), 'of 999')


if __name__ == '__main__':
    tags = source['load'](Path(sys.argv[1]))
    main = score(tags, 0)
    main.to_csv(sys.argv[2], index=False)
    audit(main)
    for shift in [-30, 30]:
        alt = score(tags, shift)
        joined = main.merge(alt, on='startB')
        flips = joined[joined.cue_x != joined.cue_y]
        print('cue changes', len(flips), flips[['startB','endA_x','endA_y','cue_x','cue_y']].head(1))
        print('mean gain', alt.groupby('group').gain.mean().mean())
        print('changed or lost A window', len(main)-len(main.merge(alt, on=['endA','startB'])))
