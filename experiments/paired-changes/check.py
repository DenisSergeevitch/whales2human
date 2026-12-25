"""Independent CSV reconstruction and explicit circular rotations."""
import csv
import sys
from collections import defaultdict,Counter
from decimal import Decimal as D
from math import prod,log
from statistics import fmean
from pathlib import Path

root,out = map(Path,sys.argv[1:])
sections = defaultdict(set)
with (root/'dialogues.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['REC'].startswith('sw061b'):
            sections[D(r['TsTo'])].add(r['REC'][6:9])
s,e,k,n,rate,role,good = {},{},{},{},{},{},{}
blocks = defaultdict(list)
with (root/'roles.csv').open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        s[i] = D(r['TsTo']).quantize(D('.0000001'))
        if rec=='sw061b00':
            sec, = sections[s[i]]
            rec += '_'+sec
        g = [D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks'])))]
        g = list(filter(bool,g))
        good[i] = min(g)>=D('.01')
        e[i] = s[i]+sum(g)
        role[i] = int(r['Whale'])
        k[i] = r['guy_coda_type']
        n[i] = len(g)+1
        rate[i] = len(g)/sum(g)
        blocks[rec].append(i)
before = {}
old,groups = defaultdict(list),defaultdict(list)
for rec,ids in blocks.items():
    ids.sort(key=s.get)
    for r in set(role[i] for i in ids):
        seq = [i for i in ids if role[i]==r]
        for u,a in zip(seq,seq[1:]):
            if good[u] and good[a] and 0<s[a]-e[u]<=8:
                before[a] = u
    for b in ids:
        if role[b]!=1 or b not in before:
            continue
        p = before[b]
        for legacy in (True,False):
            if legacy:
                if p not in before or before[p] not in before:
                    continue
                if len({(k[i],n[i]) for i in (p,before[p],before[before[p]])})>1:
                    continue
                valid = [i for i in ids if role[i]!=1 and 0<=e[p]-e[i]<=8]
            else:
                valid = [i for i in ids if role[i]!=1 and e[p]<e[i]<s[b]]
            if not valid:
                continue
            valid.sort(key=lambda i:(e[i],i))
            a = valid[-1]
            if a not in before or (not legacy and len(valid)>1 and e[a]==e[valid[-2]]):
                continue
            dest = old if legacy else groups
            dest[rec,role[a]].append((before[a],a,p,b))


def flags(row):
    u,a,p,b = row
    return int(k[u]!=k[a]),int(k[p]!=k[b])


def shifts(rows):
    for j in range(len(rows)):
        yield rows[j:]+rows[:j]


ref = [q.split() for q in out.read_text().splitlines() if q.startswith('case ')]
actual = [(rec,r,*row,*flags(row),before.get(row[0],0)) for (rec,r),rows in groups.items() for row in rows]
assert sorted(tuple(map(str,t)) for t in actual)==sorted(tuple(q[1:]) for q in ref)
print('verified',len(actual),len(groups),len(blocks),sum(map(len,blocks.values())))
zero = []
for rows in old.values():
    f = list(map(flags,rows))
    zero.append(fmean(not any(a[0] and b[1] for a,b in zip(g,f)) for g in shifts(f)))
print('legacy',Counter(flags(row) for rows in old.values() for row in rows),prod(zero))


def handoff(rows,depth):
    tally = Counter()
    for j in range(depth,len(rows)):
        window = rows[j-depth:j+1]
        if any(x[1]!=y[0] or x[3]!=y[2] for x,y in zip(window,window[1:])):
            continue
        oldflags = list(map(flags,window[:-1]))
        last = flags(rows[j])
        for side in (0,1):
            if all(not a[side] for a in oldflags):
                active = any(a[1-side] for a in oldflags)
                hit = last[side] and not last[1-side]
                tally[int(active),int(hit)] += 1
                if active and depth==2:
                    print('opportunity',window,side,last)
    return tally


def metrics(sub):
    f = [flags(row) for rows in sub.values() for row in rows]
    joint = f.count((1,1))
    expected = 0
    opp,base,err,ctrl = 0,0,0,0
    total = 0
    for rows in sub.values():
        t = list(map(flags,rows))
        expected += fmean(sum(a[0]*b[1] for a,b in zip(v,t)) for v in shifts(t))
        z = [(log(rate[u]/rate[a]),log(rate[p]/rate[b])) for u,a,p,b in rows
             if (k[u],n[u])==(k[a],n[a]) and (k[p],n[p])==(k[b],n[b])]
        if z:
            total+=len(z)
            opp+=sum(x*y<0 for x,y in z)
            base+=fmean(sum(x[0]*y[1]<0 for x,y in zip(v,z)) for v in shifts(z))
            err+=sum(abs(x+y) for x,y in z)
            ctrl+=fmean(sum(abs(x[0]+y[1]) for x,y in zip(v,z)) for v in shifts(z))
    return len(f),joint,round(expected,4),total,opp,round(base,4),round(err/total,6),round(ctrl/total,6)


print('primary',metrics(groups))
for day in sorted(set(rec[2:6] for rec,r in groups)):
    print('omit',day,metrics({key:v for key,v in groups.items() if key[0][2:6]!=day}))
clear = {key:[x for x in v if s[x[1]]>e[x[2]]] for key,v in groups.items()}
print('clear',metrics({key:v for key,v in clear.items() if v}))
for depth in (1,2):
    print('handoff',depth,sum((handoff(v,depth) for v in groups.values()),Counter()))
for mode in ('rate','period'):
    zall,expected = [],[]
    for rows in groups.values():
        z = []
        for u,a,p,b in rows:
            if mode=='rate':
                if (k[u],n[u])!=(k[a],n[a]) or (k[p],n[p])!=(k[b],n[b]):
                    continue
                x,y = float(rate[a]-rate[u]),float(rate[b]-rate[p])
            else:
                if u not in before or p not in before:
                    continue
                x = log((s[a]-s[u])/(s[u]-s[before[u]]))
                y = log((s[b]-s[p])/(s[p]-s[before[p]]))
            z.append((x,y))
        zall.extend(z)
        if z:
            expected.append((fmean(sum(x[0]*y[1]<0 for x,y in zip(v,z)) for v in shifts(z)),
                             fmean(sum(abs(x[0]+y[1]) for x,y in zip(v,z)) for v in shifts(z))))
    print(mode,len(zall),sum(x*y<0 for x,y in zall),sum(v for v,w in expected),
          fmean(abs(x+y) for x,y in zall),sum(w for v,w in expected)/len(zall))

from random import Random
rng = Random(1571)
def cadence(z):
    return sum(abs(x+y) for x,y in z),sum(x*y<0 for x,y in z),sum(abs(abs(x)-abs(y)) for x,y in z)


daystats = defaultdict(list)
sim = [0.0]*1999
effects = []
for (rec,r),rows in groups.items():
    z = [(log((s[a]-s[u])/(s[u]-s[before[u]])),log((s[b]-s[p])/(s[p]-s[before[p]])))
         for u,a,p,b in rows if u in before and p in before]
    if not z:
        continue
    scores = [cadence([(x[0],y[1]) for x,y in zip(v,z)]) for v in shifts(z)]
    obs = scores[0]
    means = list(map(fmean,zip(*scores)))
    for j in range(len(sim)):
        sim[j]+=rng.choice(scores)[0]
    daystats[rec[:6]].append([len(z),*obs,*means])
    effects.append((means[0]-obs[0],rec,r,len(z)))
tot = [sum(v) for v in zip(*(a for day in daystats.values() for a in day))]
print('overall',tot,sum(q<=tot[1]+1e-10 for q in sim),sorted(sim)[49]/tot[0],sorted(sim)[-50]/tot[0])
for d,rows in sorted(daystats.items()):
    v = list(map(sum,zip(*rows)))
    print('periodDay',d,v[0],round(v[1]/v[0],4),round(v[4]/v[0],4),
          'omit',round(1-(tot[1]-v[1])/(tot[4]-v[4]),4))
print('contribution',sorted(effects)[-4:])
cells = defaultdict(lambda:[[],[]])
for (rec,r),rows in groups.items():
    for row in rows:
        x,y = flags(row)
        cells[rec[:6],k[row[2]]][x].append(y)
for key,(a,b) in sorted(cells.items()):
    if a and b:
        print('matched',key,len(a),sum(a),len(b),sum(b))

short = {}
for (rec,r),rows in groups.items():
    j = 0
    for ix,row in enumerate(rows):
        if ix and s[row[3]]-s[rows[ix-1][3]]>8:
            j+=1
        short.setdefault((rec,r,j),[]).append(row)
print('local primary',metrics(short))
for key,units in [('short',short),('omitSection',{g:v for g,v in groups.items() if g[0]!='sw061b00_003'})]:
    result = []
    for rows in units.values():
        z = [(log((s[a]-s[u])/(s[u]-s[before[u]])),log((s[b]-s[p])/(s[p]-s[before[p]])))
             for u,a,p,b in rows if u in before and p in before]
        if z:
            scores = [cadence([(x[0],y[1]) for x,y in zip(v,z)]) for v in shifts(z)]
            result.append([len(z),len(z) if len(z)>1 else 0,*scores[0],*map(fmean,zip(*scores))])
    print('local',key,list(map(sum,zip(*result))))
