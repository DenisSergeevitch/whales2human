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


spec = {}
for r in source('S182C/clickspec.csv', 'f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60'):
    k, j = r.pop('codanum'), int(r.pop('clicknum'))
    if j <= 3:
        spec[k, j] = [float(v) for freq, v in r.items() if 2000 <= float(freq) <= 16000]


def distance(code, idx):
    a, b = spec[code, 1], spec[code, idx]
    return 1-math.fsum(x*y for x, y in zip(a, b))/(math.hypot(*a)*math.hypot(*b))


for _, tag, pair, z, y, p, q, d12, t12, prev12, prevt, prev13, *rest in cases:
    a, b = [rows[int(v)-1] for v in pair.split(',')]
    assert a['Tag'][2:] == b['Tag'][2:] == tag and a['Focal'] == b['Focal'] == '1.0'
    s, t = F(a['TsTo']), F(b['TsTo'])
    assert any(tag == u and s < time < t for u, time in starts) == int(z)
    for r, x, v in [(a, prev12, prev13), (b, d12, y)]:
        assert abs(distance(r['codaNUM2018'], 2)-float(x)) < 1e-12
        assert abs(distance(r['codaNUM2018'], 3)-float(v)) < 1e-12
print('checked openings', len(cases)*2, 'paired rows', len(cases))
check_scores(1)
