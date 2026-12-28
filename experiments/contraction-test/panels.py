"""Rebuild the disjoint T-4008 design. No output identifies an animal or row."""
import argparse
import ast
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import ceil
import os
from pathlib import Path
import sys

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
PRIOR='5e8364e94a0fce3672b5e07bed1cdd7535df1527eb5ddbdba69f8a8eb54a56d2'
PINS='9277d0151b241688eb84b2eb22fe1d19558def599648c222134ec86577ea0f30'
WEAR='a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
STAYS='3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82'
READER='092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225'
GROUPS=((1,), (2,10,12), (3,8,9), (4,), (5,6,7), (11,))
LABEL={day:g for g,dates in enumerate(GROUPS) for day in dates}
GRID=np.arange(12,36)
PRE=np.arange(-160,0)/10
POST=np.arange(10,70)/10


def parse():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prior', type=Path, help='Pinned T-4008 score.py, read as data only')
    parser.add_argument('sounds', type=Path, help='S19A CSV')
    parser.add_argument('sensors', type=Path, help='Directory of S06 MAT files')
    parser.add_argument('--root', type=Path, default=ROOT, help='Root of project tools and manifests')
    return parser.parse_args()


def verify(file, digest, text=False):
    raw=file.read_bytes()
    if text:
        raw=raw.replace(b'\r\n',b'\n')
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(f'Checksum mismatch for expected {digest[:10]}')
    return raw.decode('utf-8-sig') if text else None


