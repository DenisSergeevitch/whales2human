"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
base,ledger = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourceunitcue-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
check(ledger,'0fc30b4a84691db3a32da20c1462c7affb83ef487e707706e47fffb4b18de094')
with ledger.open() as f:
    sessions = list(csv.DictReader(f))
from decimal import Decimal as D
from statistics import median
from fractions import Fraction
sys.path.insert(0,str(here))
from shortlist import select
_,tracks,sources,_=select(base)
panel = [r for r in sessions if int(r['catalogue'])>0 and len(tracks[r['tag']])>=16]
assert len(panel)==19
with (base/'S19A/retagged.csv').open() as f:
    events=dict(enumerate(csv.DictReader(f),2))
timings=defaultdict(list)
units={}
def shape(r):
    n=int(r['nClicks'])
    if not 3<=n<=41:
        return None
    v=[Fraction(r[f'ICI{i}']) for i in range(1,n)]
    if min(v)<=0:
        return None
    length=sum(v)
    return tuple(x/length for x in v)
for i,r in events.items():
    tag=r['Tag']
    assert units.setdefault(tag,r['Unit'])==r['Unit']
    timings[tag].append((D(r['TsTo']),i,shape(r)))

def separate(tag,start,i):
    end=start+D(events[i]['Duration'])
    groups=defaultdict(list)
    for (line,j,rec),v in zip(sources[tag],tracks[tag]):
        groups[line].append(v)
    used=[]
    values=[]
    for line,vals in groups.items():
        onset=D(events[line]['TsTo'])
        if onset<=end:
            continue
        end=onset+D(events[line]['Duration'])
        used.append(line)
        values.extend(vals)
        if len(values)>=16:
            return used,median(values[:16])
    return used,None

def only(items):
    return next(iter(items)) if len(items)==1 else ''

out=[]
for r in sorted(panel,key=lambda r:r['date']):
    d,t,n=r['date'],r['tag'],r['idn']
    start,i,x=min(timings[t])
    prior=[s for s in panel if s['date']<d]
    refs=defaultdict(list)
    freq=Counter()
    distances=[]
    for s in prior:
        tag=s['tag']
        u=units[tag]
        freq[u]+=1
        refs[s['idn']].append((u,median(tracks[tag])))
        for _,line,y in timings[tag]:
            if x and y and len(x)==len(y):
                distances.append((sum((a-b)**2 for a,b in zip(x,y)),u))
    best=min(distances)[0] if distances else None
    nearest=only({u for v,u in distances if v==best})
    frequent=only({u for u in freq if freq[u]==max(freq.values())})
    used,q=separate(t,start,i)
    assert i not in used
    unit=units[t]
    z=dict(date=d,tag=t,valid=len(tracks[t]),first=i,clicks=events[i]['nClicks'],
           first_focal=events[i]['Focal'],used='|'.join(map(str,used)),available=int(q is not None),
           unit=unit,unit_seen=int(unit in freq),known=int(n in refs),
           classes=len(freq),same_length=len(distances),units_at_length=len({u for v,u in distances}),
           target_at_length=int(any(u==unit for v,u in distances)))
    for mode,cue in [('full',None),('frequent',frequent),('nearest',nearest),('unit',unit)]:
        for batch in (['later','original'] if mode in ('full','unit') else ['later']):
            v=q if batch=='later' else median(tracks[t][:16])
            roster={k for k,a in refs.items() if cue is None or any(u==cue for u,m in a)}
            result={k for k in roster if v is not None and abs(v-median(m for u,m in refs[k]))<=D('.10')}
            out.append(dict(**z,mode=mode,batch=batch,cue=cue,unit_hit=int(cue==unit),
                            unit_wrong=int(bool(cue) and cue!=unit),gallery=len(roster),
                            result='|'.join(sorted(result)),hit=int(result=={n}),
                            wrong=int(len(result)==1 and n not in result),multi=int(len(result)>1),
                            empty=int(not result),false=int(bool(result-{n}))))
write('sessions',out)
summary=[]
for cut in (128,16):
    for mode,batch in sorted({(r['mode'],r['batch']) for r in out}):
        rows=[r for r in out if r['valid']>=cut and r['mode']==mode and r['batch']==batch]
        for omit in ['']+sorted({r['date'] for r in rows}):
            for subset in ('all','common','seen','unseen','return','absent'):
                v=[r for r in rows if r['date']!=omit and dict(all=True,common=r['available'],
                    seen=r['unit_seen'],unseen=not r['unit_seen'],**{'return':r['known']},
                    absent=not r['known'])[subset]]
                summary.append(dict(cut=cut,mode=mode,batch=batch,omit=omit,subset=subset,n=len(v),
                                     **{k:sum(r[k] for r in v) for k in
                                        ('available','unit_hit','unit_wrong','hit','wrong','multi','empty','false')}))
write('summary',summary)
