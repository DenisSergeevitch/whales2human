"""T-1025. Separate row selection and nearest-neighbour audit using KD trees."""
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inner_order as main


def read(path,pacific,exact):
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
                if n==7 or (not exact and n>7):
                    g = tuple(map(Decimal,v))
                    if min(g)>0:
                        rows.setdefault((d,g),i)
            except (ValueError,ArithmeticError):
                continue
    return rows,days,exclude


def check_data(paths,table,exact):
    a,b = read(paths[0],False,exact),read(paths[1],True,exact)
    shared = a[1]&b[1]
    for label,(d,i,g) in table.items():
        rows,_,drop = a if label=='S01' else b
        omit = shared|drop if label=='noGAL' else shared
        counts = Counter(day for day,v in rows)
        expected = [(day,k,x) for (day,x),k in rows.items()
                    if day not in omit and counts[day]>1]
        assert list(zip(d,i))==[(x,y) for x,y,v in expected]
        np.testing.assert_array_equal(g,np.array([v for x,y,v in expected],float))


def representation(g,key):
    if key=='order-signs':
        return np.column_stack([np.sign(g[:,i]-g[:,j])
                                for i,j in combinations(range(6),2)])
    if key=='join':
        return np.log(g[:,[1,5]]/g[:,[0,4]])
    _,kind,mode = key.split('-')
    if kind=='seconds':
        x = g
    elif kind=='share':
        x = g / np.add.reduce(g,axis=1)[:,None]
    elif kind=='log':
        x = np.log(g)
    else:
        a = g[:,:,None]-g[:,None,:]
        x = .5+np.sum(a>0,axis=2)+.5*np.sum(a==0,axis=2)
    if mode=='level':
        return x
    if mode=='sum':
        return np.cumsum(x,axis=1)-np.arange(1,7)*x.mean(1)[:,None]
    steps = x[:,1:]-x[:,:-1]
    return steps if mode=='step' else steps[:,1:]-steps[:,:-1]


def audit(train,test):
    d,_,x = train
    days,_,g = test
    reverse = np.column_stack([g[:,0],g[:,1:5][:,::-1],g[:,-1]])
    choices,rivals = main.decide(train,test)
    checked = []
    for key in main.KEYS+['join']:
        a,b,c = (representation(t,key) for t in (x,g,reverse))
        total = np.zeros(len(g))
        for day in set(d):
            tree = cKDTree(a[d==day])
            left = tree.query(b)[0]
            right = tree.query(c)[0]
            tol = 1e-14+1e-12*right
            total += np.where(abs(left-right)>tol,np.sign(right-left),0)
        checked.append(.5*np.sign(total)+.5)
    np.testing.assert_array_equal(np.array(checked).T,np.column_stack([choices,rivals[:,2]]))
    # Interior contributions are equal by reversal. Compare only the two joins.
    a,b = [abs(representation(v,'join')).sum(1) for v in (g,reverse)]
    np.testing.assert_array_equal(rivals[:,1],np.where(abs(a-b)<=1e-13,.5,b>a))
    counts = Counter(days)
    w = np.array([1/counts[k] for k in days])
    average = np.average(np.column_stack([choices,rivals]),axis=0,weights=w)
    print('weighted accuracy',*np.round(average,9))
    print('smoothness wins, ties, losses',*(int(sum(rivals[:,1]==k)) for k in (1,.5,0)))
    return choices.size


if __name__=='__main__':
    paths = main.arguments().paths
    n = 0
    for exact in (False,True):
        table = main.data(paths,exact)
        check_data(paths,table,exact)
        for a,b in main.DIRECTIONS[:2 if exact else 4]:
            print('checking',a,b,exact)
            n += audit(table[a],table[b])
    print('checked',n,'choices plus controls, including repeated panels')
