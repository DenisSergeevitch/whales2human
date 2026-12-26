"""Policy-relative changes to produce a fractional lag error."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from itertools import product
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-finedeviation-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)



inputs = Path(sys.argv[1])


def study(key,name,digest):
    root = inputs if key in ('audioscreen','audiolink') else here
    return read(root/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))
hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
lagrows = study('audioguardfineties','lags','5c8ffad297801a02ab68f41be8ec8f4ac65679383f2db0ab717e1d681059e546')
for r in lagrows:
    r['chosen'] = int(r['chosen'])
    r['fine'] = float(r['fine'])
base = {r['clip']:r for r in lagrows if r['chosen']}
alternatives = [r for r in lagrows if not r['chosen']]
assert len(alternatives)==81 and len(base)==231

def parent(key,file,digest):
    return read(here/f'id-{key}-{file}.csv',digest)


choices = parent('finepolicy','choices','ad31efd405af308bbbc65b63c81f6cd24323236b542433dad7525e5543397ef3')
prior = {(r['policy'],r['clip'],r['pair']):r for r in parent('finepolicy','slots',
         '3980a63a9b7b9465bd0af6d5c5312922b1e14f8163886ffadd0b5f6a9a9e0ffe') if r['panel']=='duration'}
control = parent('fineminimal','search','a80d4cef579e7c1b2b47500d8d62b611ef2f660230210b8f454956dd64fb9a61')
domain = {i:sorted([r for r in lagrows if r['clip']==i],key=lambda r:-r['chosen']) for i in base}
source_bounds = study('audioguardfinebound','duration-slots','b9f783db6c5e7b9e499def4825d89e025aaf29feb11261acf543fb275e22955e')
history = hist['duration']
# Four choices per axis encode the original, up to two alternatives and
# the unassigned state (3). Each lookup returns an exact conditional maximum.
assert max(map(len,domain.values()))<=3
table = np.full((len(history),4,4,4),-np.inf)
for j,ids in enumerate(history):
    for ix in product(*(range(len(domain[i])) for i in ids)):
        x,y,z = [domain[i][k]['fine'] for i,k in zip(ids,ix)]
        table[(j,*ix)] = min(abs(x-y),abs(x-z))
for axis in (1,2,3):
    key = [slice(None)]*4
    key[axis] = 3
    table[tuple(key)] = table.max(axis=axis)
table = table.reshape(len(history),64)
triples = np.array(history,int)


def solve(row):
    q = row['clip']
    a,b = row['pair'].split()
    ids = q,a,b
    support = {block[i] for i in ids}
    assert len(support)==3
    dates = defaultdict(list)
    for j,t in enumerate(history):
        if day[t[0]]<day[q] and support.isdisjoint(block[i] for i in t):
            dates[day[t[0]]].append(j)
    frozen = next(s for s in slots if s['panel']=='duration' and s['clip']==q and s['pair']==row['pair'])
    assert len(dates)>=2 and ' '.join(sorted(dates))==frozen['history']
    assert sum(map(len,dates.values()))==int(frozen['trials'])
    active = [j for js in dates.values() for j in js]
    frequency = Counter(i for j in active for i in history[j] if len(domain[i])>1)
    order = sorted(frequency,key=lambda i:(-frequency[i],i))
    assert set(order).isdisjoint(ids)
    local = triples[active]
    values = table[active]
    span = np.arange(len(active))
    splits = np.cumsum([len(js) for js in dates.values()])[:-1]
    tests = {}
    for assignment in product(*(domain[i] for i in ids)):
        x,y,z = [r['fine'] for r in assignment]
        l,h = abs(x-y),abs(x-z)
        if l==h or name[a if l<h else b]==name[q]:
            continue
        cost = sum(v!=base[v['clip']] for v in assignment)
        if cost not in tests or min(l,h)<tests[cost][0]:
            tests[cost] = min(l,h),assignment
    assert tests

    def scalar(mapping):
        def distances(t):
            x,y,z = [mapping[i]['fine'] for i in t]
            return abs(x-y),abs(x-z)
        daily = {d:median(min(distances(history[j])) for j in js) for d,js in dates.items()}
        limit = median(daily.values())
        l,h = distances(ids)
        offer = name[a if l<h else b] if l!=h and min(l,h)<=limit else '-'
        return daily,limit,l,h,offer

    original = scalar(base)
    assert original[1]==float(prior[policy,q,row['pair']]['limit'])
    assert original[-1] in ('-',name[q])

    def search(cap,reverse=False):
        codes = np.full(363,3,int)
        best = cap+1
        winner = None
        stats = Counter()
        def threshold(fill):
            s = np.where(codes==3,origin,codes) if fill else codes
            selected = values[span,s[local]@np.array([16,4,1])]
            return median(np.median(v) for v in np.split(selected,splits))

        assert threshold(False)==float(row['high'])
        assert threshold(True)==original[1]
        def visit(depth,cost):
            nonlocal best,winner
            stats['nodes']+=1
            if cost>=best:
                stats['cost']+=1
                return
            if threshold(False)<target:
                stats['bound']+=1
                return
            if threshold(True)>=target:
                best = cost
                winner = dict(base)
                winner.update(zip(ids,assignment))
                for i in order[:depth]:
                    winner[i] = domain[i][codes[int(i)]]
                return
            if cost+1>=best:
                # Any cheaper completion must keep every free clip unchanged.
                stats['completion']+=1
                return
            assert depth<len(order)
            i = order[depth]
            for k in sorted(range(len(domain[i])),reverse=reverse):
                codes[int(i)] = k
                visit(depth+1,cost+int(k!=origin[int(i)]))
            codes[int(i)] = 3

        for c,(target,assignment) in sorted(tests.items(),reverse=reverse):
            visit(0,c)
        return best,winner,stats

    best,winner,stats = search(len(order)+3)
    record = dict(policy=policy,day=day[q],query=q,pair=row['pair'],variables=len(order),
                  min_changes=best if winner else '',nodes=stats['nodes'],bound=stats['bound'],
                  cost=stats['cost'],completion=stats['completion'],verify_nodes=0,
                  status='minimum' if winner else 'excluded',truth=name[q],offer='',
                  original_limit=original[1],limit='',distance='',margin='',test_changes='',history_changes='')
    if winner:
        _,smaller,cert = search(best-1,reverse=True)
        assert smaller is None
        daily,limit,l,h,offer = scalar(winner)
        assert offer not in ('-',name[q])
        changed = [i for i in base if winner[i]!=base[i]]
        assert len(changed)==best
        test_changes = sum(i in ids for i in changed)
        record.update(verify_nodes=cert['nodes'],offer=offer,limit=limit,distance=min(l,h),
                      margin=limit-min(l,h),test_changes=test_changes,history_changes=best-test_changes)
        for i in sorted(changed,key=int):
            v = winner[i]
            witnesses.append(dict(policy=policy,query=q,pair=row['pair'],clip=i,day=day[i],
                            role='query' if i==q else 'reference' if i in ids else 'history',
                            original=base[i]['set_row'],chosen=v['set_row'],lag_before=base[i]['fine'],lag_after=v['fine']))
        for d in dates:
            medians.append(dict(policy=policy,query=q,pair=row['pair'],day=d,triples=len(dates[d]),
                                original=original[0][d],selected=daily[d]))
    return record



def replay(chosen,event,expected):
    def distance(q,a,b):
        x,y,z = [chosen[i]['fine'] for i in (q,a,b)]
        return abs(x-y),abs(x-z)
    scores = [(day[t[0]],{block[i] for i in t},min(distance(*t))) for t in history]
    cache = {}
    counts = Counter()
    for r in source_bounds:
        q = r['clip']
        a,b = r['pair'].split()
        key = day[q],block[a],block[b]
        if key not in cache:
            daily = defaultdict(list)
            for d,used,v in scores:
                if d<day[q] and not used.intersection(key[1:]):
                    daily[d].append(v)
            assert len(daily)>=2
            cache[key] = median(median(g) for g in daily.values())
        cutoff = cache[key]
        l,h = distance(q,a,b)
        offer = '-' if l==h or min(l,h)>cutoff else name[a if l<h else b]
        counts['hold' if offer=='-' else 'hit' if offer==name[q] else 'error']+=1
        if event=='baseline':
            prev = prior[policy,q,r['pair']]
            assert float(prev['limit'])==cutoff and float(prev['distance'])==min(l,h)
            assert (offer if offer!='-' else '')==prev['offer']
        if offer not in ('-',name[q]):
            assert int(r['error_may']) and q=='216'
            errors.append(dict(policy=policy,changes=expected,source_pair=event,query=q,
                               pair=r['pair'],distance=min(l,h),limit=cutoff,offer=offer,truth=name[q]))
    assert sum(counts.values())==1753

    assert sum(chosen[i]!=base[i] for i in base)==expected
    checks.append(dict(policy=policy,source_pair=event,changes=expected,hits=counts['hit'],
                       errors=counts['error'],held=counts['hold']))
    if event=='baseline':
        assert not counts['error']
    else:
        assert any(z['policy']==policy and z['source_pair']==z['pair']==event for z in errors)


witnesses,medians,errors,checks,results = [],[],[],[],[]
for policy in ('high_high','high_low','low_high','low_low','residual'):
    base = {r['clip']:lagrows[int(r['set_row'])-1] for r in choices if r['policy']==policy}
    assert len(base)==231 and all(i==r['clip'] for i,r in base.items())
    origin = np.zeros(363,int)
    for i,r in base.items():
        origin[int(i)] = domain[i].index(r)
    replay(base,'baseline',0)
    batch = [solve(r) for r in source_bounds if int(r['error_may'])]
    assert len(batch)==17 and len(source_bounds)==1753
    if policy=='high_high':
        for row,prev in zip(batch,control):
            assert all(str(row[k])==prev[k] for k in ('query','pair','min_changes','status'))
    results.extend(batch)
    for result in batch:
        if result['status']=='minimum':
            chosen = dict(base)
            for r in witnesses:
                if r['policy']==policy and r['pair']==result['pair']:
                    chosen[r['clip']] = lagrows[int(r['chosen'])-1]
            replay(chosen,result['pair'],result['min_changes'])
write('search',results)
write('witnesses',witnesses)
write('medians',medians)
write('replay',errors)
write('checks',checks)
