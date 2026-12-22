"""Independent reconstruction from integer PCM and direct Fourier sums."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile
import xlrd


def checked_files(root, folder):
    # Pin only these 13 pairs. Other studies can extend either manifest.
    clips = {'sw140a': (2, 3, 15, 16), 'sw143a': range(1, 10)}
    for name, suffix, expected in [
        ('inputs.sha256', 'xls', '20e9192f503a153608cb09eec3ba76121dcad974d96c5ac05feadc8c91e9fb3e'),
        ('may-audio.sha256', 'flac', '3e414f2cf2058322430dc6cc76656b37123683143391fa65100ca3bc830bdd23'),
    ]:
        wanted = {f'S04/{tag}_Coda_{i}.{suffix}' for tag in clips for i in clips[tag]}
        rows = []
        for line in (folder/name).read_text(encoding='utf-8').splitlines():
            fields = line.split()
            if len(fields) == 2 and fields[1] in wanted:
                rows.append((fields[1], fields[0]))
        rows.sort()
        canonical = ''.join(f'{h}  {rel}\n' for rel, h in rows)
        if sha256(canonical.encode()).hexdigest() != expected:
            raise ValueError(f'Changed or missing S04 entries in {name}')
        for rel, digest in rows:
            path = root / Path(rel).name
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(path)
            yield path


def read(directory, manifests):
    paths = set(checked_files(directory,manifests))
    assert len(paths)==26
    freqs = [i for i in range(129) if 2000<=i*60000/256<=16000]
    matrix = np.exp((-2j*np.pi/256)*np.outer(freqs,np.arange(240)))
    def sample(t):
        wave.seek(t)
        return wave.read(240,dtype='int32').astype(float)/2**31

    for path in sorted(p for p in paths if p.suffix=='.xls'):
        audio = path.with_suffix('.flac')
        assert audio in paths
        tab = xlrd.open_workbook(str(path)).sheet_by_index(0)
        with soundfile.SoundFile(audio) as wave:
            assert wave.channels==1 and wave.samplerate==60000
            for i in range(1,tab.nrows):
                values = tab.row_values(i)
                marks = [round(60000*q) for q in values[4:] if q!='']
                if len(marks)!=values[0] or values[1] not in (0,1):
                    continue
                if any(t+1200>u for t,u in zip(marks,marks[1:])):
                    continue
                for n in (3,4):
                    times = marks[:n]
                    if len(times)<n or min(times)<1200 or max(times)>len(wave)-1200:
                        continue
                    x = np.array([sample(t) for offset in (0,960) for t in (u-offset for u in times)])
                    if np.any(np.max(np.abs(x),axis=1)==0):
                        continue
                    mag = np.abs(matrix@x.T).T.reshape(2,n,-1)
                    yield path.stem, n, (times[-1]+240,i+1,times[0]-960,int(values[1]),
                                         mag[0],times)


def series(row):
    from math import fsum, log, sqrt
    _,_,_,_,mag,ticks = row
    a,b,c = [list(v) for v in mag[:3]]
    freqs = [j*60000/256 for j in range(9,69)]
    if len(mag)==4:
        u,v,w,x = map(fsum,mag)
        return [('gain',[log(u),log(v),log(w),(ticks[1]-ticks[0])/60000,
                         (ticks[2]-ticks[1])/60000,u<v<w,v<w,x>max(u,v,w)])]
    l = next(j for j,q in enumerate(freqs) if q>=7000)
    r = next(j for j,q in enumerate(freqs) if q>9000)
    def estimate(x, low=0, high=20000):
        def mass(z):
            return fsum(v for h,v in zip(freqs,z) if low<=h<=high and (h<7000 or h>9000))
        return fsum(x[l:r])*mass(c)/mass(x)
    out = [('band',[estimate(b,6000,10000),(r-l)*(c[l-1]+c[r])/2,
                    estimate(b),estimate(a,6000,10000),fsum(c[l:r])])]
    def sd(v):
        mu = fsum(x*y for x,y in zip(v,freqs))/fsum(v)
        return sqrt(fsum(x*(y-mu)**2 for x,y in zip(v,freqs))/fsum(v))
    peaks = [freqs[z.index(max(z))] for z in (a,b,c)]
    maxima = sorted([v for u,v,w in zip(b,b[1:],b[2:]) if v>u and v>w],reverse=True)
    if len(maxima)>=2:
        out.append(('peak',[*peaks[:2],sd(a),sd(b),log((ticks[1]-ticks[0])/60000),
                            maxima[1]/maxima[0],abs(peaks[2]-peaks[1])>=2000]))
    return out


def rerun(name,x,y):
    def evaluate(cols,rotate=False):
        v,w = x[:,cols],y[:,cols].copy()
        if rotate:
            k = len(w)//2
            w[:,-1] = np.r_[w[k:,-1],w[:k,-1]]
        scale = np.maximum(v.std(0),1e-14)
        def design(mat):
            return np.c_[np.ones(len(mat)),(mat-v.mean(0))/scale]
        penalty = np.diag([0]+[np.sqrt(10)]*len(cols))
        coef = np.linalg.pinv(np.vstack([design(v),penalty]))@np.r_[x[:,-1],np.zeros(len(penalty))]
        return (np.clip(design(w)@coef,0,1)-y[:,-1])**2, coef[-1]
    if name=='band':
        return np.abs(y[:,:-1]-y[:,-1,None])
    basic=list(range(5))
    loss, slope=evaluate(basic+[5])
    print('slope',slope)
    out = [loss,evaluate(basic)[0]]
    if name=='gain':
        out.append(evaluate(basic+[6])[0])
    return np.column_stack(out+[evaluate(basic+[5],True)[0]])


def verify(root,manifests):
    trials = defaultdict(list)
    for file,n,row in read(root,manifests):
        trials[n,file].append(row)
    panels=defaultdict(list)
    for (n,file),group in sorted(trials.items()):
        pending = sorted(group,key=lambda r:r[:2])
        while pending:
            first = pending.pop(0)
            for name,x in series(first):
                panels[file[2:5],name].append(x)
            pending = [r for r in pending if r[2]>=first[0]]
    for (day,name),rows in sorted(panels.items()):
        train = panels['143' if day=='140' else '140',name]
        scores = rerun(name,np.asarray(train,float),np.asarray(rows,float)).mean(0)
        print(day,name,len(rows),*np.round(scores,9))


if __name__=='__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent)
