"""Independent slot audit using cumulative times and full distance matrices."""
from collections import defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist


def read(path,pin):
    assert sha256(path.read_bytes()).hexdigest()==pin
    with path.open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


def times(r):
    n = int(r['nClicks'])
    if n not in [5,6]:
        return
    seq = [Q(0)]
    for j in range(1,n):
        d = Q(r[f'ICI{j}'] or '0')
        if d<Q(1,100):
            return
        seq.append(seq[-1]+d)
    return seq


def near(a,b):
    shift = [p-q for p,q in zip(a,b)]
    return len(a)==len(b) and all(abs(x-y)<=Q(1,500) for x,y in zip(shift,shift[1:]))


def collect(root):
    a = list(read(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'))
    b = list(read(root/'S19A/retag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'))
    all_ids = {r['codaNUM2018'] for r in b}
    lib = [(r['Date'].replace('-','/'),t) for r in a if 2005<=int(r['Date'][-4:])<=2012
           and r['codaNUM2018'] not in all_ids and (t:=times(r))]
    assert min(int(r['Date'][-4:]) for r in b)>2012
    tags = '061b 078a 085a 090a 091a 097a 100a 103a 106a 114a 115b 119a'.split()
    calls = defaultdict(list)
    for r in b:
        if r['Focal']=='1.0' and (t:=times(r)):
            calls[r['Tag'][:5],len(t)].append((r['Tag'][2:],r['Whale'],t,r['codaNUM2018']))
    hist = {r['codaNUM2018']:times(r) for r in a}
    test = []
    for block in calls.values():
        for tag,role,t,key in block:
            if tag in tags and role=='1' and not any(q!=tag and near(t,u) for q,w,u,k in block):
                test.append((tag,t))
                assert hist[key]==t
    print('same IDs and times in unsplit material',len(test))
    return lib,test


def variants(source):
    for date,t in source:
        for k in ([0] if len(t)==5 else range(1,5)):
            u=t if k==0 else t[:k]+t[k+1:]
            yield date,k,tuple((z-y)/t[-1] for y,z in zip(u,u[1:]))


def check(root):
    lib,test = collect(root)
    qd,keys,vec = zip(*variants(test))
    truth = np.array(keys)
    z = np.log(np.asarray(vec,float))
    top = np.asarray([[v==max(g) for v in g] for g in vec],float)
    top /= top.sum(1)[:,None]
    for strict in [False,True]:
        if strict:
            ref = np.stack([np.pad(np.diff(np.asarray(t,float)),(0,6-len(t)),constant_values=-20) for d,t in test])
            filt = []
            for d,t in lib:
                c = np.pad(np.diff(np.asarray(t,float)),(0,6-len(t)),constant_values=-20)
                cand = np.flatnonzero((np.max(abs(c-ref),axis=1) <= .002000001))
                if not any(near(t,test[j][1]) for j in cand):
                    filt.append((d,t))
        else:
            filt = lib
        print('strict',strict,'library',len(filt))
        assert len(filt)==(3613 if strict else 3681)
        X = list(variants(filt))
        # Aggregate one vote per source date at each possible cutoff.
        tables = defaultdict(list)
        for day,k,g in X:
            m = max(g)
            val = float(g[k-1]==m)/g.count(m) if k else -1.
            tables[k>0,day].append((float(m),val))
        thresholds = np.arange(25,101)/100
        score = np.zeros(len(thresholds))
        for (p,d),group in tables.items():
            x,v = np.array(group).T
            weight = 1/sum(a==p for a,day in tables)
            score += weight*np.mean((x[:,None]>thresholds)*v[:,None],axis=0)
        tau = thresholds[np.where(score==score.max())[0][-1]]
        assert tau==.36
        costs=[]
        for k in range(5):
            u = np.log(np.asarray([v for d,label,v in X if k==label],float))
            costs.append(cdist(z,u,'sqeuclidean').min(1))
        dis = np.array(costs).T
        assert all(np.count_nonzero(dis==dis.min(1,keepdims=True),axis=1)==1)
        a = np.eye(5)[dis.argmin(1)]
        cond = dis[truth>0,1:].argmin(1)+1
        assert sum(cond==truth[truth>0])==174
        b = np.column_stack([np.zeros(len(top)),top])
        b[np.max(np.asarray(vec,float),axis=1)<=tau] = [1,0,0,0,0]
        for prob,counts,value in [(a,[137,142,16],.87872081),(b,[108,118,154],.83471978)]:
            good = prob[np.arange(len(qd)),truth]
            flag = 1-prob[:,0]
            totals = [good[truth>0].sum(),flag[truth>0].sum(),flag[truth==0].sum()]
            assert np.allclose(totals,counts)
            def avg(positive,x):
                groups = defaultdict(list)
                for ok,day,v in zip(truth>0,qd,x):
                    if ok==positive:
                        groups[day].append(v)
                return np.mean([np.mean(v) for v in groups.values()])
            h,s,f = avg(True,good),avg(True,flag),avg(False,flag)
            balance = .5*(h+1-f)
            print('threshold',tau,'totals',*totals,'balanced, fraction correct, accuracy',
                  balance,h/(s+99*f),.01*h+.99*(1-f))
            assert abs(balance-value)<1e-8


if __name__=='__main__':
    check(Path(sys.argv[1]))
