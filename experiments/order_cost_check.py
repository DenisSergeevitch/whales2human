"""Separate CSV reader, integer mass scores and unscaled QR."""
from collections import Counter, defaultdict
import argparse
from itertools import permutations
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import lcm, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import order_cost as main


def read(path,key,excluded,calendar):
    assert sha256(path.read_bytes()).hexdigest()==main.FILES[key][1]
    raw=[]
    with path.open(encoding="utf-8-sig",newline="") as f:
        table=csv.reader(f)
        next(table)
        for i,r in enumerate(table,2):
            try:
                if key=="S01":
                    d=date(*reversed(list(map(int,r[1].replace("-","/").split("/")))))
                    n,v=int(r[2]),r[4:13]
                elif key=="S02":
                    d=date.fromisoformat(r[6])
                    n,v=int(r[10]),r[12:42]
                elif key=="S782M":
                    d=date(*map(int,r[15:18]))
                    n,v=int(r[4]),r[6:15]
                else:
                    d=date(int(r[12][:4]),int(r[12][4:6]),int(r[12][6:]))
                    v=r[13:38]
                    n=1
                    for s in v:
                        if not s.strip():
                            break
                        n+=1

                calendar.add(d)
                if key in ("S01","S02"):
                    excluded.add(d)
                elif d in excluded:
                    continue
                if n<7:
                    continue
                g=[Fraction(s) for s in v[:6]]
                if all(t>0 for t in g):
                    raw.append((d,i,g))
            except (ValueError,ZeroDivisionError):
                continue
    counts=Counter(d for d,_,_ in raw)
    retained=[(d.isoformat(),i,*encode(g)) for d,i,g in raw if counts[d]>=2]
    day,ids,x,c,t,r,before,after=zip(*retained)
    return np.array(day),np.array(ids),np.array(x),np.array(c),np.array(t),np.array(r),before,after


def flags(x,y):
    # Integer masses. Maximizing intersection minimizes total absolute error.
    a,b,c = (v*sum(y) for v in x)
    u,v,w = (q*sum(x) for q in y)
    m,n,o = min(a,u),min(a,v),min(a,w)
    h,i,j = min(b,u),min(b,v),min(b,w)
    r,s,t = min(c,u),min(c,v),min(c,w)
    scores = (m+i+t,m+s+j,h+n+t,h+s+o,r+n+j,r+i+o)
    winners = [k for k,f in enumerate(scores) if f==max(scores)]
    # Check uniqueness from strict overlap at each adjacent sorted cut.
    p,q,d = sorted((a,b,c))
    l,k,g = sorted((u,v,w))
    single = max(p,l)<min(q,k) and max(q,k)<min(d,g)
    assert single==(len(winners)==1)
    return all(k in (0,5) for k in winners),single,scores[0]>scores[5],scores[4]>scores[0]


def encode(g):
    tick=lcm(*(v.denominator for v in g))
    a,b,c,d,e,f=[int(tick*v) for v in g]
    s=a+b+c
    l,m,h=sorted((a,b,c))
    base=[log(v/tick) for v in (a,b,c,s)]+[v/s for v in (a,b,c,l,m,h)]
    signs=[0 if w==0 else (1 if w>0 else -1) for w in (a-b,b-c,c-a)]
    base+=signs
    gaps=[abs(a-b),abs(b-c),abs(c-a)]
    extra=[v**2 for v in base]+[v/s for v in gaps]
    cues=[-abs(3*b-s)/(3*s),min(gaps)/s,abs(a-c)/s,min(a-c,b-c)/s]
    return [1.,*base,*extra],cues,flags((a,b,c),(d,e,f)),flags((a,b,c),(e,f,d)),(a,b,c),(d,e,f)


def medoids(train):
    d,ids,*_,raw=train
    groups=defaultdict(list)
    for i,day in enumerate(d):
        groups[day].append(i)
    result=[]
    for day,indices in sorted(groups.items()):
        y={i:tuple(Fraction(v,sum(raw[i])) for v in raw[i]) for i in indices}
        a,b=len(indices)//2,(len(indices)-1)//2
        centres=[]
        for k in range(3):
            z=sorted(r[k] for r in y.values())
            centres.append((z[a]+z[b])/2)
        unit=lcm(*(v.denominator for v in centres))
        m=[int(r*unit) for r in centres]
        def cost(i):
            total=sum(raw[i])
            dist=sum(abs(total*z-unit*u) for z,u in zip(m,raw[i]))
            return Fraction(dist,total)
        result.append(min(indices,key=cost))
    return result


def reference(train,test):
    bank=[train[-1][i] for i in medoids(train)]
    sums=[[sum(column) for column in zip(*(flags(x,y) for y in bank))] for x in test[-2]]
    return np.asarray(sums,dtype=float)/len(bank)


def fit(x,y):
    sd=x.std(0)
    sd[sd<1e-12]=1.
    sd[0]=0.
    q,r=np.linalg.qr(np.vstack([x,np.sqrt(10.)*np.diag(sd)]))
    return np.linalg.solve(r,q[:len(y)].T@y)



