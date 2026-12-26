"""Matched perturbations of the same 91 interruptions."""
from itertools import combinations
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys
import numpy as np


def engine():
    path = Path(sys.argv[2])
    expected = '2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9'
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Expected the reviewed T-2909 engine')
    return run_path(str(path.resolve()))


def lag(x, n):
    y = np.zeros_like(x)
    y[n:] = x[:-n]
    return y


def panels(api, a, b, rng):
    offset = round(int(a[0][-1])/2)
    mix = api['mix']
    clean, refs, times = mix(a,b,offset)
    z = rng.standard_normal(clean.shape)*np.sqrt(np.mean(clean**2))
    yield 'clean', clean, refs, times
    for db in [10,0]:
        yield f'noise{db}', clean+z*10**(-db/20), refs, times
    for gain in [.25,.0625]:
        yield f'gain{gain}', *mix(a,b,offset,gain)
    yield 'mono', *mix(a,b,offset,mono=True)
    for n in [1,4]:
        x = clean.copy()
        x[:,1] = lag(x[:,1],n)
        yield f'skew{n}', x, refs, times
    assert len(b[0])>=3
    x = clean.copy()
    t = times[1][1]
    x[t-192:t+192] -= b[1][1]
    yield 'missing', x, refs, times
    for n in [288,1440]:
        yield f'echo{n}', clean+.5*lag(clean,n), refs, times


def main():
    api = engine()
    clips = api['load'](sys.argv[1])
    rng = np.random.default_rng(42025)
    pairs = list(combinations(clips,2))
    by_panel = {}
    for i,j in pairs:
        for name,x,ref,t in panels(api,clips[i],clips[j],rng):
            peaks,s,m = api['detect'](x,ref)
            row = [len(peaks),api['match'](peaks,t)]
            for labels in [s,m]:
                pred = api['spans'](peaks,labels)
                row += [sum(p is not None for p in pred), *api['hits'](pred,t)]
            by_panel.setdefault(name,[]).append(row)
    base = np.array(by_panel['clean'],int)
    print('pairs',len(pairs),'planted',sum(len(clips[k][0]) for p in pairs for k in p))
    for k,method in [(2,'stereo'),(5,'magnitude')]:
        clean = base[:,k+1:k+3]
        survive = clean.copy()
        print(method, 'peaks matched proposed hit both lost gained F1')
        for name, rows in by_panel.items():
            a = np.array(rows,int)
            hit = a[:,k+1:k+3]
            survive &= hit
            f1 = 2*hit.sum()/(clean.size+a[:,k].sum())
            print(name, *a[:,:2].sum(0), a[:,k].sum(), hit.sum(), hit.all(1).sum(),
                  (clean>hit).sum(), (clean<hit).sum(), f'{f1:.4f}')
            if name == 'skew1':
                for clip in clips:
                    keep = [clip not in p for p in pairs]
                    print('omit',clip,'hit delta', (hit-clean)[keep].sum(),
                          'matched',a[keep,1].sum(),'vs',base[keep,1].sum())
            bad = np.where((clean>hit).any(axis=1))[0]
            if len(bad):
                print('first loss',pairs[bad[0]])
        print('survives all',survive.sum(),'of',clean.sum())


if __name__ == '__main__':
    main()
