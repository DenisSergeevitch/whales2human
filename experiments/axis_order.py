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
            preds.append(p)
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


def paths(x, start, stop):
    angle = x['pitch'][start:stop+1]
    turn = np.abs(np.diff(np.unwrap(x['head'][start:stop+1])))
    return turn * abs(np.cos((angle[1:]+angle[:-1])/2)), abs(np.diff(angle))


def target(x, start):
    travel = paths(x, start, start+40)
    if min(map(sum, travel)) < np.deg2rad(3):
        return None
    times = []
    for steps in travel:
        cs = np.r_[0., np.cumsum(steps)]
        j = np.searchsorted(cs, cs[-1]/2)
        times.append((j-1 + (cs[-1]/2-cs[j-1])/steps[j-1])/10)
        # Independent scalar traversal from the beginning of the window.
        rem = sum(steps)/2
        for i, length in enumerate(steps):
            if rem <= length:
                assert abs((i + rem/length)/10 - times[-1]) < 1e-7
                break
            rem -= length
    return times[1]-times[0]


def run(root):
    main, pre, moved, low, high, clear = [], [], [], [], [], []
    screened = []
    for tag, x, rows, a, b, end in sources(root):
        local = []
        for s, r in rows:
            if r['Focal'] != '0.0' or int(r['nClicks']) < 4 or s < 12:
                continue
            gaps = [D(r[f'ICI{i}'] or 0) for i in (1, 2, 3)]
            q = s + sum(gaps)
            if min(gaps) <= 0 or float(q)+5 >= end or any(s-1 <= u <= q for u in b):
                continue
            j = int(10*q)
            roll = abs(x['pitch'][j])
            d, e, f = np.log(np.array(gaps, float))
            features = [np.log(float(q-s)), f-d, x['p'][j], x['p'][j]-x['p'][j-40],
                        *map(sum, paths(x, j-40, j)), roll, roll > np.pi/3,
                        sum(q-12 <= u <= q for u in a), sum(q-12 <= u <= q for u in b),
                        abs(e-(d+f)/2)]
            post = target(x, j+5)
            prior = target(x, int(s*10)-45)
            local.append((tag, features, post or 0.))
            # Additional annotation screen, after primary scoring.
            if min(gaps) >= D('.01'):
                screened.append(local[-1])
            pre.append((tag, features, prior or 0.))
            low.append((tag, features, -4 if post is None else post))
            high.append((tag, features, 4 if post is None else post))
            if post is not None:
                clear.append(local[-1])
        main.extend(local)
        for i, (t, feat, y) in enumerate(local):
            other = local[(i+len(local)//2) % len(local)]
            moved.append((t, feat[:-1] + [other[1][-1]], y))
    score('screened', screened)
    for name, sample in zip(('post', 'prior', 'rotate', 'low', 'high', 'clear'),
                            (main, pre, moved, low, high, clear)):
        score(name, sample, name == 'post')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
