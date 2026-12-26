"""Cross-channel planted-copy tests and joint phase changes, seven positions."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, product, permutations
from pathlib import Path
import runpy

import numpy as np


reader_path = Path(__file__).with_name('seven_repetition.py')
checksum = 'b1978dd1fb93065d4194762ba378e301a8435ae24cb01dc3843f85692199a378'
if not __debug__ or reader_path.is_symlink() or sha256(reader_path.read_bytes()).hexdigest()!=checksum:
    raise ValueError('Check reader version or flags')
api = runpy.run_path(str(reader_path))
clips,metrics,features,matrices,unit = (api[k] for k in ('clips','metrics','features','matrices','unit'))
pairs = list(combinations(range(7),2))
R = api['SORTS']
I = np.arange(7)
left,right = np.array(pairs).T
SIX = np.array(list(permutations(range(6))))


def statistic(v):
    ref = v[0]
    best = R[v>=max(v)-1e-12]
    return int(sum(v>=ref-1e-12)),int(min((best==I).sum(axis=1))),round(float(ref-v.mean()),8)


def subsets(values):
    out = []
    for omit in I:
        x = I[I!=omit]
        a,b = np.triu_indices(6,1)
        if values.ndim==2:
            scores = values[x,x[SIX]].mean(axis=1)
        else:
            scores = values[x[a],x[b],x[SIX[:,a]],x[SIX[:,b]]].mean(axis=1)
        out.append(int(sum(scores>=scores[0]-1e-12)))
    return out


def describe(m):
    return [metrics(z) for z in [m[-1],(m[2]+m[3])/2,(m[4]+m[5])/2]]


def same_channel(raw,audio,times,root):
    m = matrices(features(raw),'phase')
    print('observed full, same, other',describe(m))
    print('first omitted',subsets(m[0])[0],subsets(m[-1])[0])
    c = m[-1]
    print('better swaps',[(i+1,j+1) for i,j in pairs if c[i,i]+c[j,j]<c[i,j]+c[j,i]])
    overlap = times[2:]-times[:2]-45*60
    print('shared samples +24 D vs -21 L',np.maximum(0,1200-abs(overlap)).sum(axis=1))
    here = Path(__file__).parent
    verify = api['verify']
    reader = here/'burst_input.py'
    verify(reader,api['READER'])
    tools = runpy.run_path(str(reader))
    text = verify(here/'sensor-shape.sha256',api['PIN']).decode()
    pins = {f:key for key,f in map(str.split,text.splitlines())}
    path = root/(api['A']+'.xls')
    row = tools['cells'](tools['workbook'](verify(path,pins[path.name])))[7]
    delta = times[2]-np.array([round(row[k]*60000) for k in sorted(row) if k>=4])
    print('AL marks in earlier background',
          [sum(-u*60<=-x<1200-u*60 for x in delta) for u in range(21,25)])
    def rms(x):
        return np.sqrt((x*x).mean(axis=-1,keepdims=True))
    for offset in (-21,-22,-23,-24):
        noise = clips(audio,times,offset)[2:]
        for other in (False,True):
            for delay,amp in ((0,0),(30,.5),(30,-.5),(180,.5),(180,-.5)):
                base = raw[:2][::-1] if other else raw[:2]
                source = base.copy()
                if delay:
                    source[:,:,delay:] += amp*base[:,:,:-delay]
                rows = []
                for shift in I:
                    v = np.roll(source,shift,axis=1)
                    x = raw.copy()
                    x[2:] = noise+v*(rms(noise)/rms(v))
                    m = matrices(features(x),'phase')
                    rr = (I+shift)%7
                    ordered = [a[:,rr] for a in m]
                    rows.append(describe(ordered))
                stats = np.asarray(rows)
                passes = (stats[:,:,0]<=50)&(stats[:,:,3]>=5)
                print('background, opposite source, tap, amplitude',offset,other,delay,amp,
                      'pass full same other',passes.sum(axis=0).tolist())
                if offset==-21 and not other and not delay:
                    print('planted opposite ranks',stats[:,2,0].astype(int).tolist(),
                          'mutual',stats[:,2,3].astype(int).tolist())


def phase_pairs(v):
    # v has dimensions view, position and 240 samples. Compare changes i to j
    # with changes k to l. Use reverse orientation by conjugating the latter.
    f = np.fft.rfft(v*np.hanning(240),n=256,axis=-1)[...,9:69]
    z = unit(f)
    q = z[:,left]*z[:,right].conj()
    out = []
    for x,y in api['PAIR']:
        grid = np.zeros((7,7,7,7))
        for reverse in (False,True):
            v = q[x,:,None]*(q[y,None] if reverse else q[y,None].conj())
            peaks = abs(np.fft.fft(v,2048,axis=-1)).max(axis=-1)/60
            a,b = (right,left) if reverse else (left,right)
            grid[left[:,None],right[:,None],a,b] = peaks
        out.append(grid)
    return out+[np.mean(out[2:],axis=0)],f


def rivals(f):
    power = abs(f)**2
    en = np.argsort(np.argsort(power.sum(axis=-1),axis=1),axis=1)
    log = np.log(power)
    log -= log.mean(axis=-1,keepdims=True)
    log /= np.linalg.norm(log,axis=-1,keepdims=True)
    energy = np.mean([-abs(en[i,:,None]-en[j,None]) for i,j in api['PAIR'][2:]],axis=0)
    shape = np.mean([log[i]@log[j].T for i,j in api['PAIR'][2:]],axis=0)
    return metrics(energy),metrics(shape)


def compare(audio,times):
    for offset,d,l in [(-1,d,l) for d,l in product(range(-1,2),repeat=2)]+[
            (offset,0,0) for offset in (-21,3,24)]:
        raw = clips(audio,times,offset,d,l)[:,:,:240]
        mats,f = phase_pairs(raw)
        results = []
        for m in mats:
            values = m[left,right,R[:,left],R[:,right]].mean(axis=1)
            results.append(statistic(values))
        print('phase change',offset,d,l,*results)
        if d==l==0:
            print('rivals',rivals(f),'combined ranks after omissions',subsets(mats[-1]))


def main():
    parser = ArgumentParser()
    parser.add_argument('data',type=Path)
    parser.add_argument('--decoder',type=Path,required=True)
    opt = parser.parse_args()
    audio,times = api['access'](opt.data,opt.decoder)
    same_channel(clips(audio,times,-1),audio,times,opt.data)
    compare(audio,times)


if __name__=='__main__':
    main()
