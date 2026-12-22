"""T-1372. Does the wearer losing the rhythm move away from the other's depth?"""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
import rdata

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here/'click-maker')]
import pressure_time as pressure
import click_maker as cm

ORIGIN = 30765.4


def vote(x, y, run):
    t, d = run[0]
    a = cm.breaks(x, t, t)[0]
    b = cm.breaks(y, t+d, t+d)[0]
    if a < .1 and b > .2:
        return 0
    if b < .1 and a > .2:
        return 1
    return None


def prefixes(x, y):
    """Cache five-click candidates by completion time, then repeat #1338 chaining."""
    ax, by = np.diff(x), np.diff(y)
    i = np.flatnonzero(np.lib.stride_tricks.sliding_window_view(ax,4).min(axis=1)>.2)
    lo, hi = [y[:-4].searchsorted(x[i]+s) for s in (-3,3)]
    u = np.repeat(i,hi-lo)
    v = np.arange(len(u))+np.repeat(hi-np.cumsum(hi-lo),hi-lo)
    ok = np.logical_and.reduce([abs(ax[u+k]-by[v+k])<.002 for k in range(4)])
    return [(max(x[a+4],y[b+4]), [(x[a+j],y[b+j]-x[a+j]) for j in range(5)])
            for a,b in zip(u[ok],v[ok])]


def chains(cache, end):
    groups = []
    for t,d in sorted({pair for done,seq in cache if done<=end for pair in seq}):
        for g in reversed(groups):
            if t-g[-1][0]<=60 and abs(d-g[-1][1])<.02:
                g.append((t,d))
                break
        else:
            groups.append([(t,d)])
    return [np.array(g) for g in groups if len(g)>=12]


def predict(a,b,k):
    i = a[0].searchsorted(b[0][k],side='right')-1
    if min(i,k)<3 or b[0][k]-a[0][i]>=60:
        return
    for tag,n in [(a,i),(b,k)]:
        if tag[0][n]-tag[0][n-3] != 180:
            return
    z, w = b[1][k], a[1][i]
    h = z+.5*(z-b[1][k-1])
    return h, int(np.sign(z-w)), i


def select(data, mask, runs, cache, x, y, shift=0, swap=False):
    origin = ORIGIN+shift
    counts = Counter()
    candidates = []
    for n,g in enumerate(runs,1):
        maker = vote(x,y,g)
        if maker is None:
            counts['unclear'] += 1
            continue
        a,b = data[maker^swap],data[1-(maker^swap)]
        t,d = g[11]
        k = b[0].searchsorted(origin+max(t,t+d)+10)
        if k>=len(b[0]):
            counts['late'] += 1
            continue
        issue = b[0][k]
        end = issue-origin
        if not any(np.array_equal(h[:12],g[:12]) for h in chains(cache,end)):
            counts['unconfirmed'] += 1
            continue
        assert vote(x[x<=end],y[y<=end],g) == maker
        pre = b[0].searchsorted(origin+min(g[0,0],sum(g[0])))-1
        pred = predict(a,b,k)
        old = predict(a,b,pre-1) if pre>=1 else None
        if pred is None or old is None:
            counts['history'] += 1
            continue
        h,sign,i = pred
        assert predict((a[0][:i+1],a[1][:i+1]),(b[0][:k+1],b[1][:k+1]),k)==pred
        r = dict(run=n, caller='ab'[maker^swap], aid=a[2][i], bid=b[2][k],
                 minute=int(issue//60), sign=sign, raw=h, hold=b[1][k],
                 history=max(0,h), away=max(0,h+10*sign), toward=max(0,h-10*sign),
                 old=max(0,old[0]), prior=b[1][pre], before=max(0,old[0]+10*old[1]),
                 first=int((1-2*maker)*g[0,1]>0))
        candidates.append((issue,n,r,a,b,i,k))
    rows = []
    used = set()
    for issue,n,r,a,b,i,k in sorted(candidates):
        if r['minute'] in used:
            counts['repeat'] += 1
            continue
        used.add(r['minute'])
        if k+1>=len(b[0]) or b[0][k+1]-issue!=60:
            counts['lost', r['sign']] += 1
            continue
        r['target'] = b[1][k+1]
        r['baseline'] = int(mask[a[2][i-3:i+1]-1].all() and mask[b[2][k-3:k+2]-1].all())
        r['issue'] = issue
        rows.append(r)
    print('selection',shift,swap,counts)
    return rows


def report(rows,label):
    if not rows:
        print(label,'empty')
        return
    for c in 'ab':
        group = [r for r in rows if r['caller']==c]
        for j,r in enumerate(group):
            r['shifted'] = max(0,r['raw']+10*group[j-1]['sign'])
    block = np.cumsum(np.diff([r['issue'] for r in rows],prepend=rows[0]['issue'])>600)
    errors = np.array([[abs(r[key]-r['target']) for key in
                        ('history','away','hold','toward','shifted')]+
                       [abs(r[key]-r['prior']) for key in ('old','before')] for r in rows])
    print(label,len(rows),Counter(r['caller'] for r in rows),int(block[-1])+1,
          sum(errors[:,1]<errors[:,0]),errors.mean(axis=0).round(5))
    if label=='main':
        gains = errors[:,0]-errors[:,1]
        print('block omissions',[round(float(gains[block!=i].mean()),4) for i in set(block)])
        for i in (gains.argmin(),gains.argmax()):
            print('example',rows[i])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    data = list(pressure.read(root).values())
    mask = np.asarray(rdata.read_rda(root/'S160W/Supplementary_data.Rdata')['fitBool_baseline'],bool).ravel()
    x,y = data[0][3],data[1][3]+4230
    cache = prefixes(x,y)
    runs = chains(cache,np.inf)
    original = cm.bouts(x,y)
    assert len(original)==len(runs) and all(np.array_equal(a,b) for a,b in zip(original,runs))
    print('runs, links, decoy runs',len(runs),sum(map(len,runs)),
          [len(chains(prefixes(x,y+s),np.inf)) for s in (-60,60)])
    args = data,mask,runs,cache,x,y
    rows = select(*args)
    report(rows,'main')
    with open(sys.argv[2],'w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    report([r for r in rows if r['baseline']],'baseline')
    report([r for r in rows if r['first']],'first')
    report(select(*args,swap=True),'swapped')
    for shift in (-1,1):
        other = select(*args,shift=shift)
        print('changed issues',set((r['run'],r['bid']) for r in rows)^set((r['run'],r['bid']) for r in other))
        report(other,str(shift))
    idx = [r['run']-1 for r in rows]
    mid = np.median([g[:12,0] for g in runs],axis=1)
    lag = np.median([g[:12,1] for g in runs],axis=1)
    orders = cm.signs(mid[idx],lag[idx])
    correct = orders==[1 if r['caller']=='a' else -1 for r in rows]
    print('clock agreements',correct.sum(1).min(),correct.sum(1).max(),
          'always',correct.all(0).sum())
