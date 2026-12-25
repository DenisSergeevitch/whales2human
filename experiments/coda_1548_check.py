"""T-1548. Rebuild split opportunities via adjacent gap arrays and Fraction."""
from csv import reader
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np


def nearest_ns(value):
    # Parse the printed decimal before rounding. Binary float can change a
    # half-nanosecond tie at a boundary.
    number,_,exponent = value.lower().partition('e')
    whole,_,fraction = number.partition('.')
    places = len(fraction)-9-int(exponent or 0)
    digits = int(whole+fraction)
    if places <= 0:
        return digits*10**(-places)
    step = 10**places
    q,r = divmod(digits,step)
    return q+int(2*r>step or (2*r==step and q%2))


def quartiles(g):
    z = sorted(g)
    def linear(q):
        pos = Fraction(q*(len(z)-1),4)
        j = int(pos)
        return z[j]+(pos-j)*(z[j+1]-z[j])
    def ranked(q):
        return z[(q*len(z)+3)//4-1]
    return [tuple(int(fn(q)/Fraction(step)+Fraction(1,2)) for q in (1,3))
            for fn,step in [(linear,1000000),(linear,10000000),(ranked,1000000)]]


def candidates(a,b,between):
    gaps = a+[between]+b
    count = [0,0,0,0]
    alternative = []
    comparison = gaps[4:-4]
    biggest = max(comparison)
    success = int(biggest==between) if comparison.count(biggest)==1 else -1
    target = quartiles(a),quartiles(b)
    def same(v,w):
        return (v+500000000)//1000000000==(w+500000000)//1000000000
    left,right = sum(a),sum(b)
    u,v = 0,sum(gaps)
    for j,gap in enumerate(gaps):
        v -= gap
        if 4<=j<len(gaps)-4 and same(left,u) and same(right,v):
            count[0] += 1
            p,q = quartiles(gaps[:j]),quartiles(gaps[j+1:])
            for k in range(3):
                if p[k]==target[0][k] and q[k]==target[1][k]:
                    count[k+1]+=1
                    if k==0 and j!=len(a):
                        alternative.append(j+1)
        u += gap
    return [*count,success,min(alternative,default=0)]


def load(f,g):
    assert sha256(f.read_bytes()).hexdigest()=='6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
    digest = sha256()
    with g.open('rb') as fp:
        for block in iter(lambda:fp.read(1024*1024),b''):
            digest.update(block)
    assert digest.hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    with f.open() as fp:
        table = reader(fp)
        header = next(table)
        names = ['ind','sfromtot','duration','label','ClickN','ICI_first','ICI_med']
        fields = [header.index(k) for k in names]
        unique = {}
        for cells in table:
            tag,t,d,k,n,x,m = [cells[i] for i in fields]
            if any(u in ('','NA') for u in (n,x,m)) or int(n)<2:
                continue
            key = tag,nearest_ns(t),nearest_ns(d),k,int(n),Fraction(x),Fraction(m)
            if key[1]>=0 and key[2]>0:
                unique.setdefault(key,int(cells[0]))
    tags = {key[0]:[] for key in unique}
    with g.open() as fp:
        next(fp)
        for line in fp:
            fields = line.replace('"','').split()
            if fields[2] in tags:
                tags[fields[2]].append(nearest_ns(fields[1]))
    for tag,values in sorted(tags.items()):
        z = np.unique(values)
        if not len(z):
            continue
        gaps = np.diff(z)
        rows = sorted((s,row,s+d,n) for (who,s,d,_,n,_,_),row in unique.items() if who==tag)
        for ((s,p,t,n),(u,r,v,m)) in pairwise(rows):
            if u<=t or min(n,m)<5:
                continue
            i,j,k,h = z.searchsorted([s,t+1,u,v+1])
            if i==0 or h>=len(z) or j-i!=n or h-k!=m:
                continue
            a,b = gaps[i:j-1].tolist(),gaps[k:h-1].tolist()
            for name,between in [('short',250000000),('observed',int(z[k]-z[j-1]))]:
                print('case',name,tag,p,r,n,m,k-j,*candidates(a,b,between))


if __name__=='__main__':
    load(*map(Path,sys.argv[1:]))
