"""Frozen #1631 peak streams. Keep waveform ranks and #2327 per-file budgeting."""
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[2]).resolve()) if len(sys.argv)>2 else str(here))
from id_weakmask import waves, read, blocks, fs, band, corr, methods, counts, key

streams = ['pooled','sparse','dense']
scores = ['residual']+methods
modes = ['own','common','shared']


def replay():
    files = read('transfer')
    current = None
    for b in blocks:
        if b['sample']!='transfer':
            continue
        name = b['first']
        if name!=current:
            a,y = waves('transfer',files[name])
            current = name
        times = dict(pooled=[t for _,v in b['receiver'] for t in v],
                     dense=b['dense'], sparse=b['sparse'])
        peaks = {s:np.rint(np.array(v)*fs).astype(int) for s,v in times.items()}
        keys = [v[0] for v in b['seeds']]
        delays = np.array([v[2]*16 for v in b['seeds']])
        for t,k,*_ in b['queries']:
            frame = round(t*fs)
            query = frame+20*b['block']*fs
            features = {}
            for s in streams:
                r = dict(file=name,day=name.split('.')[1][:8],block=b['block'],sample=query,target=k,
                         outsider=int(k not in keys),call=None,hit=0,stream=s)
                residual = np.min(abs(peaks[s][None,:]-frame-delays[:,None]),axis=1)
                j,l = np.argsort(residual)[:2]
                if residual[j]<=160<residual[l]:
                    r.update(call=keys[j],hit=int(keys[j]==k),timing=(residual[l]-residual[j])/fs,
                             residual=-residual[j]/fs)
                    if not features:
                        x = band(a,query)[768:928]
                        x -= x.mean()
                        for shift,suffix in [(0,''),(-8000,'_low'),(8000,'_high')]:
                            features[suffix] = [corr(x,band(y,query+b['offset']*fs+d+shift)[608:1088])
                                                for d in delays]
                    for suffix,vals in features.items():
                        r['winner'+suffix] = vals[j]
                        r['margin'+suffix] = vals[j]-max(vals[:j]+vals[j+1:])
                yield r


rows = list(replay())
by = {s:[r for r in rows if r['stream']==s] for s in streams}
for s,c in zip(streams,[(216,24,4),(184,34,16),(90,57,2)]):
    assert len(by[s])==408 and counts([r for r in by[s] if r['call'] is not None])==c
for name in sorted({r['file'] for r in rows}):
    active = {s:[r for r in by[s] if r['file']==name and r['call'] is not None] for s in streams}
    common = min(len(v)//2 for v in active.values())
    shared = set.intersection(*(set(map(key,v)) for v in active.values()))
    for s,offered in active.items():
        for r in offered:
            r['shared'] = int(key(r) in shared)
        for mode in modes:
            pool = offered if mode!='shared' else [r for r in offered if r['shared']]
            n = common if mode=='common' else len(pool)//2
            for field in scores:
                keep = sorted(pool,key=lambda r:(-r[field],r['sample']))[:n]
                chosen = set(map(key,keep))
                for r in offered:
                    r[mode+'_'+field] = int(key(r) in chosen)
prev = Path(sys.argv[3]) if len(sys.argv)>3 else here
with (prev/'id-weakrecover-calls.csv').open() as f:
    ref = {key(v):v for v in csv.DictReader(f)}
for r in by['pooled']:
    v = ref[key(r)]
    assert v['call']==('' if r['call'] is None else str(r['call']))
    if r['call'] is not None:
        for field in ('timing','winner','margin'):
            assert int(v['keep_'+field])==r['own_'+field]
with (here/'id-weakraw-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
days = sorted({r['day'] for r in rows})
print('date stream budget method known outsiders refused_known refused_out shared offered kept hit outsider wrong lost_hit dropped_out dropped_wrong')
for day in ['all'] + days + ['-'+d for d in days]:
    for s in streams:
        part = [r for r in by[s] if day in ('all',r['day']) or (day.startswith('-') and r['day']!=day[1:])]
        calls = [r for r in part if r['call'] is not None]
        n,m = counts(part)[1],counts(calls)[1]
        for mode in modes:
            for field in scores:
                yes = [r for r in calls if r[mode+'_'+field]]
                no = [r for r in calls if not r[mode+'_'+field]]
                print(day,s,mode,field,len(part)-n,n,len(part)-n-len(calls)+m,n-m,
                      sum(r['shared'] for r in calls),len(calls),len(yes),*counts(yes),*counts(no))
