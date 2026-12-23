"""Second S82R calculation. Extract rows by position rather than record dictionaries."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,product
from math import prod
from pathlib import Path
from statistics import mean
import sys
import openpyxl


def records(path):
    if sha256(path.read_bytes()).hexdigest() != "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29":
        raise ValueError(path)
    f = openpyxl.load_workbook(path,read_only=True,data_only=True)
    rows = f['allcodas'].iter_rows(max_row=4931,values_only=True)
    head = next(rows)
    gap = head.index('ICI1')
    seen = defaultdict(list)
    calls = []
    for line in rows:
        n = line[2]
        iv = tuple(round(t*10**7) for t in line[gap:gap+n-1])
        assert len(iv)==n-1 and min(iv)>0
        date = line[head.index('Date')].date()
        seen[date,iv].append(line[0])
        if n==5:
            tag = line[head.index('ELKI2name')].strip().split()[-1]
            if tag!='NOISE':
                who = str(line[head.index('IDN')])
                calls.append((date,line[head.index('Unit')],line[1],line[0],
                              who if who.isdecimal() and len(who)==4 else '',tag,iv))
    f.close()
    omitted = {i for a in seen.values() if len(a)>1 for i in a}
    return [r for r in calls if r[3] not in omitted],calls


def report(label, outcomes):
    for j,b in enumerate(outcomes,1):
        days = set(d for d,u in b)
        units = set(u for d,u in b)
        vals = [mean(mean(v[k] for (d,_),v in b.items() if d==date) for date in days)
                for k in range(len(next(iter(b.values()))))]
        print(label,j,len(b),len(days),len(units),'means',*(f'{float(v):.7f}' for v in vals))


def verify(t, strict):
    bank = defaultdict(list)
    for d,u,_,_,who,k,_ in t:
        bank[u,d].append((who,k))
    bank = {k:v for k,v in bank.items() if len(v)>=5}
    names = sorted(set(r[5] for r in t))
    p,q,r,s = [{} for _ in range(4)]

    def rate(b,z):
        return Fraction(sum(a==z for who,a in b),len(b))

    def any_of_five(b,z):
        n = len(b)
        m = sum(k!=z for who,k in b)
        return 1-prod(Fraction(m-i,n-i) for i in range(5))

    def concentration(b):
        return sum(a[1]==b[1] for a,b in combinations(b,2))/(len(b)*(len(b)-1)/2)

    for (u,d),b in bank.items():
        past = sorted(k for k in bank if k[0]==u and k[1]<d)
        peer = [v for (w,e),v in bank.items() if e<d and w!=u]
        if len(past)<3 or not peer:
            continue
        old = [bank[k] for k in past[:-1]]
        last = bank[past[-1]]
        exclude = {a for group in old+([last] if strict==2 else []) for a,_ in group if a}
        kept = [t for t in b if not strict or t[0] not in exclude]
        if len(kept)<5:
            continue

        def pop(data,z):
            return mean(rate(g,z) for g in data)

        def leader(data):
            freq = {z:pop(data,z) for z in names}
            top = [z for z in names if freq[z]==max(freq.values())]
            return sum(t in top for _,t in kept)/len(kept)/len(top)

        p[d,u] = (leader(old),leader(peer),leader([last]))
        changes = {z:rate(last,z)-pop(old,z) for z in names}
        z = min(names,key=lambda z:(-abs(changes[z]),z))
        if abs(changes[z])>=Fraction(1,10):
            offset = rate(kept,z)-rate(last,z)
            q[d,u] = [abs(offset+w*changes[z]) for w in [Fraction(1,2),1,0]]
        absent = [z for z in names if not rate(last,z) and pop(old,z)]
        if absent:
            ref = {z:any_of_five(kept,z) for z in absent}
            fore = {z:(mean(any_of_five(g,z) for g in old),
                       1-(1-pop(old,z))**5,0) for z in absent}
            r[d,u] = [mean(fore[z][j]**2+(1-2*fore[z][j])*ref[z]
                           for z in absent) for j in range(3)]
        truth = concentration(kept)
        s[d,u] = [abs(truth-x) for x in (mean(map(concentration,old)),
                   sum(pop(old,z)**2 for z in names),concentration(last))]
    return p,q,r,s


kept, full = records(Path(sys.argv[1]))
for tag, t, mode in (('main',kept,0),('copies',full,0),('strict_O',kept,1),('strict_OL',kept,2)):
    report(tag,verify(t,mode))
