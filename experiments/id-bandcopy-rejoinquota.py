"""Equal budgets against independent linear or stationary row minima."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

helpers = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
path = helpers/'id-centre-rejointurn.py'
import runpy
assert sha256(path.read_bytes()).hexdigest()=='3ba187d3b01f80d1bc2b1f9e5e03947bf69062612dbfae680cbdc61b8aa72431'
m = runpy.run_path(str(path))
g = m['load'](helpers/'id-centre-rejoin.py')
fields = ('correct','false','entrant','departed','departed_entrant','survivor_entrant',
          'survivor_switch','survivor_wrong')


def score(a,b,departed):
    gone = a==departed
    return (a==b,a!=b,b==5,gone,gone and b==5,not gone and b==5,
            not gone and b!=5 and b!=a,not gone and b!=a)


def select(records,quota):
    # Sort on cost, pre trajectory and roster only. Outcome keys never break ties.
    ranking = sorted(records,key=lambda item:item[:3])
    assert len({x[:3] for x in ranking})==len(ranking)
    assert 0<quota<=len(ranking)
    threshold = ranking[quota-1][0]
    fixed = [z for z in ranking if z[0]<threshold]
    boundary = [z for z in ranking if z[0]==threshold]
    k = quota-len(fixed)
    outcomes = [z[-1] for z in ranking[:quota]]
    c = Counter(queries=len(records),issued=quota,tied_rows=sum(len(z[-1])>1 for z in ranking),
                selected_tied=sum(len(x)>1 for x in outcomes),boundary=len(boundary),
                slots=k,split=int(k<len(boundary)))
    for i,key in enumerate(fields):
        def lower(z):
            return min(s[i] for s in z[-1])
        def upper(z):
            return max(s[i] for s in z[-1])
        c[key] = sum(v[0][i] for v in outcomes)
        c[key+'_min'] = sum(map(lower,fixed))+sum(sorted(map(lower,boundary))[:k])
        c[key+'_max'] = sum(map(upper,fixed))+sum(sorted(map(upper,boundary),reverse=True)[:k])
        assert c[key+'_min']<=c[key]<=c[key+'_max']
    return c


def stationary(pre,post):
    vec = {i:g['features'](v)[1][-1] for i,v in pre.items()}
    y = {i:g['features'](v)[1] for i,v in post.items()}
    return np.array([[np.sqrt(np.mean((vec[i]-y[j])**2)) for j in range(6)] for i in range(5)])


out = []
for rate in (None,10000,2000,1000):
    threshold = m['threshold'](g,rate)
    budgets = defaultdict(Counter)
    rows = defaultdict(list)
    for run,index,pre,post in m['scenes'](g,rate):
        if run==0:
            continue
        linear = m['matrix'](pre,post)
        last = stationary(pre,post)
        keys = {j:tuple(post[j].ravel()) for j in post}
        assert len(set(keys.values()))==6
        for departed,ids,cost in m['variants'](linear):
            arm = 'intact' if departed is None else 'turnover'
            ref = m['choose'](cost,threshold)['both']
            roster = tuple(sorted(keys[j] for j in ids))
            budget = budgets[run,arm]
            budget['queries']+=len(ref)
            for i,j in enumerate(ref):
                if j>=0:
                    budget['issued']+=1
                    budget.update(dict(zip(fields,map(int,score(i,int(ids[j]),departed)))))
            for method,mat in [('linear',cost),('last',last[:,ids])]:
                for i,v in enumerate(mat):
                    best = min(v)
                    winners = sorted((int(ids[j]) for j in np.flatnonzero(v==best)),key=keys.get)
                    options = [tuple(map(int,score(i,w,departed))) for w in winners]
                    rows[run,arm,method].append((best,tuple(pre[i].ravel()),roster,options))
    for arm in ('intact','turnover'):
        pools = defaultdict(Counter)
        for run in (1,2,3):
            ref = budgets[run,arm]
            for k in fields:
                ref[k+'_min'] = ref[k+'_max'] = ref[k]
            for method in ('reference','linear','last'):
                c = ref if method=='reference' else select(rows[run,arm,method],ref['issued'])
                assert c['queries']==ref['queries']==(155 if arm=='intact' else 775)
                assert c['correct']+c['false']==c['issued']
                assert c['false']==c['departed']+c['survivor_wrong']
                assert c['survivor_wrong']==c['survivor_entrant']+c['survivor_switch']
                assert c['entrant']==c['departed_entrant']+c['survivor_entrant']
                pools[method].update(c)
                out.append(dict(hz=rate or 'exact',condition=arm,run=run,method=method,**c))
        for method,c in pools.items():
            out.append(dict(hz=rate or 'exact',condition=arm,run='held',method=method,**c))

with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    columns = list(dict.fromkeys(k for r in out for k in r))
    w = csv.DictWriter(f,fieldnames=columns,lineterminator='\n')
    w.writeheader()
    w.writerows(out)
