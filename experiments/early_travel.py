"""T-1156. Timing of vertical travel after a two-tag coda."""
from collections import Counter
import csv
from math import floor, log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_swing import PAIRS, STOP, checked, markers, match


def pressure(root, name):
    d = loadmat(checked(root, f'S06/sw{name}prh10.mat'), squeeze_me=True,
                variable_names=['p', 'fs'])
    assert d['fs'] == 10
    return d['p'][:10*(STOP.get(name[3:],100000)-30)]


def share(p, end):
    d = np.abs(np.diff(p[end-80:end+1:10]))
    return (sum(d[:4])+.1)/(sum(d)+.2)


def cue(m):
    return max(-1., min(1.,log(m.gaps[-2]/m.gaps[-1])))


def forecast(x, y, i, j):
    if min(i,j)<160 or i>=len(x) or j>=len(y):
        return
    if not (np.isfinite(x[i-160:i+1]).all() and np.isfinite(y[j-160:j+1]).all()):
        return
    return tuple(.5+.25*(share(y,j-k)-.5)+.1*(share(x,i-k)-.5) for k in (0,80))


def cases(groups, shift=0, tight=False):
    for day, offset, links, left, right in groups:
        counts = Counter()
        for rev in (False,True):
            x,y = (right,left) if rev else (left,right)
            directed = [(b,a) if rev else (a,b) for a,b in links]
            last = -np.inf
            for a,b in sorted(directed,key=lambda ab:ab[1].end):
                if a.role!='A':
                    continue
                lag = (-offset if rev else offset)
                if tight and max(abs(b.end-a.end-lag),abs(b.start-a.start-lag))>.1:
                    counts['loose'] += 1
                    continue
                i,j = floor(10*a.end),floor(10*(b.end+1+shift))
                pred = forecast(x,y,i,j)
                if pred is None:
                    counts['history'] += 1
                    continue
                if b.end-last<8:
                    counts['overlap'] += 1
                    continue
                last = b.end
                assert pred == forecast(x[:i+1],y[:j+1],i,j)
                c = cue(b)
                if j+80>=len(y) or not np.isfinite(y[j:j+81]).all():
                    counts['followup',np.sign(c)] += 1
                    continue
                k = floor(10*(b.start+shift))-1
                assert k>=80 and np.isfinite(y[k-80:k+1]).all()
                counts['kept'] += 1
                yield dict(day=day, rev=int(rev), a=a.line, b=b.line, i=i, j=j,
                           cue=c, agree=int(np.sign(c)==np.sign(cue(a))), pre=share(y,k),
                           base=pred[0], old=pred[1], prior=share(y,j), target=share(y,j+80))
        print(day,counts)


def score(rows,label):
    values = []
    for day in sorted({r['day'] for r in rows}):
        sample = [r for r in rows if r['day']==day]
        errors = []
        for rev in (0,1):
            g = [r for r in sample if r['rev']==rev]
            for pos,r in enumerate(g):
                delta = .05*r['cue']
                r['added'] = r['base']+delta
                r['shifted'] = r['base']+.05*g[pos-1]['cue']
                errors.append([(r['target']-v)**2 for v in
                               (r['base'],r['added'],.5,r['shifted'])]+
                              [(r['prior']-v)**2 for v in (r['old'],r['old']+delta)])
        values.append(np.mean(errors,axis=0))
        print(label,day,len(sample),sum(r['rev'] for r in sample),
              Counter(np.sign(r['cue']) for r in sample),sum(r['agree'] for r in sample),
              *np.round(values[-1],8))
    assert len(values)==4
    print(label,'earlier',*np.mean(values[:3],axis=0).round(8))
    if label=='main':
        for n in range(3):
            print('omit',n,*np.delete(values[:3],n,axis=0).mean(axis=0).round(8))
        for later in (False,True):
            for sign in (-1,1):
                g = [r for r in rows if (r['day']=='15_091a')==later and np.sign(r['cue'])==sign]
                print('later',later,sign,len(g),*[round(np.mean([r[k] for r in g]),5)
                                                 for k in ('pre','prior','target')])
                print('worst', max(g,key=lambda r:(r['target']-r['added'])**2-
                                   (r['target']-r['base'])**2))


if __name__=='__main__':
    root = Path(sys.argv[1])
    tags = markers(root)
    groups = []
    for a,b,off in PAIRS:
        links = match(tags[a[3:]],tags[b[3:]],off,a)
        if links:
            groups.append((a,off,links,pressure(root,a),pressure(root,b)))
    rows = list(cases(groups))
    score(rows,'main')
    with open(sys.argv[2],'w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for shift in (-1,1):
        score(list(cases(groups,shift)),str(shift))
    score(list(cases(groups,tight=True)),'tight')
