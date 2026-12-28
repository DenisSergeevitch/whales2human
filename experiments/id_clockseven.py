"""Full capped and seven-mark search with conservative ambiguity veto."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import runpy
import subprocess
import sys
import numpy as np

HERE = Path(__file__).parent.resolve()
transfer = runpy.run_path(str(HERE/'id_clocktransfer.py'))
scan = transfer['flex']['scan']


def build(folder):
    result = {}
    for width in (7,8):
        exe = Path(folder)/str(width)
        flags = ['-DSEVEN'] if width==7 else []
        subprocess.run(['c++','-std=c++17','-O3','-DCAP',*flags,
                        HERE/'id_clockflex.cpp','-o',exe],check=True)
        result[width] = exe
    return result


def full(old,exe,x,y,width):
    hits = scan(exe,old.windows(x,width),y)
    hits.update((b,a) for a,b in scan(exe,old.windows(y,width),x))
    return hits


def vote(hits,x,y):
    entries = sorted((x[i]-y[j],int(x[i]//60)) for i,j in hits)
    best,edge,valid = 0,None,[]
    for k,(d,_) in enumerate(entries):
        mins = set()
        for j in range(k,len(entries)):
            if entries[j][0]-d>2:
                break
            mins.add(entries[j][1])
        last,n = -2,0
        for m in sorted(mins):
            if m-last>=2:
                last,n = m,n+1
        if n>best:
            best,edge = n,d
        if n>=3:
            valid.append(d)
    return best,edge,bool(valid and valid[-1]-valid[0]>2)


def update(old,exe,x,y,z,width,blank):
    # A match cannot depend on marks beyond the next 21 receiver steps.
    positions = z.searchsorted(y)
    inserted = np.ones(len(z),bool)
    inserted[positions] = False
    affected = np.zeros(len(z),bool)
    for k in np.flatnonzero(inserted):
        affected[max(0,k-21):k+1] = True
    hits = {(i,int(positions[j])) for i,j in blank if not affected[positions[j]]}
    if not affected.any():
        return hits
    starts,times = old.windows(z,width)
    eligible = affected[starts]
    hits.update((b,a) for a,b in scan(exe,(starts[eligible],times[eligible]),x))
    # Keep all necessary context and reject hits starting inside padding.
    windows = old.windows(x,width)
    indices = np.flatnonzero(affected)
    for block in np.split(indices,np.flatnonzero(np.diff(indices)>1)+1):
        left,right = block[0],block[-1]
        hits.update((a,int(left+b)) for a,b in scan(exe,windows,z[left:right+22])
                    if left+b<=right)
    return hits


def variants(old,api,i,x,y):
    yield 'blank',y,None
    plant = api.plant(old,x,y,364100+i)
    if plant is None:
        return
    lag,_,_,starts,copies = plant
    yield 'two',np.union1d(y,copies[:2]),None
    source = x[np.array(starts)[:,None]+np.arange(8)]
    shifted = copies+.0005*(source-source[:,:1])
    for name,k in [('first',0),('last',7),('interior',3)]:
        yield name,np.union1d(y,np.delete(shifted,[k,k+8])),lag
    drop = np.arange(4)*8+np.random.default_rng(364300+i).integers(0,8,4)
    yield 'random',np.union1d(y,np.delete(shifted,drop)),lag
    second = api.plant(old,x,y,364200+i)
    if second is not None and abs(second[0]-lag)>4:
        yield 'rival',np.union1d(second[2],copies),None


def evaluate(i,pair):
    x,y,_,_ = pair
    blank,rows = {},[]
    for name,z,lag in variants(old,api,i,x,y):
        sets = {}
        for width,exe in binaries.items():
            if name=='blank':
                sets[width] = blank[width] = full(old,exe,x,z,width)
            else:
                sets[width] = update(old,exe,x,y,z,width,blank[width])
                if i in check:
                    assert sets[width]==full(old,exe,x,z,width)
        for label,hits in [('cap',sets[8]),('seven',sets[7]),('union',sets[7]|sets[8])]:
            n,edge,veto = vote(hits,x,z)
            assert (n,edge)==api.peak(hits,x,z)
            accepted = n>=3 and not veto
            wrong = accepted and lag is not None and abs(edge-lag)>2
            rows.append((i,name,label,len(hits),n,int(veto),int(accepted and not wrong),int(wrong)))
    return rows


if __name__ == '__main__':
    old,api,pairs = transfer['load'](Path(sys.argv[1]))
    indices = [i for i in range(len(pairs)) if i not in (27,37)]
    check = sorted(indices,key=lambda i:len(pairs[i][0])+len(pairs[i][1]))[:3]
    print('full rechecks',check,flush=True)
    with TemporaryDirectory() as tmp:
        binaries = build(tmp)
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(evaluate,i,pairs[i]) for i in indices]
            rows = [r for f in jobs for r in f.result()]
    with (HERE/'id-clockseven.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('pair arm method origins minutes veto hit wrong'.split())
        out.writerows(rows)
