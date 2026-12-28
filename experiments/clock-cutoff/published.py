"""Compare K, a delayed K and a prefix fit on the already published K draws."""
from argparse import ArgumentParser
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import csv
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import Clock, fitted, reader
from run import cached, caps, paired_rows, thin
from summary import interval, QUESTIONS

SIZES={'all':1.4,'nearest':1.8}
MODES=('kept','prefix','delayed')
PUBLISHED='fcab7a0c6baecfa56879d290c56b590531d54f0ad54314d7370a5c8a19edaad0'
HEADER='seed who ms mode raw_n raw_E raw_sd raw_p n E sd p'.split()


class Delayed(NamedTuple):
    full: Clock
    open_at: np.ndarray

    def phase(self,u):
        j=self.full.anchor.searchsorted(u,side='right')-1
        if j>=0 and u>=self.open_at[j]:
            return self.full.phase(u)
        return None


def delayed(h,a,k):
    if not len(k.anchor):
        return Delayed(k,np.array([]))
    keep,steps=h.follow(a.raw)
    np.testing.assert_array_equal(k.anchor,a.raw[keep])
    start=np.maximum.accumulate(np.where(steps==0,keep,0))
    return Delayed(k,a.raw[start+3])


def source(path):
    if sha256(path.read_bytes()).hexdigest()!=PUBLISHED:
        raise ValueError('Use the data revision in published-plan.md')
    checks={}
    for line in path.read_text().splitlines():
        seed,who,mode,size,*rest=line.split()
        if mode=='kept' and float(size)==SIZES[who]:
            k=int(seed),who
            if k in checks:
                raise ValueError('Duplicate published score')
            checks[k]=rest
    if set(checks)!={(s,w) for s in range(351600,351664) for w in SIZES}:
        raise ValueError('Incomplete published sample')
    return checks


def expected(row):
    def one(n,e,sd,p):
        return [f'{e:.6f}',f'{sd:.6f}',f'{p:.4f}',str(n)]
    return one(*row[:4])+one(*row[4:])


def score(h,rows,seed):
    e,sd,p,n,_=h.total(rows,np.random.default_rng(seed+1000000),4000)
    if n<=0 or not np.isfinite([e,sd,p]).all():
        raise ValueError((seed,n,e,sd,p))
    return int(n),float(e),float(sd),float(p)


def position(point,bearing,parent):
    # A Python float can round the multiplication to float32 before the
    # vector is created. The original reader uses a NumPy float64 range.
    distance = np.float64(point[1]) if parent else float(point[1])
    return np.array([distance*np.cos(bearing),distance*np.sin(bearing),float(point[2])])


def parent_positions(h,raw,loader):
    """Recover the exact scalar representation of the published clock table."""
    delta=[]
    for station in h.RECORDERS:
        tracks={(rec,key):a for where,rec,w in raw if where==station for key,a in w.items()}
        metadata=defaultdict(list)
        for r in loader.rows(loader.TABLES/'minutes'/(station+'.csv.gz')):
            k=r['recording'],int(r['whale'])
            if k in tracks and r['range'] and r['depth']:
                metadata[k].append((int(r['minute']),float(r['range']),float(r['depth'])))
        for key,a in tracks.items():
            for m in a.at:
                point=min(metadata[key],key=lambda row:(abs(row[0]-m),row[0]))
                if abs(point[0]-m)!=a.age[m] or a.age[m]>h.OLD:
                    raise ValueError('Unexpected minute')
                before=position(point,a.bearing[m],False)
                np.testing.assert_array_equal(before,a.at[m])
                after=position(point,a.bearing[m],True)
                delta.append(np.linalg.norm(after-before))
                a.at[m]=after
                a.age[m]=np.float64(a.age[m])
    print('position count, median and maximum difference (m)',
          len(delta),np.median(delta),max(delta),file=sys.stderr,flush=True)


