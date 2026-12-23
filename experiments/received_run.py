"""T-1367. Shared five-click sequences and subsequent acceleration."""
from collections import Counter
import csv
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_swing import checked, STOP
from pace_transfer import PAIRS, S, read

DAYS = {'sw14_119':'ab', 'sw15_078':'ac', 'sw15_090':'ab', 'sw15_091':'ab'}


def links(x, y):
    def valid(t):
        windows = np.lib.stride_tricks.sliding_window_view(t, 5)
        gaps = np.diff(windows)
        return np.flatnonzero(((gaps >= S//4) & (gaps <= 3*S//2)).all(axis=1))

    a, b = valid(x), valid(y)
    lo, hi = [y[b].searchsorted(x[a]+offset) for offset in (-3*S, 3*S+1)]
    i = np.repeat(a, hi-lo)
    j = b[np.arange(len(i))+np.repeat(hi-np.cumsum(hi-lo), hi-lo)]
    delays = np.array([x[i+k]-y[j+k] for k in range(5)])
    keep = np.ptp(delays, axis=0) <= 2_000_000
    pairs = list(zip(i[keep], j[keep]))
    cx, cy = Counter(i[keep]), Counter(j[keep])
    return len(pairs), [(u,v) for u,v in pairs if cx[u] == cy[v] == 1]


def sensor(root, tag):
    m = loadmat(checked(root, f'S06/{tag}prh10.mat'), squeeze_me=True,
                variable_names=['fs','p','A'])
    assert m['fs'] == 10
    return np.column_stack((m['A'], m['p']))[:10*(STOP.get(tag[-4:],100000)-30)]


def movement(x, k):
    step = np.diff(x[k-50:k+1,:3], axis=0)
    return log(1e-6 + np.sqrt(np.sum(step**2)/50))


def prediction(x, k):
    return (movement(x,k)+movement(x,k-50))/2


def quick(t):
    return int(t[4]-t[2] < t[2]-t[0])


def index(t, april):
    if april and t >= 6444*S:
        t -= 11_230_000_000
    return int(t//(S//10))


def select(day, tracks, sensors, pairs, offset, shift):
    counts = Counter()
    last = [-1000,-1000]
    residuals = []
    for u,v in pairs:
        times = [track[0][n:n+5] for track,n in zip(tracks,(u,v))]
        april = day == 'sw15_091'
        starts = [index(t[0], april and h==0)+shift for h,t in enumerate(times)]
        issues = [index(t[4], april and h==0)+40+shift for h,t in enumerate(times)]
        if april and starts[0]-160 <= 64320 <= issues[0]+50:
            counts['skip'] += 1
            continue
        if any(s<160 or k>=len(x) or not np.isfinite(x[s-160:k+1]).all()
               for x,s,k in zip(sensors,starts,issues)):
            counts['history'] += 1
            continue
        if any(k-h<100 for k,h in zip(issues,last)):
            counts['thin'] += 1
            continue
        last = issues
        flag = quick(times[0])
        row = dict(day=day, flag=flag, agree=int(quick(times[1]) == flag),
                   lag=(times[1][0]+offset-times[0][0])/S)
        for name,x,s,k,n,track in zip('xy',sensors,starts,issues,(u,v),tracks):
            base = prediction(x,k)
            assert prediction(x[:k+1],k) == base
            row[name+'id'] = track[2][n]
            row[name+'k'] = k
            row[name+'base'] = base
            row[name+'cue'] = base+flag*log(.8)
            row[name+'old'] = prediction(x,s-60)
            row[name+'pre'] = movement(x,s-10)
        if any(k+50>=len(x) or not np.isfinite(x[k+1:k+51]).all()
               for x,k in zip(sensors,issues)):
            counts['lost',flag] += 1
            continue
        for name,x,k,n,track in zip('xy',sensors,issues,(u,v),tracks):
            row[name+'target'] = movement(x,k+50)
            residuals.append([abs(track[1][n+4]-x[k-40+j,3]) for j in (-10,0,10)])
        counts['kept',flag] += 1
        yield row
    if not shift:
        print(day,counts,'depth',np.nanmedian(np.array(residuals).reshape(-1,2,3),axis=0) if residuals else None)


def report(rows, shift):
    dates = {}
    for day in DAYS:
        g = [r for r in rows if r['day']==day]
        if not g:
            continue
        scores = []
        for j,r in enumerate(g):
            losses = []
            for p in 'xy':
                e = r[p+'base']-r[p+'target']
                old = r[p+'old']-r[p+'pre']
                losses.append([abs(e),abs(e+r['flag']*log(.8)),abs(e+g[j-1]['flag']*log(.8)),
                               abs(old),abs(old+r['flag']*log(.8))])
                r[p+'gain'] = losses[-1][0]-losses[-1][1]
            gains = [r[p+'gain'] for p in 'xy']
            scores.append([*np.mean(losses,axis=0),max(gains),min(gains),*gains])
        blocks = np.cumsum(np.diff([r['xk'] for r in g],prepend=g[0]['xk'])>600)
        gains = np.array(scores)[:,-2:]
        bound = sum(gains[blocks==k].sum(axis=0).max() for k in set(blocks))/len(g)
        dates[day] = np.r_[np.mean(scores,axis=0),bound,gains.mean(axis=0).max()]
        print('stretches',len(set(blocks)))
        print(shift,day,len(g),sum(r['flag'] for r in g),sum(r['agree'] for r in g),
              Counter(sum(r[p+'gain']>0 for p in 'xy') for r in g if r['flag']),
              dates[day].round(6))
    units = [v for d,v in dates.items() if d not in ('sw15_090','sw15_091')]
    end = [v for d,v in dates.items() if d in ('sw15_090','sw15_091')]
    if end:
        units.append(np.mean(end,axis=0))
    print('overall',shift,np.mean(units,axis=0).round(7))
    if shift == 0:
        for j in range(len(units)):
            print('omit',j,np.delete(units,j,axis=0).mean(axis=0).round(6))


if __name__ == '__main__':
    data = read(Path(sys.argv[1]))
    runs = {}
    for day, suffix in DAYS.items():
        tags = [day+c for c in suffix]
        tracks = [data[t] for t in tags]
        x,y = [track[0] for track in tracks]
        offset = PAIRS[day][suffix]*(S//100)
        n,pairs = links(x,y+offset)
        print('match',day,n,len(pairs),'decoys',
              [len(links(x,y+offset+s*S)[1]) for s in (-60,60)])
        runs[day] = tracks,[sensor(Path(sys.argv[2]),t) for t in tags],pairs,offset
    for shift in (0,-10,10):
        rows = [r for day,args in runs.items() for r in select(day,*args,shift)]
        report(rows,shift)
        if not shift:
            report([r for r in rows if abs(r['lag'])<=.1], 'tight')
            with open(sys.argv[3],'w',newline='') as f:
                w = csv.DictWriter(f,fieldnames=rows[0])
                w.writeheader()
                w.writerows(rows)
