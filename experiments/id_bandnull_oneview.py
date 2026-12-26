"""One-view and no-view propagation for intact candidate rows from #2510."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import dist
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent
root, ledger = map(Path,sys.argv[1:])
pinned = {'pulse_portability.py': '6103bd0803efbabf09cc2bc8ec9099e52b3e11047cd8ff545b9f47c948129f04', 'id-pairlabels-oneview.csv': '9dd75d9b6cef5be8b15e83a3087a5bba343767d86225f915d85c3d0a7875faef', 'id-pairlabels-summary.csv': '91a967ab5c0732625cddd54009c1d25b43aef3dd9f64a5c0ab71a1a6eb70f19a'}


def source(name):
    raw = (here/name).read_bytes()
    assert sha256(raw).hexdigest() == pinned[name]
    return raw.decode()


def load(path,pin):
    assert sha256(path.read_bytes()).hexdigest()==pin
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


tagfile = root/'S19A/retagged.csv'
tags = load(tagfile,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
cat = load(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
links = load(ledger,'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
pp = {'__name__':'prior'}
exec(source('pulse_portability.py'),pp)
sys.argv = [sys.argv[0],str(tagfile)]
old = [(a.line,b.line) for x,y in pp['load']()[0] for a,b in pp['linked'](x,y)[1]]
new = [(int(r['line']),int(r['other_line'])) for r in links if r['table']=='S19A' and r['part']=='0']
assert len(old)==305 and len(new)==455

counts = Counter()
records = []
for r in cat:
    day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
    if int(r['nClicks'])!=5:
        continue
    g = tuple(round(float(r[f'ICI{k}'] or 0),4) for k in range(1,5))
    counts[day,g]+=1
    w,u = r['IDN'],r['Unit']
    if (r['CodaType'].upper()=='5R1' and round(float(r['Duration']),4)>0 and min(g)>0
        and len(u)==1 and u.isalpha() and len(w)==4 and w.isdigit() and int(w)>0):
        records.append((day,g,r['codaNUM2018'],u,w))
days = defaultdict(list)
late = {}
for d,g,i,u,w in records:
    if counts[d,g]==1:
        days[d].append((i,u,w,tuple(x/sum(g) for x in g)))
        if d.year>2010:
            late[i] = w
assert sum(map(len,days.values()))==488 and len(late)==200


def pairs(edges):
    g = defaultdict(set)
    for a,b in edges:
        i,j = [tags[k-2]['codaNUM2018'] for k in (a,b)]
        g[i].add(j)
        g[j].add(i)
    result = set()
    for i in late:
        pending,comp = [i],{i}
        while pending:
            for j in g[pending.pop()]-comp:
                comp.add(j)
                pending.append(j)
        names = tuple(sorted(comp & late.keys()))
        if len(names)>1:
            assert len(names)==2 and len({late[x] for x in names})==2
            result.add(names)
    return sorted(result)


prior,current = pairs(old),pairs(new)
assert len(prior)==8 and len(current)==10 and set(prior)<set(current)


@lru_cache(None)
def center(values):
    return tuple(map(mean,zip(*values)))


def scores(rows,roster):
    # The published strict half-neighbour radius is applied only to unique winners.
    templates = [(w,center(daymeans)) for w,daymeans in roster.items()]
    radii = {}
    out = {}
    for i,w,x in rows:
        costs = [(dist(x,v)**2,j) for j,(_,v) in enumerate(templates)]
        best = min(costs,default=None)
        winner = None
        if len(costs)>=2 and sum(c-best[0]<=1e-12 for c,j in costs)==1:
            k = best[1]
            name,v = templates[k]
            if k not in radii:
                radii[k] = min(dist(v,z) for j,(_,z) in enumerate(templates) if j!=k)/2
            if dist(x,v)<radii[k]:
                winner = name
        out[i] = (int(w not in roster),int(winner==w),int(winner is not None and winner!=w),int(winner is None))
    return out


def evaluate(events,allow_none):
    byday = sorted(days.items())
    active = {i:j for j,p in enumerate(events) for i in p}
    options = [([None,*p] if allow_none else list(p)) for p in events]
    # Branch only after scoring the entire day against the unchanged prior.
    # Cache identical day means and reuse the fully frozen scores across branches.
    frozen = {}
    keys = [('frozen','local'),('frozen','global'),('refit','local'),('refit','global')]
    hist = Counter()

    def walk(k,history,total,fixed=False):
        if k==len(byday):
            if not fixed:
                for key,vals in zip(keys,total):
                    hist[key+tuple(vals)]+=1
            return
        d,batch = byday[k]
        local = defaultdict(list)
        for i,u,w,x in batch:
            local[u].append((i,w,x))
        pred = [{},{}]
        if d.year>2010:
            for u,items in local.items():
                pred[0].update(scores(items,history.get(u,{})))
            pred[1] = scores([r for items in local.values() for r in items],history.get('*',{}))
            if fixed:
                frozen[d] = pred
        ids = sorted({active[i] for i,*_ in batch if i in active})
        assert all(set(events[j])<={i for i,*_ in batch} for j in ids)
        choices = [()] if fixed else product(*(options[j] for j in ids))
        for keep in choices:
            vals = [list(v) for v in total]
            additions = defaultdict(list)
            for i,u,w,x in batch:
                if not fixed and i in active and i not in keep:
                    continue
                if d.year>2010:
                    for part,results in zip(vals,frozen[d]+pred):
                        for b,count in enumerate(results[i]):
                            part[b]+=count
                for scope in (u,'*'):
                    additions[scope,w].append(x)
            h = {s:dict(y) for s,y in history.items()}
            for (s,w),v in additions.items():
                names = h.setdefault(s,{})
                names[w] = names.get(w,())+(center(tuple(v)),)
            walk(k+1,h,vals,fixed)
    for fixed in (True,False):
        walk(0,{},[[0]*4 for _ in keys],fixed)
    assert sum(hist.values())==4*(3 if allow_none else 2)**len(events)
    return hist


prior_hist = evaluate(prior,False)
original = csv.DictReader(source('id-pairlabels-oneview.csv').splitlines())
assert prior_hist==Counter({(r['mode'],r['method'],*(int(float(r[k])) for k in
    ('missing','right','wrong','abstain'))):int(r['choices']) for r in original})
print('old histograms matched',len(prior_hist),flush=True)
rows = []
for events in (prior,current):
    hist = evaluate(events,True)
    check = Counter()
    for (mode,method,missing,right,wrong,hold),n in sorted(hist.items()):
        neither = 200-len(events)-right-wrong-hold
        if not neither:
            check[mode,method,missing,right,wrong,hold] = n
        rows.append(dict(pairs=len(events),neither=neither,mode=mode,method=method,
                         missing=missing,right=right,wrong=wrong,hold=hold,choices=n))
    if events==prior:
        assert check==prior_hist
        for r in csv.DictReader(source('id-pairlabels-summary.csv').splitlines()):
            if r['panel']=='no_double':
                x, = [v for v in rows if v['neither']==8 and v['mode']==r['mode'] and v['method']==r['method']]
                assert all(x[a]==float(r[b]) for a,b in [('right','right'),('wrong','wrong'),
                           ('hold','abstain'),('missing','missing')])
    print('done',len(events),flush=True)
with (here/'id-bandnull-oneview.csv').open('w',newline='') as f:
    out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
