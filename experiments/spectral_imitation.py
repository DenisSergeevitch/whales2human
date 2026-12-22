"""Paired category forecasts. See spectral-imitation-plan.md."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import masked
import vowel_move as vm

root=Path(sys.argv[1])
groups=defaultdict(list)
context={}
ids=set()
with masked.checked(root,'Assayag/roles.csv').open() as f:
    for row,r in enumerate(csv.DictReader(f),2):
        c=vm.Coda(row,r)
        assert c.num not in ids
        ids.add(c.num)
        if c.tag[:3] in ('078','090','091'):
            groups[c.tag].append(c)
            context[row]=(r["REC"],r["IPI1"])
for name in ['codamd.csv','codasp.csv']:
    with vm.checked(root,'S58B/'+name).open() as f:
        ids=[r['codanum'] for r in csv.DictReader(f)]
        assert len(set(ids))==len(ids)
bad=vm.flags(groups,{k:k[:3] for k in groups})
hand,auto=[vm.labels(root,i) for i in (False,True)]


def label(c,source):
    v,duration=source.get(c.num,(None,0))
    if (c.valid and c.n>=3 and (c.tag,c.row) not in bad and
            v in ('a','i') and abs(duration-sum(c.gaps))<=.002):
        return v


def trials(a,b):
    offset,n=vm.clock(groups[a],groups[b])
    print(a,b,'offset',offset,n)
    claims=sorted((c for c in groups[b] if c.claimed),key=lambda c:c.start)
    count=Counter()
    for cue in sorted(groups[a],key=lambda c:c.start):
        if not cue.claimed:
            continue
        if not label(cue,hand):
            count['invalid cue']+=1
            continue
        copies=[c for c in groups[b] if c.focal_field=='0.0' and int(c.whale)>=2
                and vm.same(cue,c) and abs(c.start-cue.start-offset)<=.5]
        if len(copies)!=1 or min(copies[0].gaps)<=0:
            count['copy']+=1
            continue
        t=copies[0]
        if any(c.start<=t.end and c.end>t.start for c in claims):
            print('overlap',a,cue.row)
            count['overlap']+=1
            continue
        future=[c for c in claims if c.start>t.end]
        if not future or not .2<=future[0].start-t.end<=10:
            count['timing']+=1
            continue
        past=[c for c in claims if 0<t.start-c.start<=30]
        if not past:
            count['history']+=1
            continue
        prev,y=past[-1],future[0]
        if any(sum(q.start==c.start for q in claims)!=1 or not label(c,hand)
               for c in (prev,y)):
            count['ambiguous or invalid B']+=1
            continue
        count['kept']+=1
        yield cue,t,prev,y
    print(dict(count))


def report(rows,source):
    by=defaultdict(list)
    for cue,t,prev,y in rows:
        v=tuple(label(c,source) for c in (cue,prev,y))
        if None not in v:
            by[cue.tag,t.tag,cue.ctype].append((y.row,*v))
    for day in ('078','090','091'):
        scores=Counter()
        targets=set()
        for (a,b,kind),seq in by.items():
            if a[:3]!=day:
                continue
            for i,(r,x,p,y) in enumerate(seq):
                targets.add(r)
                alt=[v[1] for j,v in enumerate(seq) if i!=j] or [x]
                scores.update(rows=1,copy=int(x==y),repeat=int(p==y),
                              disagree=int(x!=p),movable=int(any(z!=x for z in alt)),
                              shift=alt.count(y)/len(alt))
        print(day,len(targets),'targets',dict(scores))


rows=[]
for x,y in [('078a','078c'),('090a','090b'),('091a','091b')]:
    rows.extend(trials(x,y))
    rows.extend(trials(y,x))
for cue,t,prev,y in rows:
    print('rows',cue.row,t.row,prev.row,y.row,repr(cue.ctype),repr(prev.ctype),
          *(label(c,hand) for c in (cue,prev,y)))
same=[r for r in rows if r[0].ctype and r[0].ctype==r[2].ctype]
for name,panel in [('primary',same),('all',rows)]:
    for source in (hand,auto):
        print(name,'manual' if source is hand else 'automated')
        report(panel,source)

# Post-review context only. Keep the frozen eligibility and scores unchanged.
offset,_=vm.clock(groups['091b'],groups['091a'])
for tag in ('091a','091b'):
    claims=sorted((c for c in groups[tag] if c.claimed),key=lambda c:c.start)
    for p,c in zip(claims,claims[1:]):
        if label(p,hand)=='a' and label(c,hand)=='i':
            print('switch',tag,p.row,c.row,p.ctype,c.ctype,c.start,
                  context[p.row][0],context[c.row][0], 'scored',any(r[3]==c for r in same))
    for c in claims:
        if c.row in (2708,2747,2750):
            matches=[(x.row,x.start) for x in groups['091a']
                     if vm.same(c,x) and abs(x.start-c.start-offset)<=.5]
            print('Sam',c.row,c.start,label(c,hand),context[c.row][0],matches)
used=set()
for cue,t,prev,y in same:
    if label(cue,hand)!=label(prev,hand):
        used.update(c.row for c in (cue,prev,y))
        if cue.tag=='091b':
            print('Sam copy',t.row,'IPI1',context[t.row][1])
print('distinct wearer rows in disagreements',len(used))
