"""Source checks and exact native sample positions for the order panel."""
import argparse
import ast
from collections import defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256, file_digest
import os
from pathlib import Path
import subprocess

for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key] = '1'
import numpy as np


T = 10**12  # picoseconds, exact for every selected decimal in this release
SCHEDULE = 'b7a505c846127fcded19354d88336495a64a70ea'
MANIFEST = '81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f'
WEAR = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
MARKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('table',type=Path,help='pinned S429C table')
    p.add_argument('folder',nargs='?',type=Path,help='local S06 files for the sensor run')
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    return p.parse_args()


def reference(root,name):
    f = root/name
    if f.is_file():
        source = f.read_bytes()
    else:
        source = subprocess.check_output(['git','-C',str(root),'cat-file','blob','HEAD:'+name],
                                         env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
    return source.replace(b'\r\n',b'\n')


def metadata(root):
    code = reference(root,'experiments/click-imprint/order.py')
    if sha256(code).hexdigest() != '1e1b7b279a3d68695f1180f3295b1a49ca69ef36f7c0cd7d03476102437c94df':
        raise ValueError('Check order panel revision '+SCHEDULE)
    days, = [ast.literal_eval(x.value) for x in ast.parse(code).body
             if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='DAYS']
    assert len(days) == 9
    base = 'experiments/behaviour-labels/'
    bounds = reference(root,base+'deployments.csv')
    pins = reference(root,base+'inputs.sha256')
    if sha256(bounds).hexdigest()!=WEAR or sha256(pins).hexdigest()!=MANIFEST:
        raise ValueError('Check wear intervals and manifest')
    windows = {r['tag']:(int(r['on_whale_s']),int(r['off_whale_s']))
               for r in csv.DictReader(bounds.decode('utf-8-sig').splitlines())}
    hashes = {name:h for h,name in map(str.split,pins.decode().splitlines())}
    return days,windows,hashes


def checked(path,pin):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest() != pin:
            raise ValueError('Check release, expected digest beginning '+pin[:12])


def blocks(ticks,stamp,on,off,scale):
    """Segment using the original float times or exact integer times."""
    gaps = np.diff(stamp)
    lower,upper = (.25,1.5) if scale == 1 else (scale//4,3*(scale//2))
    cuts = np.flatnonzero((gaps<lower) | (gaps>upper))+1
    lengths = np.diff(np.r_[0,cuts,len(stamp)])
    starts = np.cumsum(lengths)-lengths
    index = np.concatenate([np.arange(i,i+n-n%48) for i,n in zip(starts,lengths)]).reshape(-1,48)
    first,last = stamp[index[:,0]],stamp[index[:,-1]]
    valid = (first >= (on+48)*scale) & (last <= (off-48)*scale)
    early = valid & (2*last < (on+off-120)*scale)
    late = valid & (2*first > (on+off+120)*scale)
    losses = [sum(lengths%48),sum(~valid),sum(valid & ~(early|late))]
    assert sum(early)+sum(late)+sum(losses[1:])==len(index)
    return ticks[index[early]],ticks[index[late]],losses


@dataclass
class Panel:
    number: int
    day: int
    off: int
    step: int
    filename: str
    pin: str
    early: np.ndarray
    late: np.ndarray


def panels(args):
    groups,wear,pins = metadata(args.root)
    keys = [(d,t) for d,tags in enumerate(groups,1) for t in tags]
    assert len(keys)==12
    names = {('"'+t+('d' if i==12 else '')+'"').encode():t
             for i,(_,t) in enumerate(keys,1)}
    checked(args.table,MARKS)
    times = defaultdict(list)
    with args.table.open('rb') as f:
        next(f)
        for row in f:
            _,time,source,_ = row.split()
            if source in names:
                times[names[source]].append(time)
    primary,exact = [],[]
    totals = np.zeros(7,dtype=np.int64)
    changed = 0
    for i,(day,name) in enumerate(keys,1):
        on,off = wear[name]
        raw = times[name]
        decimal = [Decimal(t.decode('ascii'))*T for t in raw]
        assert all(t == int(t) for t in decimal)
        ticks = np.array(decimal,dtype=np.int64)
        stamp,ix = np.unique(np.array(raw,float),return_index=True)
        assert np.isfinite(stamp).all()
        unique = np.unique(ticks)
        assert np.array_equal(unique,ticks[ix])
        a,b,losses = blocks(unique,stamp,on,off,1)
        x,y,_ = blocks(unique,unique,on,off,T)
        changed += int(not (np.array_equal(a,x) and np.array_equal(b,y)))
        totals += [len(raw),len(unique),*losses,len(a),len(b)]
        assert min(len(a),len(b))>=20
        filename = name+('prh13.mat' if i==12 else 'prh10.mat')
        meta = i,day,off,(8*T//100 if i==12 else T//10),filename,pins[filename]
        primary.append(Panel(*meta,a,b))
        exact.append(Panel(*meta,x,y))
    print('marks unique tails off-wear-blocks middle-blocks early late',*totals)
    print('views dates',len(keys),len(groups),'decimal segmentation changed views',changed)
    print('decimal early late',sum(len(p.early) for p in exact),sum(len(p.late) for p in exact))
    assert tuple(totals[-2:]) == (2005,2445)
    return primary,(exact if changed else None)


def readings(p,folder):
    from scipy.io import loadmat
    path = folder/p.filename
    checked(path,p.pin)
    source = loadmat(path,variable_names=['A','M','fs'],squeeze_me=True)
    assert source['fs'] == T/p.step
    assert source['A'].shape == source['M'].shape
    for label in ('A','M'):
        record = source[label].astype(float)
        assert record.ndim==2 and record.shape[1]==3
        yield label,record


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    panels(arguments())
