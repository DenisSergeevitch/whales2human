"""Independent T-633 replay using weighted augmented least squares."""
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from math import fsum, isfinite, log
from pathlib import Path
import csv
import sys
import numpy as np


def prepare(root):
    raw = root/'S182C/clickspec.csv'
    table = root/'DominicaCodas.csv'
    if (sha256(raw.read_bytes()).hexdigest()!='f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60'
            or sha256(table.read_bytes()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'):
        raise ValueError('Input digest mismatch')
    spectra = defaultdict(dict)
    with raw.open() as f:
        hz = list(map(float,f.readline().strip().split(',')[2:]))
        bins = [[i for i,v in enumerate(hz) if lo<=v<hi] for lo,hi in [(2000,8000),(8000,16000)]]
        for line in f:
            key,click,rest = line.split(',',2)
            if click not in ('1','2'):
                continue
            pair = spectra[int(key)]
            if click in pair:
                raise ValueError('duplicate spectrum')
            parts = rest.split(',')
            lo,hi = [fsum(float(parts[j]) for j in band) for band in bins]
            if not all(isfinite(v) and v>0 for v in (lo,hi)):
                raise ValueError('invalid band')
            pair[click] = log(hi)-log(lo)
    rows,seen = [],set()
    with table.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            key = int(r['codaNUM2018'])
            if key in seen:
                raise ValueError('duplicate coda')
            seen.add(key)
            if key not in spectra or len(spectra[key])!=2:
                continue
            date = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            n = int(r['nClicks'])
            a,b = float(r['ICI1']),float(r['ICI2'])
            if date.year not in (2014,2015,2016) or n<3 or not all(isfinite(v) and v>0 for v in (a,b)):
                continue
            p,q = spectra[key]['1'],spectra[key]['2']
            rows.append((date.isoformat(),key,n,int(b<a),log(a),log(a)**2,p,q-p,(p+q)/2))
    return sorted(rows)


def run(rows):
    day,key,n,y,*cols = map(np.asarray,zip(*rows))
    x = np.column_stack(cols)
    test = day>='2016'
    counts = Counter(day[~test])
    w = np.array([1/(len(counts)*counts[d]) for d in day[~test]])
    avg = w @ y[~test]
    def fit(indices):
        train = x[~test][:,indices]
        center = w @ train
        sd = np.sqrt(w @ ((train-center)**2))
        a = np.vstack((np.sqrt(w[:,None])*(train-center)/sd, .1*np.eye(len(indices))))
        b = np.r_[np.sqrt(w)*(y[~test]-avg),np.zeros(len(indices))]
        slopes = np.linalg.lstsq(a,b,rcond=None)[0]/sd
        return avg+(x[test][:,indices]-center) @ slopes, slopes[-1]
    timing,_ = fit([0,1])
    base,_ = fit([0,1,2])
    step,slope = fit([0,1,2,3])
    level,_ = fit([0,1,2,4])
    pred = np.column_stack((np.full(len(base),avg),timing,base,step,level)).clip(0,1)
    loss = (pred-y[test,None])**2
    dates = np.unique(day[test])
    groups = [np.flatnonzero(day[test]==d) for d in dates]
    print('train/test n, positives, dates',(~test).sum(),y[~test].sum(),len(counts),test.sum(),y[test].sum(),len(dates))
    print('prevalence timing base step mean. Unscaled step slope',slope)
    daily = np.array([loss[g].mean(axis=0) for g in groups])
    changes = daily[:,2]-daily[:,3]
    for d,g,errors,v in zip(dates,groups,daily,changes):
        print(d,len(g),y[test][g].sum(),errors,'gain',v,'omit',(changes.sum()-v)/(len(groups)-1))
    print('date mean',daily.mean(axis=0),'gain',changes.mean(),'pooled',loss.mean(axis=0))
    five = [loss[g[n[test][g]==5]] for g in groups]
    print('five clicks',sum(map(len,five)),np.mean([r.mean(axis=0) for r in five if len(r)],axis=0))
    # Independent offsets per test day, applied to the raw step before clipping.
    costs = []
    for g in groups:
        h = x[test,3][g]
        shifted = [step[g]+slope*(np.roll(h,j)-h) for j in range(len(g))]
        costs.append(((np.clip(shifted,0,1)-y[test][g])**2).mean(axis=1))
    rng = np.random.default_rng(182)
    null = np.array([sum(v[rng.integers(len(v))] for v in costs)/len(costs) for _ in range(9999)])
    print('rotation upper tail',(1+np.sum(null<=daily[:,3].mean()+1e-12))/10000)


if __name__=='__main__':
    np.set_printoptions(precision=10)
    run(prepare(Path(sys.argv[1])))
