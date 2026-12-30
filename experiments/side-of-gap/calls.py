"""Replay T-3198 at the same 1,000 placements with half of the 3–10 degree ring added."""
from argparse import ArgumentParser
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import csv
import gzip
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import C3,C10,heading,readers

LABELS = 'core wide ahead behind left right D normal'.split()


def silence(q,a,z,m):
    kept = q[np.diff(q,prepend=-10.)>.12]
    start = max(0, int(kept.searchsorted(a))-1)
    q = kept[start:]
    length = np.diff(q,append=np.inf)
    return int(((q<=z+4)&(length>=max(4.,3*m))).any())


def flags(t,v,a,z,g,m,basis):
    dot = v@g
    core = dot>C3
    ring = (t>=a)&(dot>C10)&~core
    n = silence(t[core],a,z,m)
    if not ring.any():
        return [n]*6+[0,0]
    wide = silence(t[core|ring],a,z,m)
    f,b = (v@basis).T
    halves = [silence(t[core|(ring&mask)],a,z,m) for mask in (f>0,f<0,b>0,b<0)]
    return [n,wide,*halves,n*(halves[1]-halves[0]),n*(halves[3]-halves[2])]


def count(plain,tables,study):
    groups,keys,signals,held = plain.read(tables,study)
    days,meta,actual = [],[],[]
    deposits = np.zeros((len(keys),1000,9),dtype=np.int32)
    rng = np.random.default_rng(20261226)
    for rec,(station,name) in enumerate(keys):
        day = datetime.strptime(name[:8],'%Y%m%d').toordinal()
        if not days or day-days[-1]>2:
            e = name[:8]
        days.append(day)
        meta.append((e,name in held))
        rows = groups[station,name]
        length = float(rows[0][1]['seconds'])
        moves = np.r_[0.,rng.uniform(0.,length,999)]
        t,v = signals[station,name]
        for line,r in rows:
            if r['out'] or abs(float(r['height']))>=70:
                continue
            first = float(r['first'])
            duration = float(r['last'])-first
            b,h = float(r['bearing']),float(r['height'])
            times = (first+moves)%length
            for k in np.flatnonzero((times>=15)&(times+duration+16<=length)):
                a = times[k]
                z = a + duration
                left,stop,right = t.searchsorted([a-15,a,z+17])
                u,w = t[left:stop],v[left:stop]
                targets = plain.directions(u,w,a,b,h)
                for slot,(g,m,az,el) in enumerate(targets,1):
                    basis = heading(u,w,g)
                    decisions = flags(t[left:right],v[left:right],a,z,g,m,basis)
                    deposits[rec,k] += [1,*decisions]
                    if k==0:
                        actual.append((line,slot,name,first,az,el,m,e,int(name in held),
                                       int(not basis.any()),*decisions))
        if (rec+1)%10==0:
            print(rec+1,'files',file=sys.stderr,flush=True)
    original = [r for r in plain.records(study/'scored/score-listeners.csv') if r['window']=='coda']
    for ours,r in zip(actual,original,strict=True):
        line,slot,name,first,az,el,m = ours[:7]
        a = (name,first,f'{az:.1f}',f'{el:.1f}',f'{m:.3f}',bool(ours[10]))
        b = (r['recording'],float(r['first']),r['bearing'],r['height'],r['pace'],float(r['silence'])>0)
        if a!=b:
            raise ValueError((line,slot,a,b))
    print('Matched original',len(original),'direction and gap decisions')
    roll = defaultdict(lambda:np.zeros((2,1000,9),dtype=np.int64))
    for (e,held),block in zip(meta,deposits):
        roll[e][0]+=block
        if not held:
            roll[e][1]+=block
    # An absent entry in T-3198 is exactly zero cases and zero events.
    if len(roll)!=27:
        raise ValueError('Changed encounters')
    total = np.stack([roll[e][0,:,:2] for e in sorted(roll)])
    exp = np.zeros_like(total)
    for r in plain.records(study/'scored/encounters.csv.gz'):
        if r['outcome']=='silent':
            exp[sorted(roll).index(r['encounter']),int(r['shift'])] = int(r['cases']),int(float(r['sum']))
    np.testing.assert_array_equal(exp,total)
    print('Core matched on all 27,000 cells')
    return roll,actual


def save(where,roll,actual):
    where.mkdir(parents=True,exist_ok=True)
    with (where/'call-flags.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['line','slot','encounter','held','zero_slope',*LABELS])
        for line,slot,_,_,_,_,_,*data in actual:
            out.writerow([line,slot,*data])
    with (where/'moves.csv.gz').open('wb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mtime=0,mode='wb') as z:
            z.write(('sample,encounter,move,n,'+','.join(LABELS)+'\n').encode())
            for name,values in sorted(roll.items()):
                for label,rows in zip(('full','omit'),values):
                    for k,row in enumerate(rows):
                        if row[0]:
                            z.write((f'{label},{name},{k},'+','.join(map(str,row))+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for item in ('reader','tables','parent','output'):
        p.add_argument(item,type=Path)
    a=p.parse_args()
    _,source,_=readers(a.reader)
    panels,details=count(source,a.tables,a.parent)
    save(a.output,panels,details)
