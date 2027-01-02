"""Second reading and independent vector interpolation for both primary tasks."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import score
from panel import T
import numpy as np


def rebuild(args,measured):
    days,windows,hashes = panel.metadata(args.root)
    keys = [(d,t) for d,g in enumerate(days,1) for t in g]
    alias = {('"'+t+('d' if n==12 else '')+'"').encode():t
             for n,(d,t) in enumerate(keys,1)}
    all_times = defaultdict(set)
    with args.table.open('rb') as src:
        next(src)
        for line in src:
            parts = line.split()
            name = alias.get(parts[2])
            if name:
                all_times[name].add(parts[1])
    for p,(d,t) in zip(measured,keys):
        assert p.day==d and hashes[p.filename]==p.pin
        on,off = windows[t]
        previous = None
        run = []
        first,last = [],[]
        records = sorted((float(v),v) for v in all_times[t])
        for time,text in records:
            if previous is None or not .25 <= time-previous <= 1.5:
                run = []
            previous = time
            tick = Fraction(text.decode('ascii'))*T
            assert tick.denominator == 1
            run.append((time,tick.numerator))
            if len(run) == 48:
                start,end = run[0][0],run[-1][0]
                block = [z for s,z in run]
                run = []
                if on+48 <= start and end <= off-48:
                    if end < (on+off)/2-60:
                        first.append(block)
                    if start > (on+off)/2+60:
                        last.append(block)
        assert np.array_equal(first,p.early) and np.array_equal(last,p.late)
    print('independently segmented views',len(measured))


def rotate(times,step,nearest):
    data = np.repeat(times[:,None,:],16,axis=1)
    for t,out in zip(times,data):
        for j in (0,16,32):
            idx = np.arange(j,j+16)
            fraction = t[idx]%step
            if nearest:
                groups = (idx[fraction<step//2],idx[fraction>=step//2])
            else:
                groups = (idx,)
            for ix in groups:
                if not len(ix):
                    continue
                replacement = ix[(np.arange(len(ix))-np.arange(16)[:,None])%len(ix)]
                out[:,ix] = t[ix]//step*step + t[replacement]%step
    return data


def vectors(diff,positions,step):
    index = positions//step-1
    mix = ((positions%step)/step)[...,None,None]
    offsets = index[...,None]+np.arange(-2,3)
    y = (1-mix)*diff[offsets]+mix*diff[offsets+1]
    flat = y.reshape(*positions.shape,15)
    length = np.sqrt(np.einsum('...i,...i->...',flat,flat))[...,None]
    return np.divide(flat,length,out=np.zeros_like(flat),where=length>0).mean(axis=-2)


def weight(diff,p):
    x = vectors(diff,p.early,p.step)
    for sign in (-1,1):
        x -= .5*vectors(diff,p.early+sign*17*T,p.step)
    cov = np.cov(x.T,bias=True)
    eig,matrix = np.linalg.eigh(cov)
    eig += eig.mean()/10
    v = matrix.T@x.mean(axis=0)/eig
    return matrix@v/np.sqrt((eig*v*v).sum())


def artificial():
    rng = np.random.default_rng(4282)
    for step in (T//10,8*T//100):
        fractions = np.array([0,1,step//2-1,step//2,step//2+1,step-1])*1
        cells = 310+np.arange(48)*6
        t = cells*step+np.tile(fractions,8)
        test = np.stack((t,t+step,t//step*step))
        n,f,_ = score.challengers(test,step)
        for arm in (0,1):
            scheduled = rotate(test,step,arm)
            assert np.array_equal(scheduled,n[:,None,:]*step+f[arm])
        for data in (np.zeros((950,3)),rng.normal(size=(950,3)),
                     np.broadcast_to((np.arange(950)%2)[:,None],(950,3)).astype(float)):
            diff = np.diff(data,n=2,axis=0)
            model = rng.normal(size=15)
            for shift in (0,16*T,-17*T,step,-step):
                calc = score.score(diff,model,n,f,step,shift)
                explicit = vectors(diff,n[:,None,:]*step+f+shift,step)@model
                assert np.max(abs(calc-explicit))<1e-9
        raw = rng.normal(size=(950,3))
        one = panel.Panel(0,0,0,step,'','',test,test)
        grid = score.challengers(test,step)
        original = score.compute(raw,one,grid)
        raw[:,0] *= -1
        assert np.allclose(original,score.compute(raw,one,grid),atol=1e-10,rtol=0)
    print('both rates. boundaries, ties, shifts, zeros, duplicate phases, reflections passed')


def observed(args):
    groups,_ = panel.panels(args)
    rebuild(args,groups)
    compared = defaultdict(int)
    totals = defaultdict(list)
    for p in groups:
        grid = score.challengers(p.late,p.step)
        choices = [rotate(p.late,p.step,h) for h in (False,True)]
        assert np.array_equal(np.array(choices),grid[0][:,None,:]*p.step+grid[1])
        for name,raw in panel.readings(p,args.folder):
            diff = raw[2:]+raw[:-2]-2*raw[1:-1]
            w = weight(diff,p)
            primary = score.compute(raw,p,grid)
            for h,y in enumerate(choices):
                for lag,shift in enumerate((0,-16*T,16*T)):
                    values = []
                    for start in range(0,len(y),32):
                        block = vectors(diff,y[start:start+32]+shift,p.step)
                        values.append(block@w)
                    scores = np.concatenate(values)
                    delta = scores[:,:1]-scores[:,1:]
                    result = np.sign(delta)*(abs(delta)>1e-10)
                    assert np.array_equal((1+result)/2,score.points(primary[h,:,lag]))
                    compared[name,h] += delta.size
                    totals[name,h,p.day,lag].append((result.mean()+1)/2)
    for (name,h),count in sorted(compared.items()):
        avg = [np.mean([np.mean(totals[name,h,d,lag]) for d in range(1,10)]) for lag in (0,1,2)]
        print(name,score.ARMS[h],'matching comparisons',count,
              'listed shifted',f'{avg[0]*100:.5f}',f'{sum(avg[1:])*50:.5f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    artificial()
    if len(sys.argv)>1:
        config = panel.arguments()
        if not config.folder:
            raise ValueError('Supply both the table and S06 folder')
        observed(config)
