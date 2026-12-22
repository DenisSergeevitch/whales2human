"""Read the pinned S06 and S19A releases. Times in seconds, angles in radians."""
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b': 26830, '078a': 35600, '085a': 34260, '106a': 30655, '119a': 33470}


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def sources(root):
    path = verify(root/'S19A/retag.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    tags = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            tags[r['Tag'][2:]].append((D(r['TsTo']), r))
    pins = Path(__file__).parent/'translator/sensors.sha256'
    for line in pins.read_text().splitlines():
        digest, name = line.split()
        tag = name[5:9]
        if tag not in TAGS:
            continue
        x = loadmat(verify(root/'S06'/name, digest), squeeze_me=True,
                    variable_names=['fs', 'p', 'head', 'pitch', 'roll', 'Mw'])
        assert x['fs'] == 10
        end = min(min(len(x[k]) for k in ('head', 'pitch', 'roll', 'p')) / 10,
                  END.get(tag, 1e10) - 30)
        day = sorted(tags[tag], key=lambda z: z[0])
        a, b = [[s for s, r in day if r['Focal'] == role] for role in ('0.0', '1.0')]
        yield tag, x, day, a, b, end


def score(label, events, main=False):
    # Last column of design is the cue. No held-out values enter scaling.
    tags, xx, yy = zip(*events)
    x, y = np.array(xx, float), np.array(yy, float)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('incomplete input')
    losses, slopes = [], []
    for t in sorted(set(tags)):
        test = np.array(tags) == t
        sd = x[~test].std(axis=0)
        z = (x - x[~test].mean(axis=0)) / np.where(sd > 0, sd, 1.)
        preds = []
        for cols in (z[:, :-1], z):
            u, v = cols[~test], y[~test]
            ridge = np.eye(u.shape[1])
            beta = np.linalg.solve(u.T @ u + ridge, u.T @ (v - v.mean()))
            p = v.mean() + cols[test] @ beta
            # Check via augmented least squares including an unpenalized intercept.
            aug = np.vstack([np.c_[np.ones(len(v)), u], np.c_[np.zeros(len(ridge)), ridge]])
            alt = np.linalg.lstsq(aug, np.r_[v, np.zeros(len(ridge))], rcond=None)[0]
            np.testing.assert_allclose(p, alt[0] + cols[test] @ alt[1:], atol=1e-8)
            preds.append(np.clip(p, 0, 8))
        slopes.append(beta[-1])
        err = [np.mean(abs(pred - y[test])) for pred in preds + [np.zeros(test.sum())]]
        losses.append(err)
        if main:
            print(t, test.sum(), ' '.join(f'{v:.8f}' for v in err),
                  'cue slope', round(beta[-1], 8))
    gains = np.subtract(*np.array(losses).T[:2])
    boot = np.random.default_rng(670).choice(gains, (10000, len(gains))).mean(1)
    print(label, len(y), len(gains), 'history added zero',
          np.round(np.mean(losses, 0), 8), 'gain slope', round(gains.mean(), 8),
          round(np.mean(slopes), 8), '95%', np.round(np.quantile(boot, [.025, .975]), 8),
          'worst omission', round((gains.sum() - gains.max())/(len(gains)-1), 8))


def run(root):
    groups = defaultdict(list)
    for tag, x, rows, a, b, end in sources(root):
        p = x['p']
        order = []
        for s, r in rows:
            if s < 20 or r['Focal'] != '0.0' or int(r['nClicks']) < 2:
                continue
            gap = D(r['ICI1'] or 0)
            q = s + gap
            if gap <= 0 or float(q)+9 >= end or any(s-1 <= u <= q for u in b):
                continue
            order.append((q, gap))
        local = []
        stop = -1
        for q, gap in sorted(order):
            j = int(10*q)
            diff = np.diff(p[j-160:j+81:10])
            if not np.isfinite(diff).all():
                raise ValueError('nonfinite pressure')
            for threshold in (.1, .05, .2):
                prior, recent, label = (abs(diff.reshape(3, 8)) <= threshold).sum(1)
                check = sum(abs(p[u+10]-p[u]) <= threshold for u in range(j, j+80, 10))
                assert check == label
                z = [p[j], diff[14], diff[15], prior, recent,
                     sum(q-15 <= u <= q for u in a), sum(q-15 <= u <= q for u in b),
                     np.log(float(gap))]
                obs = (tag, z, label)
                groups[str(threshold)].append(obs)
                if threshold == .1:
                    local.append(obs)
                    # Post hoc check. Keep history fixed and begin at or
                    # after the second acoustic mark, rather than before.
                    first = int((q*10).to_integral_value(rounding='ROUND_CEILING'))
                    changes = np.diff(p[first:first+81:10])
                    forward = (abs(changes) <= threshold).sum()
                    groups['next tick'].append((tag, z, forward))
                    if j >= stop:
                        groups['disjoint'].append(obs)
                        stop = j+80
        for i, (t, z, y) in enumerate(local):
            other = local[(i+len(local)//2) % len(local)]
            groups['rotate'].append((t, z[:-1]+[other[1][-1]], y))
    print('labels changed', sum(x[-1] != y[-1] for x, y in
                                zip(groups['0.1'], groups['next tick'])))
    for name, events in groups.items():
        losses = defaultdict(list)
        for t, z, y in events:
            losses[t].append(abs(z[4]-y))
        print(name, 'persistence', np.mean([np.mean(v) for v in losses.values()]))
        score(name, events, name == '0.1')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