def table(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def inputs(args):
    code=ast.parse(verify(args.prior, PRIOR, True))
    vals={node.targets[0].id: node.value for node in code.body if isinstance(node,ast.Assign)
          and isinstance(node.targets[0],ast.Name)}
    # Read the fixed list and file key without executing the older script.
    tags=ast.literal_eval(vals['TAGS'].func.value).split()
    assert len(set(tags))==len(tags)==len(LABEL)
    declared=ast.literal_eval(vals['GROUPS'])
    assert all(t[-4:-1] in declared[LABEL[i]].split() for i,t in enumerate(tags,1))
    exp=args.root/'experiments'
    pins=verify(exp/'same-call/inputs.sha256', PINS, True)
    manifest={file:h for h,file in map(str.split,pins.splitlines())}
    deploy=exp/'behaviour-labels/deployments.csv'
    verify(deploy,WEAR,True)
    verify(exp/'nose-axis/stays.csv',STAYS,True)
    verify(args.root/'tools/s06.py',READER,True)
    verify(args.sounds,manifest[ast.literal_eval(vals['TABLE'])])
    sys.path.insert(0,str((args.root/'tools').resolve()))
    import s06
    bounds={r['tag']:r for r in table(deploy)}
    sounds=table(args.sounds)
    for day,tag in enumerate(tags,1):
        source=args.sensors/(tag+'prh10.mat')
        verify(source,manifest['S06/'+source.name])
        marks=[]
        for r in sounds:
            if r['Tag']!=tag[:2]+tag[-4:]:
                continue
            start=Decimal(r['TsTo'] or 'NaN')
            if start.is_finite() and start>=0:
                marks.append((start, r['Focal']=='0.0'))
        marks.sort()
        anchors=[t for i,(t,other) in enumerate(marks) if other
                 and (i==0 or t-marks[i-1][0]>1)
                 and (i+1==len(marks) or marks[i+1][0]!=t)]
        mat=s06.loadmat(source,repair=s06.KNOWN,blame='acc',
                       variable_names=['p','pitch','fs'])
        if mat['fs'].item()!=10:
            raise ValueError('Unexpected sampling frequency')
        pitch=np.rad2deg(mat['pitch'].ravel())
        depth=mat['p'].ravel()
        lo=int(bounds[tag]['on_whale_s'])
        hi=int(bounds[tag]['off_whale_s'])
        if day==1:
            hi=min(30000,hi)
        first,stop=10*(lo+30),min(len(depth),len(pitch),10*(hi-30))
        faults=[(v,v) for v in s06.jumps(tag)]+[(u-1,v+1) for u,v in s06.FAULTS.get(tag,[])]
        yield day, len(marks),anchors,first,stop,faults,pitch,depth


def designs(t):
    phi=2*np.pi*GRID[:,None]*t/100
    return np.stack((np.ones_like(phi),t+np.zeros_like(phi),np.cos(phi),np.sin(phi)),axis=-1)


PRIOR_DESIGN=designs(PRE)
FUTURE_DESIGN=designs(POST)
PSEUDO=np.linalg.pinv(PRIOR_DESIGN)
ALLOWANCE=.095*abs(FUTURE_DESIGN[:,:,2:] @ PSEUDO[:,2:,:]).sum(axis=2)


def fit_pre(data):
    x=data[:160]
    beta=PSEUDO@x
    residual=(PRIOR_DESIGN@beta[:,:,None])[:,:,0]-x
    rss=(residual**2).sum(axis=1)
    j=rss.argmin()
    line=PRIOR_DESIGN[j,:,:2]
    total=np.sum((x-line@np.linalg.lstsq(line,x,rcond=None)[0])**2)
    a,b,c,s=beta[j]
    z=complex(c,-s)
    if abs(z)<1:
        return 'amplitude'
    if total<=0 or rss[j]>.8*total:
        return 'fit'
    return int(GRID[j]),z,a,b


@dataclass
class Item:
    day: int
    anchor: int
    group: int
    j: int
    z: complex
    observed: np.ndarray
    trace: np.ndarray


def panels(args, quiet=False):
    gaps=(0,7,30)
    rows={lag:[] for lag in gaps}
    flow={(lag,day):Counter() for lag in gaps for day in LABEL}
    counts={}
    for day,number,starts,first,stop,blocked,pitch,depth in inputs(args):
        counts[day]=number,len(starts)
        for lag in gaps:
            tally=flow[lag,day]
            for idx,s in enumerate(starts):
                k=ceil(10*s)-lag*10
                a,b=k-160,k+70
                if a<first or b>stop:
                    tally['outside']+=1
                    continue
                if any(a/10<=right and b/10>left for left,right in blocked):
                    tally['fault']+=1
                    continue
                x=pitch[a:b]
                if not np.isfinite(x).all() or not np.isfinite(depth[a:b]).all():
                    tally['invalid']+=1
                    continue
                result=fit_pre(x)
                if isinstance(result,str):
                    tally[result]+=1
                    continue
                j,z,level,slope=result
                future=x.copy()
                future[160:]=1e6
                assert result==fit_pre(future)
                y=x[170:]-level-POST*slope
                rows[lag].append((k,Item(day,idx,LABEL[day],j,z,y,x.copy())))
                tally['eligible']+=1
    pooled={}
    for lag in gaps:
        last={}
        pooled[lag]=[]
        for k,r in rows[lag]:
            if any(flow[l,r.day]['eligible']<5 for l in {0,30,lag}):
                flow[lag,r.day]['date']+=1
            elif k-last.get(r.day,-10**15)<230:
                flow[lag,r.day]['spacing']+=1
            else:
                pooled[lag].append(r)
                last[r.day]=k
                flow[lag,r.day]['kept']+=1
    assert len(pooled[0])==292 and len({(r.day,r.j) for r in pooled[0]})==109
    if not quiet:
        columns='outside fault invalid amplitude fit eligible date spacing kept'.split()
        print('day starts anchors lag',*columns)
        for day in LABEL:
            for lag in gaps:
                c=flow[lag,day]
                assert sum(c[t] for t in columns[:6])==counts[day][1]
                assert sum(c[t] for t in columns[6:])==c['eligible']
                print(day,*counts[day],lag,*[c[t] for t in columns])
        for lag in gaps:
            total=sum((flow[lag,d] for d in LABEL),Counter())
            print('lag',lag,'total',*[total[t] for t in columns])
    return pooled


if __name__=='__main__':
    panels(parse())
