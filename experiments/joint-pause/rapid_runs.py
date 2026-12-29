"""T-4100. Retrospective sensitivity to the T-3718 rapid-run rule."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import io
import os
from pathlib import Path
import sys

for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import numpy as np

HERE = Path(__file__).resolve().parent
HOLDS = '4e4dc6a1cd6d473d56dfaff998ba488eb889f58e8f5c069f7ae027db28301306'
UNIT = 10**13


def load(path):
    raw = sys.stdin.buffer.read() if str(path)=='-' else path.read_bytes()
    if sha256(raw.replace(b'\r\n',b'\n')).hexdigest()!=HOLDS:
        raise ValueError('Check the T-3718 table version')
    return {r['recording']:r for r in csv.DictReader(io.StringIO(raw.decode()))}


def read(path,tags,pin):
    selected = {b'"'+x.encode()+b'"': x for x in tags}
    data = {x:{} for x in tags}
    h = sha256()
    with path.open('rb') as src:
        h.update(next(src))
        for line in src:
            h.update(line)
            _,secs,key,z = line.split()
            if key not in selected:
                continue
            t = Decimal(secs.decode())*UNIT
            assert t==int(t)
            items = data[selected[key]]
            assert int(t) not in items
            items[int(t)] = float(z) if z != b'NA' else np.nan
    if h.hexdigest()!=pin:
        raise ValueError('Check the S429C table version')
    return data


def filtered(ticks,stamp,scale):
    # Mark runs with >=5 consecutive strict gaps below 0.2 s, in a single pass.
    keys=np.array(sorted(ticks),dtype=np.int64)
    fast=np.diff(keys)<scale//5
    i,j=np.where(np.diff(np.r_[False,fast,False].astype(int)))[0].reshape(-1,2).T
    remove=np.zeros(len(keys),dtype=bool)
    for a,b in zip(i,j):
        if b-a>=5:
            remove[a:b+1]=True
    count=int((j-i>=5).sum())
    frac=Fraction(int(remove.sum()),len(keys))
    group='below 5%' if frac<Fraction(1,20) else ('at least 10%' if frac>=Fraction(1,10) else '5% to under 10%')
    assert group==stamp['group']
    return {int(t):ticks[t] for t in keys[~remove]},count-int(stamp['rapid_runs'])


def pause(data,classes,roster,unlisted,trim,marks,score):
    pool,which={},{}
    previous=None
    group=0
    for day,(date,(x,y,offset)) in enumerate(roster.items(),1):
        if previous is None or (date-previous).days>1:
            group+=1
        previous=date

        def convert(source):
            a=data[source]
            result={round(Fraction(t,10**7)):u for t,u in a.items()}
            assert len(result)==len(a)
            return result
        first,second=marks.Train(convert(x)),marks.Train(convert(y),offset)
        shared=marks.common(first.at,second.at)
        pool[day]=(group,(first,second,np.unique(shared[:,:,-1].max(1)),np.unique(shared)))
        which[day]=classes[x]+classes[y]
    for drop in (False,True):
        active={i:p for i,p in pool.items() if not drop or i not in unlisted}
        grid,_=marks.sample(active)
        y,g,c,p=score.predict(grid)
        gain=c*((y-p)**2-(y-score.update(p,1.5))**2)
        keys=np.array([which[v.day] if v.direction else which[v.day][::-1] for v in grid])
        for key in ['all',*sorted(set(keys))]:
            mask=keys==key if key!='all' else np.ones(len(g),dtype=bool)
            both=sum(len(set(c[mask & (g==k)]))==2 for k in set(g[mask]))
            j=int(c[mask].sum())
            hits=int(y[mask & c].sum())
            n=int(mask.sum())
            supported=both>=5 and j>=60 and n-j>=100 and hits>=15 and j-hits>=15
            print('4100',trim,'listed' if drop else 'full',key,n,j,hits,both,
                  f'{score.groups(g[mask],gain[mask]).mean():+.10f}',int(supported),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clall',type=Path)
    parser.add_argument('--holds', type=Path, default=HERE.parent/'buzz-marks/holds.csv')
    parser.add_argument('--clock', type=Path, default=HERE.parent/'next_click.py')
    args=parser.parse_args()
    sys.path.insert(0,str(HERE))
    import marks,score
    roster=marks.pairs(args.clock)
    q=load(args.holds)
    labels={'below 5%':'L','5% to under 10%':'M','at least 10%':'H'}
    tags={v for x,y,_ in roster.values() for v in (x,y)}
    classes={k:labels[q[k]['group']] for k in tags}
    unlisted={i for i,(x,y,_) in enumerate(roster.values(),1)
              if any('sonar' in q[k]['place'] for k in (x,y))}
    assert len(unlisted)==1
    print('coverage classes',sorted(Counter(classes.values()).items()))
    data=read(args.clall,tags,marks.TABLE)
    keep={}
    errors=[]
    for tag in data:
        keep[tag],err=filtered(data[tag],q[tag],UNIT)
        errors.append(err)
    print('run differences vs published counts',sorted(Counter(errors).items()))
    print('study input set AB windows joint hits groups-with-both gain supported')
    for label,current in (('raw',data),('trim',keep)):
        print(label,'total marks',sum(len(v) for v in current.values()))
        pause(current,classes,roster,unlisted,label,marks,score)


if __name__=='__main__':
    main()
