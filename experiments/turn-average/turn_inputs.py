"""Rebuild the order-test panel and report only aggregate counts."""
import argparse
import ast
from collections import defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256, file_digest
import os
from pathlib import Path
import subprocess

for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
from scipy.io import loadmat

ORDER='1e1b7b279a3d68695f1180f3295b1a49ca69ef36f7c0cd7d03476102437c94df'
REPAIR='092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225'
MANIFEST='81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f'
WEAR='a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
MARKS='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def parse():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table',type=Path,help='S429C source table')
    parser.add_argument('sensors',type=Path,help='Directory of S06 MAT files')
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2],
                        help='Checkout with pinned source list and manifests')
    return parser.parse_args()


def text(root,name,pin):
    source=root/name
    if source.is_file():
        value=source.read_bytes()
    else:
        # A local sparse tree can contain the file only as a git object.
        value=subprocess.check_output(['git','-C',str(root),'show','HEAD:'+name],
                                      env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
    value=value.replace(b'\r\n',b'\n')
    if sha256(value).hexdigest()!=pin:
        raise ValueError(f'Unrecognized source version for {name}')
    return value.decode('utf-8-sig')


def verify(path,pin):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=pin:
            raise ValueError(f'Expected source digest starting with {pin[:10]}')


def names(root):
    previous=ast.parse(text(root,'experiments/click-imprint/order.py',ORDER))
    days,=[ast.literal_eval(node.value) for node in previous.body
           if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
           and node.targets[0].id=='DAYS']
    assert len(days)==9 and sum(map(len,days))==12
    return [(group,tag) for group,views in enumerate(days) for tag in views]


def corrected(root):
    # Read the public repair rule without executing the source script.
    code=ast.parse(text(root,'tools/s06.py',REPAIR))
    mirrors,=[ast.literal_eval(node.value) for node in code.body
              if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
              and node.targets[0].id=='MIRROR']
    return set(mirrors)


def split(t,on,off):
    early,late=[],[]
    tail=wear=buffer=0
    gaps=np.diff(t)
    middle=(on+off)/2
    for run in np.split(t,np.flatnonzero((gaps<.25)|(gaps>1.5))+1):
        complete,remainder=divmod(len(run),48)
        tail+=remainder
        for block in run[:48*complete].reshape(-1,48):
            if block[0]<on+48 or block[-1]>off-48:
                wear+=1
            elif block[-1]<middle-60:
                early.append(block)
            elif block[0]>middle+60:
                late.append(block)
            else:
                buffer+=1
    assert tail+48*(wear+buffer+len(early)+len(late))==len(t)
    return np.array(early),np.array(late),(tail,wear,buffer)


@dataclass
class View:
    date: int
    reflected: bool
    rate: float
    early: np.ndarray
    late: np.ndarray
    a: np.ndarray
    m: np.ndarray


def views(args,verbose=True):
    tags=names(args.root)
    mirrors=corrected(args.root)
    base='experiments/behaviour-labels/'
    pins=text(args.root,base+'inputs.sha256',MANIFEST)
    pins={name:pin for pin,name in map(str.split,pins.splitlines())}
    wear=csv.DictReader(text(args.root,base+'deployments.csv',WEAR).splitlines())
    bounds={r['tag']:(int(r['on_whale_s']),int(r['off_whale_s'])) for r in wear}
    files={}
    aliases={}
    for _,key in tags:
        filename,=[key+s for s in ('prh10.mat','prh13.mat') if key+s in pins]
        files[key]=args.sensors/filename
        verify(files[key],pins[filename])
        suffix='d' if filename.endswith('prh13.mat') else ''
        aliases[('"' + key + suffix + '"').encode()]=key
    verify(args.table,MARKS)
    entries=defaultdict(list)
    with args.table.open('rb') as stream:
        next(stream)
        for row in stream:
            _,t,key,_=row.split()
            if key in aliases:
                entries[aliases[key]].append(float(t))
    selected=[]
    totals=np.zeros(7,dtype=int)
    for day,key in tags:
        raw=entries[key]
        times=np.unique(raw)
        assert np.isfinite(times).all()
        early,late,flow=split(times,*bounds[key])
        totals+=np.array([len(raw),len(times),*flow,len(early),len(late)])
        assert min(len(early),len(late))>=20
        selected.append((day,key,early,late))
    if verbose:
        print('pooled marks unique discarded-tail wear-blocks middle-blocks early late')
        print(*totals)
        print('views',len(selected),'dates',len({day for day,_,_,_ in selected}))
    assert sum(len(t) for _,_,t,_ in selected)==2005
    assert sum(len(t) for _,_,_,t in selected)==2445
    for day,key,early,late in selected:
        raw=loadmat(files[key],variable_names=('fs','A','M'),squeeze_me=True)
        a,m=raw['A'].astype(float),raw['M'].astype(float)
        rate=float(raw['fs'])
        assert rate==(12.5 if files[key].name.endswith('prh13.mat') else 10)
        assert a.shape==m.shape and a.ndim==2 and a.shape[1]==3
        assert (early.min()-17)*rate>6 and (late.max()+17)*rate<len(a)-7
        if key in mirrors:
            a[:,0]*=-1
        yield View(day,key in mirrors,rate,early,late,a,m)
