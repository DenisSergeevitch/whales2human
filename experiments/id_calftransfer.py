"""Chronological S01/S24G type changes on the same recordings."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import sys
import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
g = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
assert sha256(g.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
pool = '6070/6068'


def write(label,records):
    with (here/f'id-calftransfer-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def archive(records,workbook):
    keyed,duplicates,first = defaultdict(list),Counter(),{}
    for r in records:
        if workbook:
            day = date(1899,12,30)+timedelta(days=int(r['Date']))
            w = str(r['WhaleID'])
            kind = r['CodaName']
            unit = 'ADFJNRTUV'[int(r['Unit'])-1]
        else:
            day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            if day.year not in (2005,2007,2008,2009,2010):
                continue
            w,kind,unit = r['IDN'],r['CodaType'],r['Unit']
        first[w] = min(first.get(w,day),day)
        kind = kind.upper()
        if 'NOISE' in kind:
            kind = ''
        if not workbook and kind=='7D1':
            kind='7D'
        n = int(r['nClicks'])
        fields = ['Length' if workbook else 'Duration']+[f'ICI{i}' for i in range(1,10)]
        values = tuple(float(r[x]) for x in fields)
        key = (day,n,*(round(v,4) for v in values))
        keyed[key].append((w,kind,unit,values))
        duplicates[day,key[3:2+n]] += 1
    return keyed,duplicates,first


with s.open(encoding='utf-8-sig') as f:
    left,lc,lf = archive(csv.DictReader(f),False)
book = openpyxl.load_workbook(g,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
right,rc,rf = archive((dict(zip(header,v)) for v in sheet),True)
book.close()
rows = []
screen = Counter()
for key,v in right.items():
    d,n,length,*gaps = key
    gaps = tuple(gaps[:n-1])
    if len(v)!=1 or len(left[key])!=1:
        screen['nonunique'] += len(v)
        continue
    (w,b,u,y), = v
    (z,a,t,x), = left[key]
    if max(abs(p-q) for p,q in zip(x,y))>1e-12:
        screen['timing_disagreement']+=1
    elif u!=t:
        screen['unit_disagreement']+=1
    elif max(lc[d,gaps],rc[d,gaps])>1:
        screen['duplicate']+=1
    elif not (3<=n<=10 and length>0 and min(gaps)>0):
        screen['invalid']+=1
    elif w==pool and z in (pool,'0') or w==z and len(w)==4 and w.isdigit() and int(w):
        screen['pooled' if w==pool else 'named']+=1
        assert gaps==x[1:n]
        rows.append((d,u,w,(a,b),tuple(p/sum(gaps) for p in gaps)))
    else:
        screen['other_label']+=1
assert screen.total()==4116
print(screen)
print('Earlier S01',sorted({w for d,u,w,k,x in rows if lf.get(w,d)<rf[w]}))


def center(values):
    return tuple(map(mean,zip(*values)))


def replay(view,shared):
    training = defaultdict(lambda:defaultdict(list))
    for day,unit,w,k,x in rows:
        if w!=pool and k[view] and (not shared or all(k)):
            training[unit,k[view],len(x)][day,w].append(x)
    out = []
    for day,unit,w,k,x in rows:
        history = defaultdict(list)
        for (t,label),batch in training[unit,k[view],len(x)].items():
            if t<day:
                history[label].append(center(batch))
        templates = {i:center(v) for i,v in history.items()}
        offer = ''
        if len(templates)>=2:
            (best,i),(second,_),*_ = sorted((dist(x,v),i) for i,v in templates.items())
            radius = min(dist(templates[i],v) for j,v in templates.items() if j!=i)/2
            if best<second and best<radius:
                offer=i
        out.append((offer,tuple(sorted(templates))))
    return out


a,b,c,e = (replay(view,shared) for shared in (True,False) for view in (0,1))
details = []
summary = []
for rule,L,R in [('joint',a,b),('query_noise',a,b),('native_noise',c,e),
                 ('add_S01',a,c),('add_S24G',b,e)]:
    panels = defaultdict(list)
    cells = defaultdict(Counter)
    for (day,u,w,k,x),(p,r),(q,t) in zip(rows,L,R):
        if rule=='joint' and not all(k):
            continue
        def status(i):
            return 'hit' if i==w else 'wrong' if i else 'empty'
        group = 'pooled' if w==pool else 'named'
        part = group+('_first' if day==rf[w] else '_later')
        metrics = Counter({i+'_'+j:0 for i in ('hit','wrong','empty') for j in ('hit','wrong','empty')})
        metrics[status(p)+'_'+status(q)] += 1
        metrics.update(n=1,changed=p!=q,switch=bool(p and q and p!=q),roster_changed=r!=t,
                       left_hits=p==w,right_hits=q==w,left_wrong=bool(p and p!=w),
                       right_wrong=bool(q and q!=w),left_empty=not p,right_empty=not q)
        cells[day,u,part,*k].update(metrics)
        for subset in (group,part):
            for support,keep in [('all',True),('both',min(len(r),len(t))>=2),
                                 ('same',r==t and len(r)>=2)]:
                if keep:
                    panels[subset,support].append((day,metrics))
    for (d,u,part,i,j),v in sorted(cells.items()):
        details.append(dict(rule=rule,day=d,unit=u,panel=part,S01=i,S24G=j,**v))
    for (subset,support),v in sorted(panels.items()):
        for omit in ['']+sorted({d for d,m in v}):
            totals = Counter({k:0 for k in v[0][1]})
            for d,m in v:
                if d!=omit:
                    totals.update(m)
            summary.append(dict(rule=rule,panel=subset,support=support,omit=omit,**totals))
write('cells',details)
write('summary',summary)

# Independent replay of primary offers by whole-day updates, testing
# membership of each open ball without sorting nearest distances.
for side,reference in enumerate((a,b)):
    archive_history = defaultdict(lambda:defaultdict(list))
    for day in sorted({r[0] for r in rows}):
        waiting = defaultdict(list)
        for (d,u,w,k,x),(pred,roster) in zip(rows,reference):
            if d!=day or not all(k):
                continue
            cell = (u,k[side],len(x))
            t = {name:center(history) for name,history in archive_history[cell].items()}
            assert tuple(sorted(t))==roster
            def sq(p,q):
                return sum((i-j)**2 for i,j in zip(p,q))
            winners = {name for name,v in t.items() if len(t)>=2 and all(
                4*sq(x,v)<sq(v,z) for label,z in t.items() if label!=name)}
            assert winners==({pred} if pred else set())
            if w!=pool:
                waiting[cell,w].append(x)
        for (cell,name),batch in waiting.items():
            archive_history[cell][name].append(center(batch))
