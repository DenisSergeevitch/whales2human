"""Check both panels from waveforms by a second route, sharing only scenes.py."""
import os
for variable in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[variable] = '1'
import math
import sys
from itertools import product
from pathlib import Path
from collections import Counter
import multiprocessing as mp
import numpy as np

source = Path(__file__).resolve().parent
sys.path.insert(0, str(source))
from scenes import test_scene

F = (560, 1280, 2160)
R = (1040, 1920, 2640)
N = 4080


def connected():
    # Build edges explicitly. Flood-fill each component rather than using union-find.
    graph = {i: set() for i in range(N)}
    for anchor in range(595, 897):
        for x, y in zip(F, R):
            graph[x+anchor].add(y+anchor)
            graph[y+anchor].add(x+anchor)
    assert sum(map(len, graph.values())) == 2*302*3
    by_size = {}
    while graph:
        start = next(iter(graph))
        component = {start}
        queue = [start]
        while queue:
            node = queue.pop()
            for neighbor in graph.pop(node):
                if neighbor not in component:
                    queue.append(neighbor)
                    component.add(neighbor)
        by_size.setdefault(len(component), []).append(sorted(component))
    assert sum(k*len(v) for k, v in by_size.items()) == N
    vectors = {k:np.asarray(v, dtype=int) for k,v in by_size.items()}
    for k, index in vectors.items():
        if k>1:
            assert index.min() >= 1155 and index.max() <= 3536
    return vectors


components = connected()
grid = np.arange(620,851)[:,None,None] + np.arange(-8,8)
grids = [grid + np.array(s)[None,:,None] for s in (F,R)]


def score(y):
    # Work directly with the energy of each 3 x 16 window. No prefix sums.
    normal = np.einsum('ij,ij->i',y[:,:512],y[:,:512])/512
    assert np.all(normal>0)
    def energy(x, ix):
        slots = x[:,ix]
        one = np.sum(np.square(slots),axis=-1)
        return np.amax(one.sum(axis=-1),axis=1)
    raw = np.maximum(energy(y,grids[0]), energy(y,grids[1]))
    z = y.copy()
    for k, index in components.items():
        if k > 1:
            z[:,index] = y[:,index].sum(axis=2,keepdims=True) / math.sqrt(k)
    # All placements of the two test templates must agree in the pooled representation.
    assert np.array_equal(z[:,grids[0]], z[:,grids[1]])
    pooled = energy(z,grids[0])
    return np.column_stack((raw/normal, pooled/normal))


def work(job):
    seed, m, start, cal = job
    result=[]
    for i in range(start,start+20):
        x, _ = test_scene(seed,m,i)
        assert x.dtype == np.float32
        if cal:
            x=x[0:1].astype(np.float64)
        else:
            x=x.astype(np.float64)
            sham=x[5].copy()
            sham[:,1150:3600] = x[0,:,1150:3600]
            x=np.concatenate([x,sham[None,:,:]])
        aligned = x[:, np.arange(4)[:,None], np.arange(N)[None,:] + np.arange(4)[:,None]]
        y=aligned.sum(axis=1)/2.
        if not cal:
            assert np.array_equal(y[:,:512], np.repeat(y[0:1,:512],8,axis=0))
        values=score(y)
        if not cal:
            assert np.array_equal(values[0],values[7])
        result.append(values)
    return np.array(result)


def panel(pool, seed, calibration):
    jobs = [(seed,m,i,calibration) for m in range(4) for i in range(0,1000,20)]
    v=np.concatenate(pool.map(work,jobs,chunksize=1))
    assert np.isfinite(v).all() and len(v)==4000
    return v


def table(x,y):
    bins=Counter(zip(map(bool,x),map(bool,y)))
    return tuple(bins[pair] for pair in [(True,False),(False,True),(True,True),(False,False)])


def main():
    # The graph cannot identify which of eight placements generated the signal.
    lookup = {int(i): tuple(row) for v in components.values() for row in v for i in row}
    for w in range(595, 897):
        signatures = {tuple(lookup[w+d] for d in trio) for trio in product(*zip(F, R))}
        assert len(signatures) == 1
    assert {k: len(v) for k,v in components.items()} == {1:2392, 2:658, 3:124}
    printed = (source/'results.txt').read_text(encoding='utf-8')
    with mp.Pool(3) as pool:
        a = panel(pool, 28471390, True)[:, 0, :]
        thresholds = np.array([sorted(v)[3959] for v in a.T])
        s = panel(pool, 28471391, False)
    votes = s > thresholds
    for k, name in enumerate(('raw', 'fold')):
        v = votes[:, :, k]
        assert np.array_equal(v[:, 0], v[:, 7])
        line = f'{name} cutoff {thresholds[k]:.8f} calibration FP 40'
        assert (a[:,k] > thresholds[k]).sum() == 40
        section = printed.split(line + '\n')[1].split('cutoff')[0].splitlines()
        for case, i in [('P5', 3), ('W2', 5)]:
            gap = np.abs(s[:,i,k]-s[:,i+1,k]).max()
            assert f'{case} max score gap {gap:.6g}' in section
            for key in ['all', '0', '1', '2', '3', 'omit0', 'omit1', 'omit2', 'omit3']:
                block = v if key == 'all' else v.reshape(4,1000,8)[int(key[-1])]
                if key.startswith('omit'):
                    block = np.delete(v.reshape(4,1000,8), int(key[-1]), 0).reshape(-1,8)
                counts = table(block[:,i], block[:,i+1])
                line = ' '.join(map(str, (case, key, *counts, block[:,0].sum())))
                assert line in section, line
            print(name, case, table(v[:, i], v[:, i+1]))
    margin = math.sqrt(math.log(40)/8000)
    assert np.array_equal(votes[:, 5, 1], votes[:, 6, 1])
    assert votes[:, 5, 1].mean() - margin >= .5
    assert votes[:, 0, 1].mean() + margin <= .05
    print('PASS: 36 tables, two cutoffs, score gaps, endpoint controls and 8 placements')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
