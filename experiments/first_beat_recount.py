"""Recount first-click trial eligibility and exact timing from S19A independently."""
from decimal import Decimal
from collections import Counter, defaultdict
from bisect import bisect_right,bisect_left
from datetime import datetime
from itertools import accumulate
from statistics import mean
from types import SimpleNamespace
from pathlib import Path
import hashlib,csv,sys
CUTOFF={'061b':26830,'078a':35600,'085a':34260,'090b':32485,'106a':30655,
        '106b':32175,'114b':23390,'119a':33470,'119b':31620}
U=10**9
M=10**6
def ticks(v):
    return round(Decimal(v)*U)
def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    data=defaultdict(list)
    tags=defaultdict(set)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for x in csv.DictReader(f):
            tag=x['Tag'][2:]
            day=datetime.strptime(x['Date'][-4:]+tag[:3],'%Y%j').date().isoformat()
            tags[day].add(tag)
            role=int(x['Whale'])
            status=x['Focal']==('1.0' if role==1 else '0.0')
            t=ticks(x['TsTo'])
            g=tuple(ticks(x['ICI'+str(k)]) for k in range(1,min(41,int(x['nClicks']))))
            series=tuple(accumulate(g,initial=t))
            record=SimpleNamespace(tag=tag,day=day,role=role,valid=status,rec=x['REC'],t=t,
                marks=series,uid=int(x['codaNUM2018']),ipi=1<=float(x['IPI1'] or 0)<=10)
            data[tag].append(record)
    for day in sorted(tags):
        tag=min(tags[day]);block=data[tag]
        marks=sorted(t for c in block for t in c.marks)
        limit=U*(CUTOFF.get(tag,10**10)-30)
        recs=defaultdict(list)
        for c in block:
            recs[c.rec].append(c)
        for rec,series in sorted(recs.items()):
            yield sorted(series,key=lambda c:(c.t,c.uid)),marks,limit
def isolated(times,t,w):
    return bisect_right(times,t+w)-bisect_left(times,t-w)==1
def check(block,marks,limit):
    for i,a in enumerate(block):
        r=dict(day=a.day,tag=a.tag,rec=a.rec,mode=('to_wearer' if a.role!=1 else 'from_wearer'),
              uid=a.uid,role=a.role,ipi=int(a.ipi),start=a.t/U)
        def end(reason):
            return dict(r,status=reason)
        if not a.valid or a.t+10*M>=limit:
            yield end('credit_or_cutoff');continue
        if not isolated(marks,a.t,10*M):
            yield end('first_collision');continue
        other=[c for c in block[:i] if c.t<a.t and c.role!=1]
        if a.role==1 and not other:
            yield end('no_candidate');continue
        role=1 if a.role!=1 else other[-1].role
        r['candidate']=role
        history=[c for c in block[:i] if c.t<a.t and c.role==role]
        if len(history)<2 or not all(c.valid for c in history[-2:]):
            yield end('short_history');continue
        first,last=history[-2:]
        p=last.t-first.t
        r.update(prior1=first.uid,prior2=last.uid,period_s=p/U,age_s=(a.t-last.t)/U)
        if not U<=p<=8*U or a.t-last.t>8*U:
            yield end('history_timing');continue
        t=a.t+10*M
        r['repeat_s']=max(0,min(6,(last.t+p-t)/U))
        b=next((c for c in block[i+1:] if c.role==role and c.t>t),None)
        if b is None or b.t-t>6*U:
            yield end('absent_or_late');continue
        r['target']=b.uid
        if not b.valid or b.t>=limit:
            yield end('target_credit');continue
        if not isolated(marks,b.t,2*M):
            yield end('target_collision');continue
        r.update(wait_s=(b.t-t)/U,before_second=int(b.t<a.marks[1]),margin_s=(a.marks[1]-b.t)/U,
                 within250=int(b.t-t<=250*M),delta_s=(b.t-a.t)/U)
        yield end('scored')
def output(p,rows):
    with p.open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
if __name__=='__main__':
    source,destination=map(Path,sys.argv[1:])
    destination.mkdir(exist_ok=True,parents=True)
    records=[r for args in load(source) for r in check(*args)]
    output(destination/'records.csv',records)
    summary=[]
    for mode in ('to_wearer','from_wearer'):
        subset=[r for r in records if r['mode']==mode]
        print(mode,len(subset),Counter(r['status'] for r in subset))
        valid=[r for r in subset if r['status']=='scored']
        print('before second',sum(r['before_second'] for r in valid),'within 250',sum(r['within250'] for r in valid))
        for day in sorted({r['day'] for r in records}):
            v=[r for r in valid if r['day']==day]
            summary.append(dict(day=day,mode=mode,n=len(v),targets=len({r['target'] for r in v}),
                         before=sum(r['before_second'] for r in v),within250=sum(r['within250'] for r in v),
                         ipi=sum(r['ipi'] for r in v),mae=mean(abs(r['wait_s']-r['repeat_s']) for r in v) if v else ''))
        print('early uids',[(r['uid'],r['target']) for r in valid if r['before_second']])
    output(destination/'days.csv',summary)
