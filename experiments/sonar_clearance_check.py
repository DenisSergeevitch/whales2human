"""Rebuild T-1372 depth forecasts and challenge them using movement alone."""
from bisect import bisect_right
from collections import Counter
import csv
from hashlib import file_digest
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean
import sys

import rdata


def sign(x):
    return int(x>0)-int(x<0)


def scores(row, depth, other):
    z = depth[row]
    change = z-depth[row-1]
    side = sign(z-depth[other])
    h = z+change/2
    full = z+change
    proposals = (h,h+10*side,full,full+10*side,h-10,h+10*sign(change))
    return [abs(depth[row+1]-max(0,p)) for p in proposals]


def show(label, vectors):
    if vectors:
        print(label,len(vectors),[round(mean(c),6) for c in zip(*vectors)])


path = Path(sys.argv[1])/'S160W/Supplementary_data.Rdata'
with path.open('rb') as f:
    assert file_digest(f,'sha256').hexdigest() == 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
data = rdata.read_rda(path)
m = data['mtab']
active = list(data['fitBool_baseline'])
t = dict(enumerate(m.datetime,1))
z = dict(enumerate(m.depth_first,1))
tags = {c:[j for j,name in enumerate(m.ind,1) if name=='sw19_241'+c] for c in 'ab'}
for ids in tags.values():
    assert all(t[j+1]-t[j]==60 for j in ids[:-1])


def baseline(i,j):
    return all(active[i-4:i]) and all(active[j-4:j+1])


with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f))
actual, kept, controls, used = [],[],[],[]
issues = [t[int(r['bid'])] for r in rows]
for r in rows:
    a,b = int(r['aid']),int(r['bid'])
    assert 0<=t[b]-t[a]<60 and a in tags[r['caller']]
    assert baseline(a,b)==int(r['baseline'])
    values = scores(b,z,a)
    for key,value in zip(('history','away'),values):
        assert isclose(abs(float(r[key])-float(r['target'])),value,abs_tol=1e-7)
    actual.append(values)
    other = tags[r['caller']]
    listener = tags['a' if r['caller']=='b' else 'b']
    candidates = []
    for j in listener[3:-1]:
        if abs(t[j]-t[b])>3600 or any(abs(t[j]-q)<=120 for q in issues):
            continue
        p = bisect_right(other,t[j],key=t.get)-1
        if p<3:
            continue
        i = other[p]
        if t[j]-t[i]>=60 or baseline(i,j)!=baseline(a,b):
            continue
        v,w = z[j]-z[j-1],z[b]-z[b-1]
        if sign(v)!=sign(w) or sign(z[j]-z[i])!=sign(z[b]-z[a]):
            continue
        distance = abs(z[j]-z[b])/100+abs(v-w)/20+abs(z[i]-z[a])/200
        candidates.append((distance,abs(t[j]-t[b]),j,i))
    if candidates:
        d,_,j,i = min(candidates)
        used.append(j)
        controls.append(scores(j,z,i))
        kept.append(values)
        print('match',r['run'],j,round(d,3))
    else:
        print('unmatched',r['run'])
show('all',actual)
show('matched',kept)
show('controls',controls)
print('unique controls',len(set(used)))
for key in ('caller','sign','baseline'):
    for val in sorted({r[key] for r in rows}):
        show(key+val,[v for v,r in zip(actual,rows) if r[key]==val])
for label,sample in [('all',actual),('matched',kept),('controls',controls)]:
    print(label,'full-speed wins',sum(v[2]<v[1] for v in sample))
options = []
for c in 'ab':
    g = [r for r in rows if r['caller']==c]
    options.append([sum(abs(float(r['target'])-max(0,float(r['raw'])+10*int(g[i-j]['sign'])))
                        for i,r in enumerate(g)) for j in range(len(g))])
losses = [sum(pair)/len(rows) for pair in product(*options)]
print('rotations no worse',sum(v<=losses[0]+1e-9 for v in losses),len(losses))
print('already moving away',sum(sign(float(r['raw'])-float(r['hold']))==int(r['sign']) for r in rows))
