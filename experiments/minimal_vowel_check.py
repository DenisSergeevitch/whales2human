"""Recount all primary edges directly at the #1312 source locators."""
import csv
import math
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean

from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spectral_entry as entry
from spectral_change import rows


def distances(x, y):
    return [math.sqrt(mean((p-q)**2 for p, q in zip(x[k], y[k]))) for k in range(1, 6)]


def check(root, path):
    with path.open(newline='') as stream:
        selected = [e for e in csv.DictReader(stream)
                    if e['agree'] == 'True' and float(e['gap']) <= 10 and float(e['dur']) <= 20
                    and float(e['depth']) <= 5 and float(e['pitch']) <= 15]
    cases = [(int(e['left']), int(e['right'])) for e in selected if e['labels'] == 'ai']
    assert set(cases) == {(1683, 1717), (1691, 1721), (1701, 1717),
                          (1701, 1721), (1712, 1721), (1722, 1717)}
    with entry.checked(root, entry.TIMES).open(newline='') as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    rec = {i: r for i, r in raw.items() if r['REC'] == raw[1683]['REC']}
    manual = entry.table(root, 'codamd.csv')
    auto = entry.table(root, 'codasp.csv')
    sensor = loadmat(entry.checked(root, 'S06/sw15_085aprh10.mat'),
                     variable_names=['p', 'pitch', 'fs'], squeeze_me=True)
    assert sensor['fs'] == 10
    spectra = defaultdict(dict)
    for r in rows(root, 'clickspec.csv'):
        key, pos = r.pop('codanum'), int(r.pop('clicknum'))
        logs = [math.log(float(v)) for hz, v in r.items() if 1000 <= float(hz) < 10000]
        center = mean(logs)
        spectra[key][pos] = [v-center for v in logs]
    start = {i: Decimal(r['TsTo']) for i, r in rec.items()}
    gaps = {i: [Decimal(r[f'ICI{k}']) for k in range(1, int(float(r['nClicks'])))]
            for i, r in rec.items()}
    end = {i: start[i]+sum(gaps[i]) for i in rec}
    seen, valid, isolated = set(), set(), set()
    for i, j in cases:
        for index, label in [(i, 'a'), (j, 'i')]:
            if index in seen:
                continue
            seen.add(index)
            r = rec[index]
            key = r['codaNUM2018']
            m, a = manual[key][1], auto[key][1]
            assert m['handv'] == a['autovbycoda'] == label
            assert m['whale'] == r['Name'] == 'FORK' and m['codatype'] == '1+1+3'
            assert len(gaps[index]) == 4 and r['Focal'] == '1.0' and r['Whale'] == '1'
            overlap = [k for k in rec if k != index and start[k] <= end[index]
                       and end[k] >= start[index]]
            if not overlap:
                isolated.add(index)
            lag = min(t for t in start.values() if t > start[index])-end[index]
            if Decimal('.4') < lag <= Decimal('6.4'):
                valid.add(index)
            print(index, label, 'overlap', overlap, 'next ms', round(lag*1000, 3))

    for edge in selected:
        i, j = int(edge['left']), int(edge['right'])
        if i not in rec or j not in rec:
            continue
        keys = [rec[k]['codaNUM2018'] for k in (i, j)]
        if any(manual[k][1]['codatype'] != '1+1+3' for k in keys):
            continue
        diff = [1000*(x-y) for x, y in zip(gaps[i], gaps[j])]
        assert abs(float(max(map(abs, diff)))-float(edge['gap'])) < .00001
        assert abs(float(abs(sum(diff)))-float(edge['dur'])) < .00001
        if edge['labels'] == 'ai':
            for field, scale, limit in [('p', 1, 5), ('pitch', 180/math.pi, 15)]:
                x = sensor[field]
                u, v = int(start[i]*10), int(start[j]*10)
                assert abs(abs(x[u]-x[v])*scale-float(edge['depth' if field == 'p' else field])) < 1e-6
                assert all(abs(x[u+s]-x[v+t])*scale <= limit for s in (-1, 0, 1) for t in (-1, 0, 1))
        d = distances(*(spectra[k] for k in keys))
        assert abs(math.sqrt(mean(v*v for v in d[:3]))-float(edge['rms'])) < 1e-8
        print(i, j, edge['labels'], 'RMS', *(round(v, 3) for v in d))
    print('both isolated', sum({i, j} <= isolated for i, j in cases))
    print('both in time', sum({i, j} <= valid for i, j in cases))
    print('disjoint choices', sum(len(set(a+b)) == 4 for a, b in combinations(cases, 2)))


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
