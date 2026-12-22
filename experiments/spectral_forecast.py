"""Three spectral forecasts on raw May recordings. Selection follows T-803."""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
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


class Row(NamedTuple):
    file: str
    index: int
    role: int
    start: int
    end: int
    peak: float
    signal: np.ndarray
    gaps: np.ndarray


def files(root, folder):
    return sorted({p.stem for p in checked_files(root, folder)})


def spectrum(samples):
    # One 4 ms window from each of three marks. Band bins 9 through 68.
    return abs(np.fft.rfft(samples, n=256, axis=1))[:,9:69]


def openings(root, stem, count):
    wave, fs = sf.read(root/(stem+'.flac'))
    assert fs==60000 and wave.ndim==1
    sheet = xlrd.open_workbook(str(root/(stem+'.xls'))).sheet_by_index(0)
    for i in range(1,sheet.nrows):
        n, role, _, _, *marks = sheet.row_values(i)
        t = [round(fs*v) for v in marks if v!='']
        if role not in (0,1) or len(t)!=n or n<count or min(np.diff(t))<1200:
            continue
        t = t[:count]
        if t[0]<1200 or t[-1]+1200>len(wave):
            continue
        pulse = np.stack([wave[q:q+240] for q in t])
        prior = np.stack([wave[q-960:q-720] for q in t])
        if min(abs(pulse).max(1).min(),abs(prior).max(1).min())<=0:
            continue
        yield Row(stem,i+1,int(role),t[0]-960,t[-1]+240,abs(pulse).max(),
                  spectrum(pulse),np.diff(t)/fs)


def select(rows):
    end = defaultdict(int)
    for r in sorted(rows,key=lambda q:(q.file,q.end,q.index)):
        if r.start>=end[r.file]:
            end[r.file]=r.end
            yield r


F = np.arange(9,69)*60_000/256
HIDDEN = (F >= 7000) & (F <= 9000)
SIDE = ~HIDDEN & (F >= 6000) & (F <= 10000)


def features(name, row):
    mag = row.signal
    a,b,c = mag[:3]
    sums = mag.sum(axis=1)
    if min(sums)<=0:
        return
    if name=='band':
        if min(a[SIDE].sum(),b[SIDE].sum())<=0:
            return
        def fill(ref, sample):
            return ref[HIDDEN].sum()*c[sample].sum()/ref[sample].sum()
        line = np.interp(F[HIDDEN], F[~HIDDEN], c[~HIDDEN]).sum()
        return [fill(b,SIDE),line,fill(b,~HIDDEN),fill(a,SIDE)],c[HIDDEN].sum()
    if name=='peak':
        tops = sorted(b[1:-1][(b[1:-1]>b[:-2]) & (b[1:-1]>b[2:])])
        if len(tops)<2:
            return
        peaks = F[np.argmax(mag,axis=1)]
        unit = mag/sums[:,None]
        width = np.sqrt(((F-(unit@F)[:,None])**2*unit).sum(1))
        x = [*peaks[:2],*width[:2],np.log(row.gaps[0]),tops[-2]/tops[-1]]
        return x,abs(peaks[2]-peaks[1])>=2000
    rises = sums[0]<sums[1]<sums[2]
    x = [*np.log(sums[:3]),*row.gaps[:2],rises,sums[1]<sums[2]]
    return x,sums[3]>max(sums[:3])


def ridge(u,y,v,indices):
    x, z = u[:,indices],v[:,indices]
    avg, sd = x.mean(0),x.std(0)
    sd[sd==0]=1
    x, z = (x-avg)/sd,(z-avg)/sd
    w = np.linalg.solve(x.T@x+10*np.eye(len(indices)),x.T@(y-y.mean()))
    return (z@w+y.mean()).clip(0,1),w[-1]


def predictions(name, train, test):
    if name=='band':
        return test[:,:-1]
    u,y,v = train[:,:-1],train[:,-1],test[:,:-1]
    base = list(range(5))
    ref,_ = ridge(u,y,v,base)
    more = base+[5]
    forecast,slope = ridge(u,y,v,more)
    print('new coefficient, count flags or ratios >0',round(slope,8),int(sum(v[:,5]>0)))
    values=[forecast,ref]
    if name=='gain':
        values.append(ridge(u,y,v,base+[6])[0])
    rotated=v.copy()
    rotated[:,5] = np.roll(v[:,5],-(len(v)//2))
    values.append(ridge(u,y,rotated,more)[0])
    return np.column_stack(values)


def compare(name, day, train, test, detail):
    rows,values = test
    truth = values[:,-1]
    files = np.array([r.file for r in rows])
    print(name,day,'n, clips',len(rows),len(set(files)))
    if name!='band':
        print('positives',int(sum(truth)))
    pred = predictions(name,train[1],values)
    error = abs(pred-truth[:,None])
    if name!='band':
        error **= 2
    def loss(label,keep):
        if any(keep):
            print(label,sum(keep),*(f'{t:.9f}' for t in error[keep].mean(0)))
    loss('primary',[True]*len(rows))
    loss('wearer',[r.role==1 for r in rows])
    loss('other',[r.role==0 for r in rows])
    loss('below .999',[r.peak<.999 for r in rows])
    diff = error[:,1:] - error[:,0,None]
    omits = np.array([diff[files!=f].mean(0) for f in sorted(set(files))])
    print('omit minimum advantage',*np.round(omits.min(0),9))
    print('omit maximum advantage',*np.round(omits.max(0),9))
    names=sorted(set(files))
    print('worst omission',*(names[j] for j in omits.argmin(0)))
    if name!='band':
        print('wearer positives', int(sum(t for r,t in zip(rows,truth) if r.role==1)))
    # Descriptive post hoc sensitivity to variation across the few clips.
    weights=np.random.default_rng(37838).multinomial(len(names),[1/len(names)]*len(names),10000)
    sums, counts = zip(*[(diff[files==f].sum(0),sum(files==f)) for f in names])
    gain_draws = (weights@np.asarray(sums))/(weights@np.asarray(counts))[:,None]
    print('clip resample quantiles',np.round(np.quantile(gain_draws,[.025,.975],axis=0),8))
    print('wins over first control',int(sum(diff[:,0]>0)))
    worst = np.argmin(diff[:,0])
    for i,r in enumerate(rows):
        if detail or i==worst:
            print('worst' if i==worst else 'case',r.file,r.index,'target',truth[i],
                  'estimates',*np.round(pred[i],7))


def run(root,manifest,detail):
    stems = files(root,manifest)
    samples = {}
    for date in ('140','143'):
        for count in (3,4):
            full = [r for f in stems if f[2:5]==date for r in openings(root,f,count)]
            selected = list(select(full))
            print(date,'marks, all eligible, disjoint',count,len(full),len(selected))
            for name in (['band','peak'] if count==3 else ['gain']):
                rows,values = [],[]
                for r in selected:
                    case = features(name,r)
                    if case is not None:
                        rows.append(r)
                        values.append([*case[0],case[1]])
                samples[date,name] = rows,np.array(values,float)
    for name in ('band','peak','gain'):
        for d,e in (('140','143'),('143','140')):
            compare(name,d,samples[e,name],samples[d,name],detail)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('S04',type=Path)
    parser.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--rows',action='store_true')
    args=parser.parse_args()
    run(args.S04,args.manifest,args.rows)
