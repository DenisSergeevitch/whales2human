"""Exact history enumeration plus fixed-size calibration. Python 3.10+ standard library."""
from bisect import bisect_right
from collections import Counter, defaultdict
from csv import writer
from fractions import Fraction as F
from hashlib import sha256
from itertools import product, accumulate
from math import lcm, sqrt
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RULES = ('retro', 'prospective', 'proxy_history', 'oracle')
BINARY = (0, 1)
ONE = F(1)
HALF = F(1, 2)
RHO = (-HALF, F(0), HALF)
BAND = 2.5758293035489004
SOURCES = {
    'quiet-listener-restart/fixed-plan.md': 'f0766a4086c960dbf826324ff07b29a00797206a9fc3afafbd0e800a8ebbe295',
    'quiet-listener-restart/past-plan.md': 'c8fa6ba589e4fac9cd7e13cbacd5f2630a603f36840e68ba21de46a40fd201a8',
    'w2h50-m28/README.md': 'cb72afa92a181c7e0d98283e53a010536061d6560fddc3471684d5b09f1979e0',
}

def exposure(z, shared):
    return F(1+2*z, 4) if shared else HALF

def risk(z, c, plant):
    baseline = F(1+z, 4)
    return 1 - (1-baseline)**(1+plant*c)

def bprob(value, p):
    return p if value else 1-p

def weight(t, shared, rho, plant):
    z,x,c,y,h,v,w,a,b = t
    return (HALF * bprob(x == z, F(4,5)) * bprob(c, exposure(z,shared))
            * bprob(y, risk(z,c,plant)) * bprob(h, HALF+rho*(y-HALF))
            * bprob(v == z, F(4,5)) * bprob(w == v, F(4,5))
            * bprob(a, exposure(v,shared)) * bprob(b, risk(v,a,plant)))

def prefixes(t):
    z,x,c,y,h,v,w,a,b = t
    return ([(x,)] + ([(x,c,y,h,w)] if h else []))

def aug(c, y, e):
    return y*(F(c)/e-F(1-c)/(1-e))

def law(shared, rho, plant):
    paths = [(t, weight(t,shared,rho,plant)) for t in product(BINARY, repeat=9)]
    assert sum(p for _,p in paths) == 1
    # True exposure probabilities among each observable prefix, not sample fits.
    mass = defaultdict(F); treated = defaultdict(F)
    for t,p in paths:
        for i,k in enumerate(prefixes(t)):
            mass[k] += p
            treated[k] += p*t[(2,7)[i]]
    probs = {k: treated[k]/v for k,v in mass.items()}
    tab = []; first = {}; last_e = {}
    for t,p in paths:
        z,x,c,y,h,v,w,a,b = t
        slots = [(z,c,y)] + ([(v,a,b)] if h else [])
        keys = prefixes(t)
        expected = sum(risk(g,1,plant)-risk(g,0,plant) for g,_,_ in slots)
        totcue = c+h*a
        # Each rule records (numerator, denominator, cue count, control count).
        keep = int(h and not c and a)
        per = [(F(keep*(b-y)), keep, keep, keep)]
        live = []
        for i,((g,arm,out),k) in enumerate(zip(slots,keys)):
            live.append(tuple(aug(arm,out,e) for e in (HALF,probs[k],exposure(g,shared))))
            if i==0:
                assert first.setdefault(t[:4],live[-1]) == live[-1]
            else:
                assert last_e.setdefault(t[:-1],probs[k]) == probs[k]
        for j in range(3):
            per.append((sum(row[j] for row in live),len(slots),totcue,len(slots)-totcue))
        tab.append((p,per,expected))
    assert len(first)==16 and len(last_e)==128
    return tab

def population(tab):
    rows = []
    eligible = sum(p*r[1][1] for p,r,_ in tab)
    target = sum(p*t for p,_,t in tab)/eligible
    for j in range(len(RULES)):
        s,l,c,n = [sum(p*r[j][k] for p,r,_ in tab) for k in range(4)]
        rows.append((l, c, n, (c+n)/2, 15*(c+n), s/l, target, s/l-target))
    return rows

def wilson(x,n):
    p=x/n; z=BAND; scale=1+z*z/n
    center=(p+z*z/(2*n))/scale
    span=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/scale
    return max(0,center-span),min(1,center+span)

def trials(tab,shared,ri,plant,n):
    # Scale each rule's scores to identical positive integer units. Integer
    # decision 625*(N-1)*sum^2 >= 2401*(N*sumsq-sum^2) is exact (1.96=49/25).
    units=[lcm(*(r[j][0].denominator for _,r,_ in tab)) for j in range(4)]
    weights = [p for p,_,_ in tab]; M=lcm(*(p.denominator for p in weights))
    cum=list(accumulate(int(M*p) for p in weights)); assert cum[-1]==M
    groupmap={}; table=[]; choice=[]
    for _,r,_ in tab:
        val=tuple((int(s*unit),c,u) for (s,l,c,u),unit in zip(r,units))
        if val not in groupmap:
            groupmap[val]=len(table);table.append(val)
        choice.append(groupmap[val])
    rng=Random(54990000+100000*shared+10000*ri+1000*plant+n)
    ans=[[0,0,0,0] for _ in RULES]
    for _ in range(2000):
        counts=Counter(choice[bisect_right(cum,rng.randrange(M))] for _ in range(n))
        for j in range(4):
            s=q=c=u=0
            for ix,k in counts.items():
                x,a,b=table[ix][j]; s+=k*x; q+=k*x*x; c+=k*a; u+=k*b
            den=n*q-s*s
            flag=(3 if not c or not u or not den else
                  (0 if s>0 else 1) if 625*(n-1)*s*s>=2401*den else 2)
            ans[j][flag]+=1
    return ans

def decimal(x): return f'{float(x):.12f}'

def make():
    for src,digest in SOURCES.items():
        assert sha256((ROOT/'experiments'/src).read_bytes()).hexdigest()==digest,src
    pp=[['shared','rho','plant','rule','denominator','cue_slots','control_slots','scheduled_coverage',
         'seconds','risk_diff','target','departure']]
    ss=[['shared','rho','plant','N','rule','positive','negative','neutral','abstain',
         'positive_lo99','positive_hi99','negative_lo99','negative_hi99']]
    for shared,ri,plant in product(BINARY,range(3),BINARY):
        rho=RHO[ri];tab=law(shared,rho,plant);rows=population(tab)
        assert rows[3][-1]==0
        if not shared and not plant: assert all(row[-1]==0 for row in rows[1:])
        if not shared and not rho and not plant: assert rows[0][5]==0
        for rule,row in zip(RULES,rows):
            pp.append([shared,str(rho),plant,rule]+[decimal(x) for x in row])
        for n in (96,384):
            for rule,counts in zip(RULES,trials(tab,shared,ri,plant,n)):
                assert sum(counts)==2000
                a,b,*_=counts
                ss.append([shared,str(rho),plant,n,rule]+counts+
                          [decimal(x) for x in (*wilson(a,2000),*wilson(b,2000))])
    return pp,ss

if __name__=='__main__':
    pop,studies=make()
    for filename, rows in (('population.csv',pop),('studies.csv',studies)):
        with (HERE/filename).open('w',newline='',encoding='ascii') as f:
            writer(f,lineterminator='\n').writerows(rows)
        print(filename,len(rows)-1,sha256((HERE/filename).read_bytes()).hexdigest())
