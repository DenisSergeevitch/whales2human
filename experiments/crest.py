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
            preds.append(np.clip(p, 0, 1))
        slopes.append(beta[-1])
        err = [np.mean((pred - y[test])**2) for pred in preds + [np.zeros(test.sum())]]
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
    results = defaultdict(list)
    for tag, x, rows, a, b, end in sources(root):
        m = x['Mw']
        magnetic = np.arcsin(np.clip(m[:, 0]/np.linalg.norm(m, axis=1), -1, 1))
        elev = -x['pitch']
        reversed_angle, mirrored = -elev, -magnetic
        p = x['p']
        # Added after the planned fits. Rotation sign and elevation sign
        # differ. Check raw pitch against increasing pressure over one second.
        stop = int(end*10)
        change = p[10:stop]-p[:stop-10]
        raw = x['pitch'][5:stop-5]
        ok = np.isfinite(change+raw) & (abs(change) > .4)
        print('pressure check', tag, ok.sum(), round(np.corrcoef(change[ok], raw[ok])[0, 1], 4))
        for prev, s in zip(b, b[1:]):
            if s < 20 or float(s)+1 >= end or not 2 <= s-prev <= 12:
                continue
            k = int(10*prev)
            mark = any(D('.5') <= s-u <= D('1.5') for u in a)
            # Added after the first run. Truncate cue availability at
            # the first sensor tick of the outcome, holding its start fixed.
            cutoff = D(int(s*10)-5)/10
            strict = any(s-D('1.5') <= u <= cutoff for u in a)
            past = any(D('2.5') <= s-u <= D('3.5') for u in a)
            for name, sig, offset, cue in [
                ('strict', elev, 0, strict), ('strict raw', reversed_angle, 0, strict),
                ('post', elev, 0, mark), ('earlier', elev, 20, mark),
                ('cue shift', elev, 0, past), ('reverse', reversed_angle, 0, mark),
                ('magnetic', magnetic, 0, mark), ('mirror', mirrored, 0, mark)
            ]:
                j = int(s*10)-5-offset
                hist = sig[j-160:j-9]
                dif = np.diff(hist)
                # For the retrospective earlier window the known previous
                # onset can fall after its cutoff. Do not sample future angles.
                anchor = min(k, j)
                z = [p[j], p[j]-p[j-40], hist.std(), abs(dif).sum(),
                     (dif[:-1]*dif[1:] < 0).sum(), sig[j], sig[j]-sig[j-2],
                     float(s-prev)-.5-offset/10, sig[anchor],
                     sig[anchor]-sig[anchor-2], cue]
                rise, fall = np.rad2deg(np.diff(sig[j:j+5:2]))
                y = int(rise > .25 and fall < -.25)
                assert y == (min(sig[j+2]-sig[j], sig[j+2]-sig[j+4]) > np.pi/720)
                results[name].append((tag, z, y))
    for name, events in results.items():
        print(name, 'all crests, exposed, exposed crests',
              sum(y for _, _, y in events), sum(z[-1] for _, z, _ in events),
              sum(y for _, z, y in events if z[-1]))
        score(name, events, name == 'post')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
