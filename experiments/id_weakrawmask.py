"""One omitted seed per represented query. Freeze each natural file's keys first."""
import csv
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
raw = Path(sys.argv[3]) if len(sys.argv)>3 else here
sys.path.insert(0,str(src.resolve()))
from id_weakmask import waves, read, blocks, fs, band, corr, key

streams = ['pooled','sparse','dense']
scores = ['winner','residual']
with (raw/'id-weakraw-calls.csv').open() as f:
    ref = {(v['stream'],*key(v)):v for v in csv.DictReader(f)}
assert len(ref)==408*3
cuts = {}
for name in sorted({v['file'] for v in ref.values()}):
    for s in streams:
        active = [v for v in ref.values() if v['stream']==s and v['file']==name and v['call']]
        for m in scores:
            seq = sorted([(float(v[m]),-int(v['sample'])) for v in active],reverse=True)
            assert len(seq)>=2
            cut = seq[len(seq)//2-1]
            cuts[name,s,m] = cut
            for v in active:
                assert int((float(v[m]),-int(v['sample']))>=cut)==int(v['own_'+m])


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
        seeds = {v[0]:v[2]*16 for v in b['seeds']}
        for t,k,*_ in b['queries']:
            if k not in seeds:
                continue
            frame = round(t*fs)
            query = frame+20*b['block']*fs
            for s in streams:
                v = ref[s,name,query]
                assert int(v['target'])==k and not int(v['outsider'])
                matches = [(j,min(abs(peaks[s]-frame-d))) for j,d in seeds.items() if j!=k]
                active = [(j,e) for j,e in matches if e<=160]
                r = dict(file=name,day=v['day'],block=b['block'],sample=query,target=k,
                         stream=s,remaining=len(matches),natural=v['call'],call=None,
                         kind='refused',keep_winner=0,keep_residual=0)
                if len(active)==1:
                    j,e = active[0]
                    r['call'] = j
                    r['kind'] = 'persisted' if v['call'] else 'new'
                    x = band(a,query)[768:928]
                    x -= x.mean()
                    p = query+b['offset']*fs+seeds[j]
                    r['winner'] = corr(x,band(y,p)[608:1088])
                    r['residual'] = -int(e)/fs
                    if v['call']:
                        assert int(v['call'])==j and all(abs(float(v[m])-r[m])<1e-10 for m in scores)
                    for m in scores:
                        cut = cuts[name,s,m]
                        r['cut_'+m],r['cut_negative_sample_'+m] = cut
                        r['keep_'+m] = int((r[m],-query)>=cut)
                yield r


rows = list(replay())
with (here/'id-weakrawmask-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
days = sorted({r['day'] for r in rows})
print('stream day group n timing_calls timing_refused winner_accepted winner_dropped residual_accepted residual_dropped')
for s,total in zip(streams,[33,37,166]):
    sub = [v for v in rows if v['stream']==s]
    assert len(sub)==286 and sum(v['call'] is not None for v in sub)==total
    for day in ['all'] + days + ['-'+d for d in days]:
        part = [r for r in sub if day in ('all',r['day']) or (day.startswith('-') and r['day']!=day[1:])]
        for group in ['any','one','several','persisted','new']:
            z = [v for v in part if group in ('any',v['kind'],'one' if v['remaining']==1 else 'several')]
            c = sum(v['call'] is not None for v in z)
            a,b = [sum(v['keep_'+m] for v in z) for m in scores]
            print(s,day,group,len(z),c,len(z)-c,a,c-a,b,c-b)
for m in scores:
    groups = {s:{key(v):v['call'] for v in rows if v['stream']==s and v['keep_'+m]} for s in streams}
    for x,y in combinations(streams,2):
        common = groups[x].keys() & groups[y].keys()
        print(m,x,y,'same_query',len(common),'same_seed',sum(groups[x][k]==groups[y][k] for k in common))