def replay(args):
    if not 351600<=args.first<=args.last<=351663 or args.source is None:
        raise ValueError('Supply the original clock table and planned seeds')
    known=source(args.source)
    loader=reader()
    h,raw=loader.inputs(args.tables)
    if not args.as_read:
        parent_positions(h,raw,loader)
    sample=[(station,name,{np.int64(k):a for k,a in w.items()}) for station,name,w in raw]
    rho,quota=h.hang(sample),caps()
    if args.cache:
        args.cache.mkdir(parents=True,exist_ok=True)
    clocks={mode:{} for mode in MODES}
    for _,_,tracks in sample:
        for a in tracks.values():
            k=clocks['kept'][a]=fitted(a,'kept')
            clocks['delayed'][a]=delayed(h,a,k)
            clocks['prefix'][a]=cached(h,a.raw,args.cache)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(HEADER)
    for s in range(args.first,args.last+1):
        rng=np.random.default_rng(s)
        donors=h.strangers(sample,rng)
        for who,size in SIZES.items():
            for mode in MODES:
                rows=paired_rows(h,sample,rho,donors,deepcopy(rng),who,clocks[mode],size)
                small=thin(sample,rows,s,quota[who])
                stats=score(h,rows,s)+score(h,small,s)
                if mode=='kept' and expected(stats)!=known[s,who]:
                    raise ValueError(('Published K mismatch',s,who,expected(stats),known[s,who]))
                out.writerow([s,who,size,mode,*stats])
                sys.stdout.flush()


def read(path,checks):
    data={}
    with path.open() as f:
        rows=csv.DictReader(f)
        if rows.fieldnames!=HEADER:
            raise ValueError('Wrong header')
        for r in rows:
            k=int(r['seed']),r['who'],r['mode']
            values=tuple(int(r[c]) if c.endswith('n') else float(r[c]) for c in HEADER[4:])
            if (k in data or float(r['ms'])!=SIZES[k[1]] or not np.isfinite(values).all()
                    or not 0<values[4]<=min(values[0],QUESTIONS[k[1]][0])
                    or not all(0<values[j]<=1 for j in (3,7)) or min(values[2],values[6])<=0):
                raise ValueError(('Invalid row',k))
            if checks and k[2]=='kept' and expected(values)!=checks[k[:2]]:
                raise ValueError(('Check published K',k))
            data[k]=values
    want={(s,w,m) for s in range(351600,351664) for w in SIZES for m in MODES}
    if set(data)!=want:
        raise ValueError(('Missing or extra rows',len(want-set(data)),len(set(data)-want)))
    return data


def report(data):
    print('K published, P prefix, D delayed. Scores in ms squared.')
    for who,size in SIZES.items():
        limit=QUESTIONS[who][1]
        print(who,'nominal ms',size,'low through',limit)
        low,est={},{}
        for key,m in zip('KPD',MODES):
            arm=[data[s,who,m] for s in range(351600,351664)]
            est[key]=[r[5] for r in arm]
            low[key]=[float(f'{e:.6f}')<=limit for e in est[key]]
            print(key,'raw n / E, capped n / E (means)',
                  *(f'{mean(r[i] for r in arm):.6f}' for i in (0,1,4,5)),
                  'low',sum(low[key]),'of 64')
        for a,b in [('P','K'),('D','K'),('P','D')]:
            delta=[x-y for x,y in zip(est[a],est[b])]
            first=sum(x and not y for x,y in zip(low[a],low[b]))
            second=sum(y and not x for x,y in zip(low[a],low[b]))
            print(a,'minus',b,'mean and interval',*(f'{v:.6f}' for v in interval(delta)),
                  'low only in',a,first,b,second)
        K,P,D=(mean(est[key]) for key in 'KPD')
        print('P lower and over three low',P<K and sum(low['P'])>3,
              'less than half the mean discrepancy remains',P<K and abs(P-D)<.5*abs(P-K))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--tables',type=Path,help='to simulate, give the external Parquet directory')
    p.add_argument('--source',type=Path,help='the original external clocks.tsv for verification')
    p.add_argument('--cache',type=Path)
    p.add_argument('--as-read',action='store_true',help='reproduce the initial range precision check')
    p.add_argument('--first',type=int,default=351600)
    p.add_argument('--last',type=int,default=351663)
    p.add_argument('--input',type=Path,default=Path(__file__).with_name('published.csv'))
    a=p.parse_args()
    if a.tables:
        replay(a)
    else:
        report(read(a.input,source(a.source) if a.source else None))
