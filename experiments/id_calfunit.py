"""Chronological routing with hidden query type and unit."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import mean
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
path = Path(sys.argv[1])/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
pool = '6070/6068'
rows = []
copies = Counter()
first = {}
for v in sheet:
    r = dict(zip(header,v))
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    name = str(r['WhaleID'])
    n = int(r['nClicks'])
    key = (int(r['Unit']),r['CodaName'],n)
    gaps = tuple(round(float(r[f'ICI{i}']),4) for i in range(1,n))
    duration = round(float(r['Length']),4)
    copies[day,gaps]+=1
    first[name] = min(first.get(name,day),day)
    rows.append((day,name,key,gaps,duration))
book.close()
assert len(rows)==4116 and len(first)==18
pool_days = {d for d,w,*_ in rows if w==pool}
assert len(pool_days)==5


def write(label,records):
    with (here/f'id-calfunit-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def center(v):
    return tuple(map(mean,zip(*v)))

def closest(x,templates):
    if not templates:
        return ''
    ranked = sorted((dist(x,v),k) for k,v in templates.items())
    if len(ranked)>1 and ranked[0][0]==ranked[1][0]:
        return ''
    return ranked[0][1]


def offer(x,unit,n,kind,profiles):
    if x is None:
        return 'invalid',''
    if not kind:
        return 'no_route',''
    roster = profiles.get((unit,n,kind),{})
    if len(roster)<2:
        return 'small',''
    w = closest(x,roster)
    if w and dist(x,roster[w]) < min(dist(roster[w],v) for i,v in roster.items() if i!=w)/2:
        return 'issued',w
    return 'radius',''


def global_search(x,n,centroids,profiles):
    route = closest(x,centroids.get(n,{})) if x else ''
    return route,offer(x,None,n,route,profiles),offer(x,None,n,'*',profiles)


history = defaultdict(lambda:defaultdict(list))
classes = defaultdict(lambda:defaultdict(list))
prior_units = {}
totals = defaultdict(Counter)
daily = defaultdict(Counter)
paired = defaultdict(Counter)
for day in sorted({r[0] for r in rows}):
    profiles = {k:{w:center(v) for w,v in ref.items()} for k,ref in history.items()}
    centroids = {n:{t:center(v) for t,v in ref.items()} for n,ref in classes.items()}
    add_id,add_type,add_unit = defaultdict(list),defaultdict(list),{}
    for d,w,(unit,kind,n),g,length in rows:
        if d!=day:
            continue
        valid = 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1
        x = tuple(i/sum(g) for i in g) if valid else None
        route,routed,merged = global_search(x,n,centroids,profiles)
        supplied = kind if kind!='NOISE' else ''
        modes = dict(manual=supplied,routed=route,merged='*')
        decisions = {('global','routed'):routed,('global','merged'):merged,
                     ('global','manual'):offer(x,None,n,supplied,profiles)}
        for mode,t in modes.items():
            decisions['local',mode] = offer(x,unit,n,t,profiles)
        named = len(w)==4 and w.isdigit() and int(w)>0
        panel = 'named' if named else 'pooled' if w==pool else 'unknown'
        labels = [panel,'all']
        if named or w==pool:
            labels.append(panel+('_first' if first[w]==day else '_later'))
        outcomes = {}
        for (scope,mode),(reason,pred) in decisions.items():
            cross = bool(pred) and prior_units[pred]!=unit
            assert not cross or scope=='global'
            outcome = ('empty' if not pred else 'cross' if cross else 'unknown' if panel=='unknown'
                       else 'hit' if pred==w else 'within')
            outcomes[scope,mode] = outcome
            measures = Counter({s:int(s==reason) for s in ['invalid','no_route','small','radius','issued']})
            measures.update(n=1,cross_unit=cross,hit=outcome=='hit',wrong=panel!='unknown' and
                            outcome in ('within','cross'),wrong_cross=panel!='unknown' and cross,
                            wrong_within=outcome=='within')
            for label in labels:
                totals[label,scope,mode].update(measures)
                daily[label,scope,mode,day].update(measures)
        for mode in modes:
            l,r = ('local',mode),('global',mode)
            support = ('previously_competitive' if decisions[l][0] in ('issued','radius') else
                       'newly_competitive' if decisions[r][0] in ('issued','radius') else 'unsupported')
            for label in labels:
                paired[label,mode,support,'unit'][outcomes[l],outcomes[r]]+=1
        for scope in ('local','global'):
            for mode in ('manual','merged'):
                for label in labels:
                    paired[label,scope,mode,'routing'][outcomes[scope,mode],outcomes[scope,'routed']]+=1
        if named:
            assert prior_units.get(w,unit)==unit and add_unit.setdefault(w,unit)==unit
        if x and supplied and w!=pool:
            add_type[n,kind].append(x)
            if named:
                for t in (kind,'*'):
                    for u in (unit,None):
                        add_id[(u,n,t),w].append(x)
    prior_units.update(add_unit)
    for (n,t),v in add_type.items():
        classes[n][t].append(center(v))
    for (k,w),v in add_id.items():
        history[k][w].append(center(v))
assert len(prior_units)==15
for mode,h,e,pool_errors,unknown in [('manual',143,85,4,26),('routed',139,85,5,18),
                                    ('merged',197,138,46,40)]:
    z=totals['named','local',mode]
    assert (z['hit'],z['wrong'])==(h,e)
    assert totals['pooled','local',mode]['wrong']==pool_errors
    assert totals['unknown','local',mode]['issued']==unknown
summary = []
for (label,scope,mode),total in sorted(totals.items()):
    for omit in ['']+sorted(d for l,s,m,d in daily if (l,s,m)==(label,scope,mode)):
        counts = total.copy()
        if omit:
            counts.subtract(daily[label,scope,mode,omit])
        summary.append(dict(panel=label,scope=scope,mode=mode,omit=omit,**counts))
write('summary',summary)
write('pairs',[dict(panel=l,comparison=c,condition=m,subset=s,left=i,right=j,n=n)
               for (l,m,s,c),a in sorted(paired.items()) for (i,j),n in sorted(a.items())])
# Independent check on scored names and pooled labels. Build histories
# backward from each query day and use all open balls, without ranking IDs.
def valid_for_check(day,n,g,length):
    return 3<=n<=10 and length>0 and min(g)>0 and copies[day,g]==1

check = Counter()
for d in sorted({r[0] for r in rows}):
    types,ids = defaultdict(lambda:defaultdict(list)),defaultdict(lambda:defaultdict(list))
    for day,w,(u,k,n),g,length in rows:
        if day>=d or k=='NOISE' or w==pool or not valid_for_check(day,n,g,length):
            continue
        vector = tuple(v/sum(g) for v in g)
        types[n,k][day].append(vector)
        if w.isdigit() and len(w)==4:
            for t in (k,'*'):
                ids[u,n,t,w][day].append(vector)
    for day,w,(u,k,n),g,length in rows:
        if day!=d or (w!=pool and len(w)!=4) or not valid_for_check(day,n,g,length):
            continue
        def sq(a,b):
            return sum((p-q)**2 for p,q in zip(a,b))
        x = tuple(v/sum(g) for v in g)
        ranking = sorted((sq(x,center([center(v) for v in group.values()])),i)
                         for (count,i),group in types.items() if count==n)
        route = ranking[0][1] if ranking and (len(ranking)==1 or ranking[0][0]<ranking[1][0]) else ''
        for mode,choice in [('routed',route)]:
            candidates = {name:center([center(v) for v in group.values()])
                          for (unit,count,t,name),group in ids.items() if (count,t)==(n,choice)}
            for name,a in candidates.items():
                if len(candidates)>=2 and all(4*sq(x,a)<sq(a,b) for i,b in candidates.items() if i!=name):
                    check['pooled' if w==pool else 'named',mode,'hit' if w==name else 'wrong'] += 1
for (panel,mode,metric),v in check.items():
    assert totals[panel,'global',mode][metric]==v
print(check)
