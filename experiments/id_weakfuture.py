"""Chronological score cutoffs for the automatic-only extension of lagtag."""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
sys.path.insert(0,str(src.resolve()))
from id_weakmask import waves, read, blocks, fs, band, corr, key

methods = ['winner','residual','winner_low','winner_high','timing']


def replay(panel, mask=False):
    files = read(panel)
    current = None
    for b in blocks:
        if b['sample'] != panel:
            continue
        name = b['first']
        if name!=current:
            a,y = waves(panel, files[name])
            current = name
        pool = np.array([round(t*fs) for _,v in b['receiver'] for t in v])
        seeds = {v[0]:v[2]*16 for v in b['seeds']}
        for event in b['queries']:
            frame = round(event[0]*fs)
            query = frame+20*b['block']*fs
            r = dict(file=name,day=name.split('.')[1][:8],block=b['block'],sample=query)
            if panel=='interior':
                t = event[1]
                if mask and t not in seeds:
                    continue
                r.update(kind='mask' if mask else 'known' if t in seeds else 'outside',target=t)
            errors = sorted((min(abs(pool-frame-d)),k) for k,d in seeds.items()
                            if not mask or k!=t)
            call = errors[0][1] if sum(e<=160 for e,_ in errors)==1 else None
            if panel=='interior':
                r.update(call=call,hit=int(t==call))
            if call is not None:
                r['residual'] = -int(errors[0][0])
                if not mask:
                    r['timing'] = int(errors[1][0]-errors[0][0])
                x = band(a,query)[768:928]
                x -= x.mean()
                p = query+b['offset']*fs+seeds[call]
                for shift,suffix in [(0,''),(-8000,'_low'),(8000,'_high')]:
                    r['winner'+suffix] = corr(x,band(y,p+shift)[608:1088])
            if panel=='interior' or call is not None:
                yield r


history = list(replay('transfer'))
days = sorted({f.split('.')[1][:8] for f in read('interior')})
frozen = {}
for d in days:
    prev = [r for r in history if r['day']<d]
    n = 134 if d<'20191105' else 244
    assert len(prev)==n
    frozen[d] = {m:float(np.median([v[m] for v in prev])) for m in methods}
    print(d,'history',n,sorted({v['day'] for v in prev}),frozen[d])
natural = list(replay('interior'))
with (src/'id-weakmask-calls.csv').open() as f:
    ref = {key(r):r for r in csv.DictReader(f)}
assert len(natural)==len(ref)==124
quota = {}
for name in sorted({r['file'] for r in natural}):
    part = [r for r in natural if r['file']==name and r['call'] is not None]
    assert len(part)>=2
    for m in methods:
        ranks = sorted([(r[m],-r['sample']) for r in part],reverse=True)
        quota[name,m] = ranks[len(part)//2-1]
masked = list(replay('interior',True))
assert len(masked)==99 and sum(r['call'] is not None for r in masked)==6
rows = natural+masked
for r in rows:
    masked_trial = r['kind']=='mask'
    if not masked_trial:
        v = ref[key(r)]
        assert v['call']==('' if r['call'] is None else str(r['call']))
    for m in methods:
        if masked_trial and m=='timing':
            continue
        r['prior_'+m] = int(m in r and r[m]>=frozen[r['day']][m])
        r['quota_'+m] = int(m in r and (r[m],-r['sample'])>=quota[r['file'],m])
        if not masked_trial and m!='residual' and m in r:
            assert r['quota_'+m]==int(v['keep_'+m])
with (here/'id-weakfuture-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('unit kind n initially_refused method quota hit wrong additionally_refused prior hit wrong additionally_refused gained_hits lost_hits')
for u in ['all'] + days + sorted({r['file'] for r in rows}):
    for k in ('known','outside','mask'):
        part = [r for r in rows if r['kind']==k and u in ('all',r['day'],r['file'])]
        calls = [r for r in part if r['call'] is not None]
        for m in methods:
            if k=='mask' and m=='timing':
                continue
            q,p = 'quota_'+m,'prior_'+m
            stats = []
            for field in [q,p]:
                kept = [v for v in calls if v[field]]
                h = sum(v['hit'] for v in kept)
                stats.extend([len(kept),h,len(kept)-h,len(calls)-len(kept)])
            print(u,k,len(part),len(part)-len(calls),m,*stats,
                  sum(v['hit'] and v[p] and not v[q] for v in calls),
                  sum(v['hit'] and v[q] and not v[p] for v in calls))
