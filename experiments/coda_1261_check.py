"""T-1261. Rebuild normalized observations and project held-out rows using SVD."""
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


def parse(path,pin,kind):
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError('Unrecognized version')
    out = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if kind=='S01':
                if int(r['codaNUM2018'])>4930:
                    continue
                key = kind
                d = date(*map(int,r['Date'].split('/')[::-1]))
                n,t,u = int(r['nClicks']),r['CodaType'],r['Unit']
            else:
                key = r['loc'] if kind=='Med' else kind
                if kind=='Med':
                    d = date(int(r['year']),int(r['month']),int(r['day']))
                    if list(map(int,r['date'].split('/')))!=[d.month,d.day,d.year]:
                        raise ValueError('Inconsistent calendar')
                else:
                    try:
                        d = date.fromisoformat(r['date'])
                    except ValueError:
                        continue
                    if d.year!=int(r['year']):
                        continue
                n = int(r['nclicks'])
                t = r['codatype'] if kind=='Med' else r['coda_type']
                u = r.get('clan_name','all')
            if not 4<=n<=10 or 'NOISE' in t:
                continue
            if any(x in ('','NA','#N/A','UNK','unclassified') for x in (t,u,r.get('loc',key))):
                continue
            g = tuple(Decimal(r[f'ICI{i}']) for i in range(1,n))
            if min(g)>0:
                out[key].append((d,(n,t),g,r.get('codacontam','clean')=='clean'))
    return out


def filtered(data,mode):
    old = defaultdict(list)
    groups = defaultdict(list)
    for d,t,g,clean in data:
        if mode=='clean' and not clean:
            continue
        earlier = old[d,len(g)]
        if mode!='copies' and any(max(map(lambda x,y:abs(x-y),g,h))<Decimal('.002') for h in earlier):
            continue
        earlier.append(g)
        groups[t].append((d,np.array(g,dtype=float)))
    return groups


def center(v,by_day):
    blocks = defaultdict(list)
    for d,g in v:
        blocks[d if by_day else 0].append(g/g.sum())
    parts = [(rows-np.mean(rows,axis=0))/np.sqrt(len(rows)-1)
             for rows in blocks.values() if len(rows)>1]
    if parts:
        return np.vstack(parts)/np.sqrt(len(parts)),[d for d,g in v if len(blocks[d if by_day else 0])>1]
    return None,[]


def axis(matrix):
    _,s,right = np.linalg.svd(matrix,full_matrices=False)
    if s[0]**2-(s[1]**2 if len(s)>1 else 0)>1e-12:
        return right[0]


def fit(samples,X):
    m = X.shape[1]
    j = np.argmax((X**2).sum(axis=0))
    one = -np.ones(m)/m
    one[j] += 1
    # Each row records gap changes after nudging one click by a unit.
    changes = np.zeros((m+1,m))
    changes[:-1] -= np.eye(m)
    changes[1:] += np.eye(m)
    slopes = []
    for _,g in samples:
        T = g.sum()
        v = changes.copy()
        v[0] += g/T
        v[m] -= g/T
        slopes.append(v/T)
    strongest = 1+np.argmax(np.square(X[:,:-1]-X[:,1:]).sum(axis=0))
    vectors = [axis(X),one/np.linalg.norm(one),axis(np.vstack(slopes)/np.sqrt(len(samples))),
               axis(changes[1:-1]),changes[strongest]/np.sqrt(2)]
    if all(v is not None for v in vectors):
        p = np.mean([g/g.sum() for _,g in samples],axis=0)
        shifted = [(e-p)/np.linalg.norm(e-p) for e in np.eye(m)]
        raw = max(shifted,key=lambda v:np.sum((X@v)**2))
        return np.array(vectors),raw


def fmt(x):
    return ' '.join(format(a,'.8f') for a in x)


def test(label,data,cut,mode):
    by_day = mode=='within'
    fitted = {}
    for key,rows in sorted(filtered(data,mode).items()):
        early = [(d,g) for d,g in rows if d<cut]
        if len(early)<10 or len(set(d for d,g in early))<2:
            continue
        X,train = center(early,by_day)
        if X is not None:
            V = fit(early,X)
            if V is not None:
                fitted[key] = (V,len(train),[(d,g) for d,g in rows if d>=cut])
    exclusions = [None]
    if mode=='main':
        days = sorted({d for d,*_ in data if d>=cut})
        exclusions += sorted({d.year for d in days})+days
    for omit in exclusions:
        scores,weights,dates = [],[],set()
        probes = []
        distinct = np.array([0,0])
        total = 0
        for (n,t),((V,raw),k,later) in fitted.items():
            test_rows = [(d,g) for d,g in later if omit not in (d,d.year)]
            if len(test_rows)<5 or len(set(d for d,g in test_rows))<2:
                continue
            Y,used = center(test_rows,by_day)
            if Y is None or (Y**2).sum()<=1e-12:
                continue
            fractions = ((Y@V.T)**2).sum(axis=0)/(Y**2).sum()
            distinct += (1-(V[1:3]@V[0])**2)>1e-10
            scores.append(fractions)
            dates.update(used)
            weights.append(len(used))
            total += k
            if omit is None:
                print('form',label,mode,n,t,k,len(used),len(set(used)),fmt(fractions))
                probes.append((n,used,[*fractions[:2],np.sum((Y@raw)**2)/(Y**2).sum()]))
        size = (len(scores),len(dates),*distinct)
        average = np.mean(scores,axis=0)
        if omit is None:
            print('summary',label,mode,*size,total,sum(weights),fmt(average))
            if mode=='main':
                print('weighted',label,fmt(np.average(scores,axis=0,weights=weights)))
                for minimum in [4,5]:
                    subset = [r for r in probes if r[0]>=minimum]
                    if subset:
                        all_dates = [d for _,ds,_ in subset for d in ds]
                        print('stress',label,minimum,len(subset),len(set(all_dates)),len(all_dates),
                              fmt(np.mean([v for _,_,v in subset],axis=0)))
        else:
            print('omit',label,omit,*size,fmt(average[0]-average[1:3]),fmt(average[:3]))


if __name__=='__main__':
    d,p,h = map(Path,sys.argv[1:])
    dom = parse(d,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45','S01')
    pac = parse(p,'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf','S02')
    med = parse(h,'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71','Med')
    shared = set.intersection(*[{d for d,*_ in rows} for rows in med.values()])
    for name,table,cut in [('S01',dom,date(2010,1,1)),('S02',pac,date(2000,1,1)),
                           ('HEL',med,date(2008,8,4)),('BAL',med,date(2017,9,5))]:
        data = [row for row in table[name] if table is not med or row[0] not in shared]
        test(name,data,cut,'main')
        test(name,data,cut,'within')
        if table is med:
            test(name,data,cut,'clean')
            test(name,data,cut,'copies')
