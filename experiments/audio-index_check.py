"""Reconstruct the timing graph, use a direct DFT and solve a cost matrix."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from soundfile import SoundFile
import xlrd


def verify(folder, manifest):
    assert sha256(manifest.read_bytes()).hexdigest() == 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
    marks = {}
    for line in manifest.read_text().splitlines():
        digest, f = line.split()
        p = folder/f
        assert sha256(p.read_bytes()).hexdigest() == digest
        if p.suffix == '.xls':
            sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                n, role, _, _, *values = sheet.row_values(i)
                t = np.rint([60000*v for v in values if v != '']).astype(int)
                if len(t) == n and role in {0,1} and all(t[1:] > t[:-1]):
                    marks[p.stem, i+1] = t

    network = defaultdict(set)
    for a, u in marks.items():
        if '140a' not in a[0] or len(u) < 4:
            continue
        for b, v in marks.items():
            if '140b' not in b[0] or len(u) != len(v):
                continue
            if np.all(abs(np.diff(v-u)) <= 120):
                network[a].add(b)
                network[b].add(a)
    groups = defaultdict(dict)
    for a, edges in network.items():
        if '140a' in a[0] and len(edges) == 1:
            b, = edges
            if len(network[b]) == 1:
                groups[a[0], b[0]][a,b] = marks[b][0]-marks[a][0]

    basis = np.exp((-2j*np.pi/256)*np.outer(np.arange(240), np.arange(9, 69)))

    def extract(key, delay):
        out = []
        with SoundFile(folder/(key[0]+'.flac')) as f:
            assert f.channels == 1 and f.samplerate == 60000
            for onset in marks[key][:3]:
                f.seek(int(onset)+delay)
                out.append(np.abs(f.read(240) @ basis)**2)
        return np.array(out)

    def compare(a, b):
        cost = cdist(a, b, metric='cosine')
        i,j = linear_sum_assignment(cost)
        # All fitted optima are unique. Any runner-up omits at least one chosen edge.
        for p,q in zip(i,j):
            alt = cost.copy()
            alt[p,q] = np.inf
            assert alt[linear_sum_assignment(alt)].sum() > cost[i,j].sum()+1e-10
        energy = np.column_stack([a.sum(1), b.sum(1)])
        assert np.all(np.diff(np.sort(energy, axis=0), axis=0) > 0)
        ranked = np.argsort(energy, axis=0)
        return int(all(i == j)), int(all(ranked[:,0] == ranked[:,1])), ''.join(map(str, j+1))

    total = {}
    for pair, offsets in groups.items():
        if len(offsets) < 4:
            continue
        count = np.zeros(5, int)
        for key, dt in offsets.items():
            if abs(dt-np.median([v for k,v in offsets.items() if k != key])) > 900:
                continue
            ok, rank, order = compare(*(extract(k, 0) for k in key))
            late, _, _ = compare(*(extract(k, 720) for k in key))
            clean = all(np.min(abs(marks[k][:3,None]-u)) > 300 for k in key
                        for q,u in marks.items() if q[0] == k[0] and q != k)
            count += [1, ok, rank, late, int(clean)]
            print('case', *key[0], *key[1], order, ok, rank, late, int(clean))
        total[pair] = count.tolist()
    print('paired, shape, energy, late, isolated', total)
    assert total == {('sw140a_Coda_15','sw140b_Coda_19'): [9,4,3,4,9],
                     ('sw140a_Coda_16','sw140b_Coda_21'): [13,6,7,6,13]}


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(__file__).with_name('sensor-shape.sha256'))
