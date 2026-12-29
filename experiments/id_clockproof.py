"""Enumerate target tuples independently of the clockflex index and recursion."""
from itertools import combinations
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import numpy as np


def cases():
    x = np.array([0., .3999, .88, 1.4299, 2.45, 3.02, 4.5, 6.])
    y = np.delete(x, 3)
    yield 'exact', x, x+12
    yield 'uniform', np.arange(8)*.5, np.arange(8)*.5
    yield 'short', x, y[:-1]
    yield 'busy', x, np.sort(np.r_[y, .101, .211, .222, .238, .3998, .4001, .401])
    yield 'two-origins', x, np.r_[y, y+20]
    yield 'adjacent', x, y + np.array([0,.001,0,0,0,0,0])
    yield 'conflict', x, y + np.array([0,0,0,0,0,.005,-.006])
    z = np.array([0.,2.,4.,6.,8.,10.,12.,13.75])
    for sign in (-1,1):
        yield 'long-prefix', z, np.delete(z,1)*(1+sign*.001)
        for rate in (.00099,.001,.00101,.0015):
            yield 'slope', x, y*(1+sign*rate)
        for direction in (-np.inf, None, np.inf):
            w = y*(1+sign*.001)
            edge = y[-1]+sign*(.002+y[-1]*.001)
            w[-1] = edge if direction is None else np.nextafter(edge,direction)
            yield 'boundary', x, w
    for omit in range(1,7):
        yield 'drop', x, np.delete(x,omit)+800
    rng = np.random.default_rng(3639)
    for k in range(24):
        t = np.r_[0.,np.cumsum(rng.uniform(.15,1.95,7))]
        noisy = t*(1+rng.uniform(-.002,.002))+rng.normal(0,.0005,8)
        mix = np.r_[np.delete(noisy,1+k%6),rng.uniform(0,t[-1],k%5)]
        yield 'generated', t+1000, np.sort(mix)+20
    for n in (63,64,65):
        yield 'word', x, np.r_[np.arange(n)*.001, y+30]


def direct(windows, target, capped):
    starts, elapsed = windows
    if not len(starts) or len(target)<7:
        return set()
    offset = len(target)-7 if len(target)>14 else 0
    if offset:
        assert target[offset-1]-target[0]<.1 and target[offset]-target[offset-1]>20
    paths = np.array(list(combinations(range(offset,len(target)),7)))
    v = target[paths[:,1:]]-target[paths[:,:1]]
    origins = set()
    for i, times in zip(starts,elapsed):
        for keep in combinations(range(6),5):
            u = times[[*keep,6]]
            lower = np.maximum(-.001, ((v-u-.002)/u).max(axis=1))
            upper = np.minimum(.001, ((v-u+.002)/u).min(axis=1))
            valid = lower<=upper
            if capped:
                limits = 3*np.diff([0,*[k+1 for k in keep],7])
                valid &= (np.diff(paths,axis=1)<=limits).all(axis=1)
            origins.update((int(i),int(j)) for j in paths[valid,0])
    return origins


def check(folder, exe, capped=False):
    scan = runpy.run_path(str(folder/'id_clockflex.py'))['scan']
    windows = runpy.run_path(str(folder/'broken_clocks.py'))['windows']
    tests = empty = origins = 0
    for name,x,y in cases():
        for direction,(a,b) in enumerate(((x,y),(y,x))):
            source = windows(a,8) if len(a)>=8 else (np.empty(0,int),np.empty((0,7)))
            expected = direct(source,b,capped)
            actual = scan(exe,source,b)
            if actual != expected:
                raise AssertionError((name,tests,direction,expected-actual,actual-expected))
            if name=='word' and not direction:
                assert actual=={(0,len(b)-7)}
            tests += 1
            empty += int(not expected)
            origins += len(expected)
    assert 0<empty<tests
    print(tests,'directional comparisons,',empty,'empty,',origins,'total origins')


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
    with tempfile.TemporaryDirectory() as temp:
        exe = Path(temp)/'scan'
        subprocess.run(['c++','-std=c++17','-O3',folder/'id_clockflex.cpp','-o',exe],check=True)
        check(folder,exe)
        subprocess.run(['c++','-std=c++17','-O3','-DCAP',folder/'id_clockflex.cpp','-o',exe],check=True)
        check(folder,exe,True)
