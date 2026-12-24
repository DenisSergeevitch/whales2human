"""T-1008. Construct missing times from clocks, compare donor forecasts."""
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from itertools import accumulate,pairwise
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

sys.path.insert(0,str(Path(__file__).resolve().parent))
import hidden_time as main


def read(path,pacific):
    rows,days,exclude = {},set(),set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        r = csv.reader(f)
        next(r)
        for i,row in enumerate(r,2):
            try:
                if pacific:
                    d = date.fromisoformat(row[6]).isoformat()
                    if row[4].strip() in ('','GAL'):
                        exclude.add(d)
                    n,v = int(row[10]),row[12:18]
                else:
                    stamp = row[1].replace('-','/').split('/')
                    d = date(*reversed(list(map(int,stamp)))).isoformat()
                    n,v = int(row[2]),row[4:10]
                days.add(d)
                if n>=7:
                    g = tuple(map(Decimal,v))
                    if min(g)>0:
                        rows.setdefault((d,g),i)
            except (ValueError,ArithmeticError):
                continue
    return rows,days,exclude


def check_data(paths,table):
    a,b = read(paths[0],False),read(paths[1],True)
    shared = a[1]&b[1]
    for label,(d,i,g) in table.items():
        rows,_,drop = a if label=='S01' else b
        omit = shared|drop if label=='noGAL' else shared
        counts = Counter(day for day,v in rows)
        expected = [(day,k,x) for (day,x),k in rows.items()
                    if day not in omit and counts[day]>1]
        assert list(zip(d,i,g))==expected


def build(gaps,j,metric):
    xs,ys,lengths = [],[],[]
    for g in gaps:
        t = list(accumulate(g,initial=0))
        hidden = t.pop(j+1)
        v = [b-a for a,b in pairwise(t)]
        ys.append(float((hidden-t[j])/v[j]))
        lengths.append(float(v[j]))
        if metric=='all':
            xs.append(list(map(log,v)))
        elif metric=='shares':
            xs.append([log(x/t[-1]) for x in v])
        elif metric=='gap':
            xs.append([log(v[j])])
        else:
            xs.append([log(v[j]/v[1 if j==0 else 3])])
    return np.array(xs),np.array(ys),np.array(lengths)


def verify(train,test,key):
    _,slot,metric = key.split('-')
    j = int(slot)-2
    x,y,_ = build(train[2],j,metric)
    z,t,d = build(test[2],j,metric)
    groups = [np.flatnonzero(train[0]==day) for day in set(train[0])]
    votes,rivals = [],[]
    for idx in groups:
        distances = cdist(x[idx],z)
        closest = distances.min(0)
        possible = distances**2-closest**2<=np.maximum(closest,1e-12)*1e-14
        k = np.argmax(possible,axis=0)
        votes.append(y[idx[k]])
        rivals.append(y[idx[k-1]])
    prior = np.median([np.median(y[k]) for k in groups])
    estimates = np.c_[np.median(votes,0),np.full(len(t),.5),
                      np.full(len(t),prior),np.median(rivals,0)]
    p,truth,duration = main.predict(train,test,key)
    np.testing.assert_array_equal(t,truth)
    np.testing.assert_array_equal(d,duration)
    np.testing.assert_allclose(estimates,p,rtol=0,atol=1e-12)
    absolute = abs(estimates-t[:,None])
    counts = Counter(test[0])
    weight = [1/counts[k] for k in test[0]]
    return np.average(absolute,weights=weight,axis=0)


if __name__=='__main__':
    paths = main.arguments().paths
    table = main.data(paths)
    check_data(paths,table)
    n = 0
    for key in main.KEYS:
        for a,b in main.DIRECTIONS:
            errors = verify(table[a],table[b],key)
            print('checked',a,b,key,*np.round(errors,9))
            n += len(table[b][0])
    print('timing trials',n)
