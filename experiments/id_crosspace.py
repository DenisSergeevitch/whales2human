"""Chronological support audit for #2333 with no current-day calibration."""
import csv
import hashlib
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from id_verification import load

groups = load(Path(sys.argv[1]))
path = Path(sys.argv[2])
if hashlib.sha256(path.read_bytes()).hexdigest() != '7bee6fdbb1bcfabce84b389dbe17f8b32603f355ff1051799c93bc5339d36733':
    raise ValueError('Expected #2333 calls')
with path.open() as f:
    calls = iter(list(csv.DictReader(f)))

cells = defaultdict(set)
for key, d, n in groups:
    cells[key, d].add(n)
multi = {k:v for k,v in cells.items() if len(v)>1}
pairs = Counter((k[0], d, a, b) for (k,d), ids in multi.items()
                for a,b in combinations(sorted(ids),2))
shared = [k for k,v in pairs.items() if v>=2]
print('all cells, multi, shared pair-days, shared days', len(cells),len(multi),len(shared),len({x[1] for x in shared}))
rows = []
for (key, d, n), vs in sorted(groups.items()):
    if d.year == 2005:
        continue
    ids = {x for (k,t), names in cells.items() if k==key and t<d for x in names}
    support = {x for (k,t), names in multi.items() if k[0]==key[0] and k!=key and t<d for x in names}
    outside = support-ids
    for v in sorted(vs):
        c = next(calls)
        assert (str(d), *map(str,key), n) == tuple(c[x] for x in ('day','unit','kind','num','actual'))
        assert set(c['roster'].split())==ids
        if len(ids)<2:
            continue
        rows.append(dict(day=d,unit=key[0],kind=key[1],actual=n,status=c['status'],
                         offer=int(bool(c['shape'])),actual_supported=int(n in support),
                         enrolled=len(ids),supported=len(ids & support),challengers=len(outside),
                         full=int(bool(outside) and ids<=support),
                         prior_shared_days=len({t for u,t,a,b in shared if u==key[0] and t<d})))
assert next(calls,None) is None and len(rows)==815
with (here/'id-crosspace-support.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)

def show(tag, x):
    print(tag, len(x),sum(r['actual_supported'] for r in x),sum(bool(r['challengers']) for r in x),
          sum(r['full'] for r in x),sum(r['full']*r['actual_supported'] for r in x),
          len({r['day'] for r in x if r['actual_supported'] and r['full']}),
          sum(bool(r['prior_shared_days']) for r in x))

print('group rows actual challenger full full_actual full_actual_days prior_shared')
for s in ('return','new_id','new_type'):
    cases = [r for r in rows if r['status']==s]
    show(s,cases)
    show(s+'_offers',[r for r in cases if r['offer']])
for d,n in sorted({(x['day'],x['actual']) for x in rows if x['status']=='new_type'}):
    show(str(d)+'_'+n,[r for r in rows if (r['day'],r['actual'],r['status'])==(d,n,'new_type')])

from math import log
from statistics import mean

if len({r['day'] for r in rows if r['actual_supported'] and r['full'] and r['offer'] and r['status']=='new_type'})<3:
    raise SystemExit('Too few eligible dates')
with path.open() as f:
    queries = iter([r for r in csv.DictReader(f) if int(r['size'])>=2])
output = []
for (key,d,n), vs in sorted(groups.items()):
    old = sorted(t for k,t in cells if k==key and t<d)
    ids = {x for t in old for x in cells[key,t]}
    if d.year == 2005 or len(ids)<2:
        continue
    def avg(k,t):
        return mean(v[-1] for x in cells[k,t] for v in groups[k,t,x])
    center = mean(log(avg(key,t)) for t in old)
    latest = Counter({x:len(groups[key,old[-1],x]) for x in cells[key,old[-1]]})
    top = [x for x in latest if latest[x]==max(latest.values())]
    byname = defaultdict(lambda:defaultdict(list))
    for (k,t), names in multi.items():
        if k[0]==key[0] and k!=key and t<d:
            base = avg(k,t)
            for x in names:
                byname[x][t].append(log(mean(v[-1] for v in groups[k,t,x])/base))
    pace = {x:mean(mean(a) for a in history.values()) for x,history in byname.items()}
    for v in sorted(vs):
        c = next(queries)
        r = rows[len(output)]
        val = log(v[-1])-center
        near = sorted((abs(val-pace[x]),x) for x in ids & pace.keys())
        far = sorted((abs(val-pace[x]),x) for x in pace.keys()-ids)
        veto = bool(r['full'] and far[0][0]<near[0][0])
        challenger = far[0][1] if veto and (len(far)==1 or far[0][0]<far[1][0]) else ''
        output.append(dict(**r, shape=c['shape'], frequency=c['frequency'],
                           latest=top[0] if len(top)==1 else '', pace_query=val,
                           in_error=near[0][0] if near else '', out_error=far[0][0] if far else '',
                           challenger=challenger, veto=int(veto), kept='' if veto else c['shape']))
with (here/'id-crosspace-results.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
    w.writeheader()
    w.writerows(output)
def totals(tag, items):
    out = dict(group=tag,rows=len(items))
    for name in ('frequency','latest','shape','kept'):
        for status in ('return','new_type','new_id'):
            active = [r for r in items if r['status']==status and r[name]]
            out[name+'_'+status] = len(active)
            if status=='return':
                out[name+'_correct'] = sum(r[name]==r['actual'] for r in active)
    out['recovered'] = sum(r['challenger']==r['actual'] and r['status']=='new_type' for r in items)
    out['net'] = out['shape_new_type']-out['kept_new_type']-out['shape_correct']+out['kept_correct']
    return out

offered = [r for r in output if r['offer']]
summary = [totals('all',output),totals('offered',offered),totals('eligible_offers',[r for r in offered if r['full']])]
for cat in ('day','actual'):
    for val in sorted({r[cat] for r in offered}):
        for omit in (True,False):
            summary.append(totals(('omit_' if omit else 'only_')+str(val),
                                  [r for r in offered if (r[cat]==val)!=omit]))
with (here/'id-crosspace-summary.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=summary[0],lineterminator='\n')
    w.writeheader()
    w.writerows(summary)
