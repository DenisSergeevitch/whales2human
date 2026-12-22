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


def disputed(tags):
    # Post hoc review check. Remove a competing wearer credit before
    # forming either histories or outcomes. Keep all nonwearer rows.
    pool = defaultdict(list)
    for tag, rows in tags.items():
        for _, r in rows:
            if r['Focal'] != '1.0':
                continue
            n = int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{i}'] or '0') for i in range(1, min(n, 41)))
            if not gaps or len(gaps) != n-1 or min(gaps) <= 0:
                continue
            pool[(r['Date'][-4:], tag[:3], n)].append((tag, r, gaps))
    excluded = set()
    for rows in pool.values():
        for tag, r, gaps in rows:
            if any(tag != other and all(abs(a-b) < D('.002') for a, b in zip(gaps, g))
                   for other, _, g in rows):
                excluded.add(id(r))
    return excluded


def sources(root, screen=False):
    path = verify(root/'S19A/retag.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    tags = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            tags[r['Tag'][2:]].append((D(r['TsTo']), r))
    if screen:
        drop = disputed(tags)
        for tag in TAGS:
            before = len(tags[tag])
            tags[tag] = [(t, r) for t, r in tags[tag] if id(r) not in drop]
            print('disputed removed', tag, before-len(tags[tag]))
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
            preds.append(np.clip(p, 0, 1))
        slopes.append(beta[-1])
        err = [np.mean((pred - y[test])**2) for pred in preds + [np.zeros(test.sum())]]
        losses.append(err)
        if main:
            print(t, test.sum(), ' '.join(f'{v:.8f}' for v in err),
                  'cue slope', round(beta[-1], 8))
    gains = np.subtract(*np.array(losses).T[:2])
    # Score omissions with the original predictions held fixed.
    for tag, gain in zip(sorted(set(tags)), gains):
        by_cue = [[answer for t, z, answer in events if t == tag and z[-1] == flag]
                  for flag in (0, 1)]
        print('date', label, tag, 'unexposed exposed',
              *(f'{sum(v)}/{len(v)}' for v in by_cue), 'gain omitting date',
              f'{(gains.sum()-gain)/(len(gains)-1):+.8f}')
    boot = np.random.default_rng(670).choice(gains, (10000, len(gains))).mean(1)
    print(label, len(y), len(gains), 'history added zero',
          np.round(np.mean(losses, 0), 8), 'gain slope', round(gains.mean(), 8),
          round(np.mean(slopes), 8), '95%', np.round(np.quantile(boot, [.025, .975]), 8),
          'worst omission', round((gains.sum() - gains.max())/(len(gains)-1), 8))


def run(root, screen=False):
    sample = defaultdict(list)
    for tag, x, _, a, b, end in sources(root, screen):
        p = x['p']
        local = []
        for s in a:
            if s < 15 or float(s)+10 >= end or any(s-1 <= t <= s for t in b):
                continue
            gap = min((t-s for t in b if t > s), default=D('Infinity'))
            if gap < D('.3'):
                continue
            i = int(s*10)
            delta = p[i:i+86] - p[i-10:i+76]
            v = delta[0]
            if abs(v) < .1:
                continue
            opp = delta[1:] * v < 0
            possible = np.flatnonzero(np.convolve(opp.astype(int), np.ones(5), 'valid') == 5)
            # Tick time measured from the actual onset, not its rounded tick.
            flip = D(i+int(possible[0])+1)/10-s if len(possible) else D('Infinity')
            alt = next((D(j)/10-s for j in range(i+1, i+82)
                        if all((p[t]-p[t-10])*v < 0 for t in range(j, j+5))), D('Infinity'))
            assert flip == alt
            cue = any(D('.2') <= s-u <= 2 for u in a)
            elapsed = min([s-u for u in b if u < s]+[D(15)])
            z = [v, abs(v), v-(p[i-10]-p[i-20]), p[i], float(elapsed),
                 sum(s-15 <= u < s for u in b), cue]
            if gap <= 8 and abs(gap-flip) <= D('.1'):
                print('tie', tag)
                continue
            obs = (tag, z, int(gap <= 8 and gap < flip))
            sample['including absence'].append(obs)
            if gap <= 8:
                local.append(obs)
        sample['returned'].extend(local)
        for i, (t, z, y) in enumerate(local):
            other = local[(i+len(local)//2) % len(local)]
            sample['rotate'].append((t, z[:-1]+[other[1][-1]], y))
    for name, events in sample.items():
        flags = [set(t for t, z, y in events if z[-1] == c) for c in (0, 1)]
        print(name, 'paired dates', len(flags[0] & flags[1]), 'wins/rows by cue',
              [(sum(y for _, z, y in events if z[-1] == c),
                sum(z[-1] == c for _, z, y in events)) for c in (0, 1)])
        score(name, events, name == 'returned')


if __name__ == '__main__':
    print('Original analysis')
    run(Path(sys.argv[1]))
    print('Post hoc sensitivity excluding disputed wearer credits')
    run(Path(sys.argv[1]), screen=True)
