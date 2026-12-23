"""T-1137. Retrospective Gulf onset order, no direct-path assignments."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import measured_companion as mc


def bursts(z):
    steps = np.diff(z)
    blocks = np.lib.stride_tricks.sliding_window_view(steps, 3)
    return ((blocks.min(1)>0) | (blocks.max(1)<0)) & (abs(z[3:]-z[:-3])>=6)


def decide(z, r, a, i):
    # Everything through the end of the cue minute, including the last dot.
    assert z.shape[1] == i+21
    peers = [j for j in range(3) if j!=a]
    if not np.isfinite(z[:,i]).all() or z[:,i].min()<100:
        return 'depth'
    ranges = [r[(other+1)%3,i] for other in peers[::-1]]
    if not np.isfinite(ranges).all():
        return 'range'
    if abs(ranges[0]-ranges[1])<100:
        return 'tie'
    if not np.isfinite(z[peers,i-10:]).all():
        return 'history'
    if any(bursts(z[j,i+7:]).any() for j in peers):
        return 'underway'
    return sorted(zip(ranges,peers))


def report(rows, label, speed=1500, slack=30):
    resolved = [x for x in rows if x[1]!=x[2]]
    hits = sum(u<v for _,u,v,*_ in resolved)
    pace = sum(.5 if p==0 else int((p>0)==(u<v)) for _,u,v,p,*_ in resolved)
    robust = [(u,v) for _,u,v,p,n,f in resolved if min(u,v)>slack+max(n,f)/speed]
    print(label, 'all, neither, simultaneous, resolved, near, pace, late enough, near late',
          len(rows),sum(x[1]==x[2]==99 for x in rows),sum(x[1]==x[2]<99 for x in rows),
          len(resolved),hits,pace,len(robust),sum(u<v for u,v in robust))


def run(root):
    assert hashlib.sha256((root/'swss.pdf').read_bytes()).hexdigest()==mc.SWSS
    panels = mc.trio_choice.gulf(root/'swss.pdf')
    xyz = mc.plots(root/'latte.pdf')
    r = mc.audit(xyz)
    z = xyz[:3]
    scores = []
    counts = [Counter(),Counter()]
    for a,name in enumerate(('low','top','mid')):
        for minute in range(675,929):
            marked = panels[name][minute*60][1]
            c = counts[marked]
            i = (minute*60-37732-2450)//3
            d = i+20
            choice = decide(z[:,:d+1],r[:,:d+1],a,i)
            if isinstance(choice,str):
                c[choice] += 1
                continue
            (n,b),(f,h) = choice
            if not np.isfinite(z[[b,h],d+1:d+21]).all():
                c['followup'] += 1
                continue
            c['kept'] += 1
            def onset(j):
                idx = np.flatnonzero(bursts(z[j,d:d+21]))
                return int(idx[0])*3 if len(idx) else 99
            u,v = onset(b),onset(h)
            p = abs(z[b,d]-z[b,d-3])-abs(z[h,d]-z[h,d-3])
            print('case','ABC'[a],minute,marked,'ABC'[b],u,v,np.sign(p),round(n,2),round(f,2))
            scores.append((name,minute,u,v,p,n,f))
    for k,c in enumerate(counts):
        print('screen',k,sum(c.values()),c)
    def subset(flag,shift=0):
        return [(a,*values) for a,t,*values in scores if panels[a][(t+shift)*60][1]==flag]
    marked = subset(1)
    report(marked,'marked')
    report(subset(0),'no-symbol')
    for a in mc.PANELS:
        report([x for x in marked if x[0]==a],a)
        report([x for x in marked if x[0]!=a],'omit '+a)
    for shift in (-1,1):
        report(subset(1,shift),f'shift {shift}')
    report(marked,'stress',1400,60)


if __name__=='__main__':
    run(Path(sys.argv[1]))