def verify(train,test,j,templates):
    _,_,x,u,t,*_=train
    dates,_,z,v,y,*_=test
    a,b,t=u[:,j],v[:,j],t[:,j]
    moved=np.empty(len(b))
    bydate=defaultdict(list)
    for i,d in enumerate(dates):
        bydate[d].append(i)
    for ids in bydate.values():
        for pos,i in enumerate(ids):
            moved[i]=b[ids[(pos+len(ids)//2)%len(ids)]]
    def fit_pair(x,z):
        history=fit(x,t)
        added=fit(np.c_[x,a],t)
        return (z@history,np.c_[z,b]@added,np.c_[z,moved]@added,added[-1]*a.std())
    old,weak,prior,_=fit_pair(x[:,:14],z[:,:14])
    history,cue,rot,slope=fit_pair(x,z)
    pred=np.column_stack((old,weak,prior,history,cue,np.full(len(b),sum(t)/len(t)),rot,templates[:,j]))
    return pred.clip(0,1),slope


def book(path):
    with ZipFile(path) as z:
        shared = [''.join(node.itertext()) for node in ET.parse(z.open('xl/sharedStrings.xml')).getroot()]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            number = int(row.attrib['r'])
            fields = ['']*21
            for c in row:
                key = c.attrib['r'].rstrip('0123456789')
                if len(key)==1 and 'G'<=key<='U':
                    val = c.findtext('{*}v') or ''
                    fields[ord(key)-65] = shared[int(val)] if val and c.get('t')=='s' else val
            if number>1:
                yield number,fields
            row.clear()



def independent(path,dates):
    assert sha256(path.read_bytes()).hexdigest()==main.V_HASH
    rows = []
    for i,r in book(path):
        try:
            day = date(*map(int,r[6:9]))
            if day in dates or int(r[12])<7:
                continue
            g = list(map(Fraction,r[14:20]))
            if min(g)>0:
                rows.append((day.isoformat(),i,*encode(g)))
        except (ValueError,ZeroDivisionError,IndexError):
            continue
    count = Counter(r[0] for r in rows)
    return [r for r in rows if count[r[0]]>=2]


def mass_check(train,test):
    # Strict overlap depends only on weak order, preserved by replacing
    # all fractions with their joint ranks. Recompute all six L1 costs.
    def ratios(rows):
        return [tuple(Fraction(v,sum(row)) for v in row) for row in rows]
    y = ratios(train[-1])
    x = ratios(test[-2])
    rank = {z:i for i,z in enumerate(sorted({a for r in x+y for a in r}))}
    u,v,w = np.array([[rank[z] for z in r] for r in y]).T
    count = Counter(train[0])
    weights = np.array([1/len(count)/count[d] for d in train[0]])
    out = []
    for row in x:
        costs = np.stack([abs(u-a)+abs(v-b)+abs(w-c)
                          for a,b,c in permutations([rank[z] for z in row])])
        unique = (costs==costs.min(0)).sum(0)==1
        out.append(weights[unique].sum())
    return np.asarray(out)


def verify_extension(panels,data,path,calendar,dates):
    rows = main.caribbean(path,calendar)
    other = independent(path,dates)
    for late in (False,True):
        def subset(seq):
            selected=[r for r in seq if not late or int(r[0][:4]) in (2019,2020)]
            return main.panel(selected)
        primary,check = subset(rows),subset(other)
        for i in (0,1,4,5):
            np.testing.assert_array_equal(primary[i],check[i])
        np.testing.assert_allclose(primary[2],check[2][:,1:],atol=1e-12,rtol=0)
        np.testing.assert_allclose(primary[3],check[3],atol=1e-12,rtol=0)
        for src in ("S01","S02"):
            train = panels[src]
            ref = main.template_scores(train,primary)
            alt = reference(data[src],check)
            np.testing.assert_array_equal(ref,alt)
            actual = main.all_endings(train,primary)
            expected = mass_check(data[src],check)
            np.testing.assert_allclose(actual,expected,atol=1e-12,rtol=0)
            pred,beta,*_=main.predictions(train,primary,1,ref)
            values,b=verify(data[src],check,1,alt)
            np.testing.assert_allclose(pred,values,atol=1e-9,rtol=0)
            assert abs(beta-b)<1e-9
            print("S28V",src,"late",late,len(actual),"pairs",len(train[0])*len(actual),
                  "max errors",np.max(abs(actual-expected)),np.max(abs(pred-values)))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("paths",nargs=4,type=Path)
    parser.add_argument("--workbook",type=Path)
    args=parser.parse_args()
    paths=args.paths
    calendar,all_dates=set(),set()
    dates,exclude=set(),set()
    panels={k:main.read(k,p,dates,calendar) for k,p in zip(main.FILES,paths,strict=True)}
    data={k:read(p,k,exclude,all_dates) for k,p in zip(main.FILES,paths,strict=True)}
    assert dates=={d.isoformat() for d in exclude}
    for k in data:
        for i in (0,1,4,5):
            np.testing.assert_array_equal(panels[k][i],data[k][i])
        np.testing.assert_allclose(panels[k][2],data[k][2][:,1:],atol=1e-12,rtol=0)
        np.testing.assert_allclose(panels[k][3],data[k][3],atol=1e-12,rtol=0)
    total,clocks=0,0
    errors=[]
    for src in ("S01","S02"):
        assert medoids(data[src])==main.templates(panels[src])
        for dst in data:
            if dst==src:
                continue
            ref=main.template_scores(panels[src],panels[dst])
            alt=reference(data[src],data[dst])
            np.testing.assert_array_equal(ref,alt)
            clocks+=len(set(data[src][0]))*len(alt)
            for j,k in enumerate(main.QUESTIONS):
                pred,beta,*_=main.predictions(panels[src],panels[dst],j,ref)
                other,b=verify(data[src],data[dst],j,alt)
                np.testing.assert_allclose(other,pred,atol=1e-9,rtol=0)
                assert abs(beta-b)<1e-9
                errors.append(np.max(abs(other-pred)))
                total+=len(pred)
                print("checked",k,src,dst,len(pred),errors[-1])
    print("template pairs",clocks,"case comparisons",total,"transfers",len(errors),"max error",max(errors))
    if args.workbook:
        assert calendar=={d.isoformat() for d in all_dates}
        verify_extension(panels,data,args.workbook,calendar,all_dates)
