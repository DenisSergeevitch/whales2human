"""Reapply #3540 eligibility and transfer frozen fits to the other groups."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv
import math
import runpy
import sys
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
model = runpy.run_path(str(HERE/'model.py'))
p = model['parent']
integer,number = p['integer'],p['number']


def groups(R,C):
    read = p['read']
    roles,calls = read(Path(R),p['R']),read(Path(C),p['C'])
    pairs = read(HERE.parents[1]/'tools/coda-pairs.csv',p['PAIRS'])
    selected = p['roster'](roles,calls,pairs)
    ri,ci = p['index'](roles),p['index'](calls)
    reject,edges = p['flagged'](pairs)
    cells = defaultdict(list)
    for i,r in roles.items():
        tag = r['Tag']
        d,k = p['parse_date'](r['Date']),integer(r['codaNUM2018'])
        if tag not in p['TAGS'] or d!=p['TAGS'][tag] or not k or k<=0:
            continue
        if len(ri[d,k])!=1 or len(ci[d,k])!=1:
            continue
        j, = ci[d,k]
        c = calls[j]
        role,t = integer(r['Focal']),number(r['TsTo'])
        if role not in (0,1) or t is None or ('S19A',i) in reject or ('DominicaCodas',j) in reject:
            continue
        n = integer(c['nClicks'])
        if not n or not 3<=n<=10 or integer(r['nClicks'])!=n:
            continue
        a,b = [[number(row[f'ICI{l}']) for l in range(1,n)] for row in (r,c)]
        if any(not x or not y or min(x,y)<=0 or abs(x-y)>Decimal('.00101') for x,y in zip(a,b)):
            continue
        if any(c[key].upper() in p['MISSING'] for key in ('Unit','CodaType')):
            continue
        cells[d,c['Unit'],c['CodaType'],n].append(p['Event'](t,k,role,i,j,math.log(float(sum(b)))))
    eligible = {key:sorted(v,key=lambda e:e.time) for key,v in sorted(cells.items())
                if len(v)>=10 and len({e.role for e in v})==2
                and len({e.key for e in v})==len({e.time for e in v})==len(v)
                and p['centered'](v)[1]>1e-18}
    assert len(eligible)==24
    for key,v in selected:
        assert eligible[key]==v
    rows = [e for v in eligible.values() for e in v]
    refs = {('S19A',e.rline):e.rline for e in rows}
    refs.update({('DominicaCodas',e.cline):e.rline for e in rows})
    assert len(refs)==2*len(rows)
    bad = {refs[x] for a,b in edges if a in refs and b in refs for x in (a,b)}
    extra = [(key,v) for key,v in eligible.items() if key not in dict(selected)]
    assert len(extra)==11
    return selected,extra,bad,roles,calls


def unit(d):
    return '2015-03-31' if d=='2015-04-01' else d


def data(R,C):
    selected,extra,bad,_,calls = groups(R,C)
    def table(roster,testing):
        rows = []
        for g,((date,_,kind,n),v) in enumerate(roster):
            day = date.isoformat()
            u = unit(day)
            seen = {key[2] for key,_ in selected if unit(key[0].isoformat())!=u}
            def shape(e):
                a = np.array([float(calls[e.cline][f'ICI{i}']) for i in range(1,n)])
                return a/a.sum()
            for a,b in zip(v,v[1:]):
                if testing and (a.rline in bad or b.rline in bad):
                    continue
                gap = math.log(float(b.time-a.time))
                x = [gap,gap**2,a.value,b.value,abs(b.value-a.value),abs(shape(a)-shape(b)).sum()]
                rows.append((x,a.role^b.role,day,u,g,a.role,testing and kind not in seen))
        return dict(zip('X y day unit group prev novel'.split(),map(np.array,zip(*rows)),strict=True))
    return table(selected,False),table(extra,True)


def logits(train,test):
    out = np.empty((len(test['y']),2))
    for u in np.unique(test['unit']):
        a = train['unit']!=u
        b = test['unit']==u
        X = np.vstack((train['X'][a],test['X'][b]))
        y = np.r_[train['y'][a],np.zeros(sum(b))]
        for j in (0,1):
            out[b,j] = model['fit'](X[:,:5+j],y,np.arange(len(y))<sum(a))
    return out


def mean_loss(loss,test,k):
    return np.mean([np.mean([loss[k & (test['day']==d)].mean(axis=0)
                             for d in np.unique(test['day'][k & (test['unit']==u)])],axis=0)
                    for u in np.unique(test['unit'][k])],axis=0)


def report(R,C):
    train,test = data(R,C)
    orig = model['load'](R,C)
    for name,v in zip(('X','y','day','unit'),orig):
        if name=='X':
            assert np.max(abs(train[name]-v))<1e-12
        else:
            assert np.array_equal(train[name],v)
    z = logits(train,test)
    y = test['y']
    loss = np.logaddexp(0,z)-y[:,None]*z
    with (HERE/'transfer.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('scope groups units pairs changes base shape unit_gain pair_gain'.split())
        for name,k in [('all',np.ones(len(y),bool)),('novel',test['novel']),
                       *[(d,test['day']==d) for d in np.unique(test['day'])],
                       *[('omit_'+u,test['unit']!=u) for u in np.unique(test['unit'])]]:
            if not any(k):
                print(name,'empty')
                continue
            b,s = mean_loss(loss,test,k)
            out.writerow([name,len(set(test['group'][k])),len(set(test['unit'][k])),sum(k),sum(y[k]),
                          *(f'{x:.9f}' for x in (b,s,b-s,np.mean(loss[k,0]-loss[k,1])))])
    for j in (0,1):
        for cutoff in (.5,.9):
            pr = expit(z[:,j])
            switch = pr>=cutoff
            keep = switch | (1-pr>=cutoff)
            focal = keep & (switch!=test['prev'])
            target = test['prev']^y
            print(j,cutoff,'decided/errors/assigned1/false1/true opportunities',
                  sum(keep),sum(keep & (switch!=y)),sum(focal),sum(focal & (target==0)),sum(target))


if __name__ == '__main__':
    report(*map(Path,sys.argv[1:]))
