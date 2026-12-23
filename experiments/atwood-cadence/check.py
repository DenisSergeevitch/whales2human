"""Rebuild six-row cases on integer clocks and enumerate within-stretch controls."""
from collections import defaultdict, Counter
from itertools import product
from math import log
from statistics import fmean,median
from pathlib import Path
import sys
from runpy import run_path
from scipy.io import loadmat

root,out = map(Path,sys.argv[1:])
exp = Path(__file__).resolve().parents[1]
cross = run_path(str(exp/'half-second/sections.py'))
reader = run_path(str(exp/'onset-order/score.py'))
src = root/'roles.csv'
data = reader['read'](src,['061b'],collapse_zeros=True,retagged=True)
meta = cross['rows'](src,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
dial = cross['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
catalogue = cross['rows'](root/'DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
index = defaultdict(list)
for r in catalogue.values():
    if r['Date'].replace('-','/')=='02/03/2015':
        index[r['codaNUM2018']].append(r['IDN'])
keys = cross['crosswalk'](meta,dial)
S = reader['MS']*1000
events = {i:(r,x) for i,(r,x) in data['sw061b00'].items() if keys[i]=='003'}
ids = sorted(events,key=lambda i:events[i][1][0])
role = {i:r for i,(r,x) in events.items()}
s = {i:x[0] for i,(r,x) in events.items()}
e = {i:x[-1] for i,(r,x) in events.items()}
ok = {i:min(b-a for a,b in zip(x,x[1:]))>=S/100 for i,(r,x) in events.items()}
triples = {}
seq = defaultdict(list)
for i in ids:
    z = seq[role[i]]
    z.append(i)
    if len(z)>=3 and all(ok[j] for j in z[-3:]) and 0<s[z[-1]]-e[z[-2]]<=8*S and 0<s[z[-2]]-e[z[-3]]<=8*S:
        triples[i] = tuple(z[-3:])
cases = []
for b in ids:
    if role[b]!=1 or b not in triples:
        continue
    p = triples[b][1]
    possible = sorted((e[a],a) for a in ids if role[a]!=1 and e[p]<e[a]<s[b])
    if possible and (len(possible)==1 or possible[-1][0]!=possible[-2][0]):
        a = possible[-1][1]
        if a in triples:
            cases.append(triples[a]+triples[b])
ref = [q.split() for q in out.read_text().splitlines() if q.startswith('case ')]
assert cases==[tuple(map(int,q[2:8])) for q in ref]
pressure = loadmat(root/'sw15_061bprh10.mat',variable_names=['p'],squeeze_me=True)['p']
for row,q in zip(cases,ref):
    j = s[row[-1]]*10//S
    assert abs(median(pressure[j-100:j])-float(q[10]))<.000051
print('verified',len(events),len(cases),len(set(j for row in cases for j in row)))
for pool in [ids,sorted(set(j for row in cases for j in row))]:
    print('identity',Counter((role[i],meta[i]['IDN'],tuple(index[meta[i]['codaNUM2018']])) for i in pool))
    print('alignment',Counter((role[i],tuple(sorted(set(r['Whale'] for r in dial.values()
                if r['REC'].startswith('sw061b003') and round(float(r['TsTo'])*S)==s[i])))) for i in pool))


def periods(row):
    return [log((s[row[j+1]]-s[row[j]])/S) for j in (0,1,3,4)]


def group(rows,h):
    buckets = defaultdict(list)
    last = {}
    for row in rows:
        b = row[-1]
        r = role[row[2]]
        if r not in last or s[b]-s[last[r][1]]>h*S:
            last[r] = (b,b)
        key = last[r][0]
        last[r] = (key,b)
        buckets[key].append(row)
    return buckets


def evaluate(name,parts,exact=False):
    trials = []
    n = total = closer = gain = 0
    for block in parts:
        z = list(map(periods,block))
        n+=len(z)
        v = []
        for j in range(len(z)):
            v.append(sum(abs(x-a+y-b) for (a,x,_,_),(_,_,b,y) in zip(z[j:]+z[:j],z)))
        trials.append(v)
        total+=v[0]
        gain+=fmean(v)-v[0]
        closer+=sum(abs(x-y)<abs(a-b) for a,x,b,y in z)
    print(name,n,closer,round(total/n,6),round((total+gain)/n,6),round(gain/(total+gain),5))
    if exact:
        totals = [sum(vals) for vals in product(*trials)]
        print('exact',sum(t<=total+1e-10 for t in totals),len(totals))


for h in (8,30):
    parts = group(cases,h)
    evaluate('local'+str(h),parts.values(),h==8)
    for key,block in parts.items():
        if len(block)>1:
            evaluate('drop'+str(h)+'_'+str(key),[v for k,v in parts.items() if k!=key])
for label,keep in [('no1158',lambda row:1158 not in row),
                   ('after',lambda row:s[row[2]]>e[row[4]]),
                   ('two',lambda row:all(role[i] in (1,role[row[2]]) or
                    e[i]<min(s[row[0]],s[row[3]]) or s[i]>e[row[-1]] for i in ids)),
                   ('noLast',lambda row:row[-1]<1159)]:
    evaluate(label,group(list(filter(keep,cases)),8).values())
for i in [1153,1155,1156,1157,1158,1159]:
    print('event',i,role[i],s[i]/S,e[i]/S,meta[i]['guy_coda_type'])
