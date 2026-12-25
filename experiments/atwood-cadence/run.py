"""Local cadence diagnostics. Clocks in seconds from tag origin."""
import csv
import sys
from collections import defaultdict,Counter
from decimal import Decimal as D
from math import log
from statistics import fmean
from pathlib import Path

root = Path(sys.argv[1])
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
groups = defaultdict(list)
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
        valid = [i for i in ids if role[i]!=1 and e[p]<e[i]<s[b]]
        if not valid:
            continue
        valid.sort(key=lambda i:(e[i],i))
        a = valid[-1]
        if a not in before or (len(valid)>1 and e[a]==e[valid[-2]]):
            continue
        groups[rec,role[a]].append((before[a],a,p,b))

import hashlib
import numpy as np
from scipy.io import loadmat

for name,digest in [('roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
                    ('dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),
                    ('DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
                    ('sw15_061bprh10.mat','3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861')]:
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
target = 'sw061b00_003'
mat = loadmat(root/'sw15_061bprh10.mat',squeeze_me=True)
assert mat['fs']==10
allrows = []
for key,rows in sorted(groups.items()):
    for u,a,p,b in rows:
        if u in before and p in before:
            allrows.append((key,before[u],u,a,before[p],p,b))
rows = sorted([r for r in allrows if r[0][0]==target],key=lambda r:s[r[-1]])


def values(r):
    _,t,u,a,q,p,b = r
    return np.log([float(s[j]-s[i]) for i,j in ((t,u),(u,a),(q,p),(p,b))])


def loss(A,B):
    a,x = A[:2]
    b,y = B[2:]
    return np.array([abs(x-a+y-b),int((x-a)*(y-b)<0),abs(a-b),abs(x-y),int(abs(x-y)<abs(a-b))],float)


def compare(label,rr,keys,verbose=False):
    bins = defaultdict(list)
    for row,key in zip(rr,keys):
        bins[key].append(row)
    out = []
    for key,part in bins.items():
        vals = [values(r) for r in part]
        obs = np.array([loss(v,v) for v in vals])
        ref = np.array([np.mean([loss(u,v) for u in vals],0) for v in vals])
        out.append([len(part),len(part) if len(part)>1 else 0,*obs.sum(0),*ref.sum(0)])
        if verbose:
            print('segment',label,key,len(part),s[part[0][-1]],s[part[-1][-1]],round(sum(ref[:,0]-obs[:,0]),5))
    n,m,*rest = np.sum(out,0)
    a,b = np.array(rest).reshape(2,5)/n
    print('test',label,int(n),int(m),round(1-a[0]/b[0],5),a,b)


def local(h):
    last = {}
    keys = []
    for j,r in enumerate(rows):
        key = r[0][1]
        t = s[r[-1]]
        if key not in last or t-last[key][0]>h:
            last[key] = (t,j)
        last[key] = t,last[key][1]
        keys.append((key,last[key][1]))
    return keys


def context(row,shift=0):
    t = s[row[-1]]+shift
    i = int(t*10)
    p = mat['p'][i-100:i]
    pitch = mat['pitch'][i-100:i]
    acc = mat['A'][i-100:i]
    return [np.median(p),(np.median(p[-10:])-np.median(p[:10]))/9,np.median(pitch),
            np.sqrt(np.mean(np.sum(np.diff(acc,axis=0)**2,axis=1))),
            sum(0<s[row[-1]]-s[j]<=10 for j in blocks[target])]


np.set_printoptions(precision=5,suppress=True)
compare('all',allrows,[r[0] for r in allrows])
compare('section',rows,[r[0] for r in rows])
for roleid in sorted(set(r[0][1] for r in rows)):
    part = [r for r in rows if r[0][1]==roleid]
    compare('role'+str(roleid),part,[0]*len(part))
for h in (8,30):
    compare('local'+str(h),rows,local(h),True)
compare('minute',rows,[(r[0],int(s[r[-1]]//60)) for r in rows])
for shift in (0,-2,2):
    arr = np.array([context(r,shift) for r in rows])
    assert np.isfinite(arr).all()
    print('range',shift,arr.min(0),arr.max(0))
    for label,arm in [('depth',np.digitize(arr[:,0],[10,50])),('movement',arr[:,3]>np.median(arr[:,3])),
                      ('activity',arr[:,4]>np.median(arr[:,4]))]:
        compare(label+str(shift),rows,[(r[0],v) for r,v in zip(rows,arm)])
    z = (arr-arr.mean(0))/np.where(arr.std(0)>0,arr.std(0),1)
    near = []
    for j,r in enumerate(rows):
        ids = [i for i,v in enumerate(rows) if i!=j and v[0]==r[0]]
        if ids:
            idx = min(ids,key=lambda i:np.linalg.norm(z[i]-z[j]))
            near.append((loss(values(r),values(r))[0],loss(values(rows[idx]),values(r))[0]))
    print('nearest',shift,len(near),np.mean(near,0))
for r in rows:
    v = values(r)
    ctrl = fmean(loss(values(q),v)[0] for q in rows if q[0]==r[0])
    print('case',r[0][1],*r[1:],s[r[-1]],round(ctrl-loss(v,v)[0],6),*np.round(context(r),4),*np.round(np.exp(v),4))
for lo,hi in [(0,10),(10,50),(50,1000)]:
    part = [r for r in rows if lo<=context(r)[0]<hi]
    if part:
        compare('band'+str(lo),part,[r[0] for r in part])
for i in blocks[target]:
    if s[1153]<=s[i]<=s[1159]:
        print('episode',i,role[i],s[i],e[i],k[i])
