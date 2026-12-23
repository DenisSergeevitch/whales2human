"""Check printed cases from original input rows and solve ridge independently."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])


def source(file, pin):
    path = root/file
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(file)
    with path.open() as f:
        return list(csv.DictReader(f))


cases = [s.split() for s in Path(sys.argv[2]).read_text().splitlines() if s.startswith('case ')]
rows = source('S19A/retag.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
starts = [(r['Tag'][2:], F(r['TsTo'])) for r in rows if r['Focal'] == '0.0']


def check_scores(power):
    tag = np.array([v[1] for v in cases])
    data = np.asarray([v[3:] for v in cases], float)
    cue, y = data[:, 0:1], data[:, 1]
    scores = []
    for mode in [0, 1]:
        x = data[:, 4:]
        if mode:
            x = np.hstack([x, cue])
        losses, differences = [], []
        for t in sorted(set(tag)):
            test = tag == t
            a = x[~test]
            sizes = Counter(tag[~test])
            w = np.array([1/sizes[k] for k in tag[~test]])
            w *= len(w)/w.sum()
            mu = np.average(a, axis=0, weights=w)
            sd = np.sqrt(np.average((a-mu)**2, axis=0, weights=w))
            sd[sd < 1e-12] = 1
            X = np.column_stack([np.ones(len(x)), (x-mu)/sd])
            penalty = math.sqrt(10)*np.eye(X.shape[1])[1:]
            beta = np.linalg.lstsq(np.vstack([X[~test]*np.sqrt(w[:, None]), penalty]),
                                   np.r_[y[~test]*np.sqrt(w), np.zeros(len(sd))], rcond=None)[0]
            pred = np.clip(X[test]@beta, 0, 1)
            losses.append(np.mean(abs(pred-y[test])**power))
            differences.append(max(abs(pred-data[test, 2+mode])))
        assert max(differences) < 1e-10
        print('cue', mode, 'score', np.mean(losses), 'max forecast difference', max(differences))
        scores.append(np.mean(losses))
    print('gain', scores[0]-scores[1])


strings = {r['codanum']: r['autovpkcodastr'] for r in source('S58B/codasp.csv',
           '770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b') if r['focal'] == 'True'}
from scipy.io import loadmat

manifest = Path('experiments/translator/sensors.sha256')
assert sha256(manifest.read_bytes()).hexdigest() == '5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35'
sensor = {}
counts = Counter()
for _, tag, i, z, y, *_ in cases:
    r = rows[int(i)-1]
    assert r['Tag'][2:] == tag and r['Focal'] == '1.0'
    if tag not in sensor:
        pin, fn = next(s.split() for s in manifest.read_text().splitlines() if tag in s.split()[1])
        path = root/'S06'/fn
        assert sha256(path.read_bytes()).hexdigest() == pin
        sensor[tag] = loadmat(path, squeeze_me=True, variable_names=['pitch', 'head'])
    k = int(F(r['TsTo'])*10)
    p, h = (sensor[tag][col][k-11:k] for col in ('pitch', 'head'))
    chord = np.sin(np.diff(p)/2)**2 + np.cos(p[:-1])*np.cos(p[1:])*np.sin(np.diff(h)/2)**2
    assert abs(sum(2*np.arcsin(np.sqrt(chord)))-float(z)) < 1e-7
    mixed = len(set(strings[r['codaNUM2018']])) > 1
    assert mixed == float(y)
    counts[mixed] += 1
print('rows', len(cases), 'mixed', counts[True])
check_scores(2)
