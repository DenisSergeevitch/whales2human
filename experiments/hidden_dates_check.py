"""T-1022. Separate parsers and clock reconstruction. Adapted from T-983 and T-1008."""
import csv
from collections import Counter,defaultdict
from datetime import date
from decimal import Decimal
from itertools import accumulate,pairwise
from math import log,isclose,fsum
from fractions import Fraction
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import xlrd
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

sys.path.insert(0,str(Path(__file__).resolve().parent))
import hidden_dates as main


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


def extra(paths, strict):
    # Dates checked against S120 as serial numbers by a separate XML pass.
    names = [p.stem for p in main.worksheets(paths[3],'S62R')]
    calendar = defaultdict(set)
    with ZipFile(paths[4]) as z:
        shared = [''.join(node.itertext()).strip() for node in ET.parse(
            z.open('xl/sharedStrings.xml')).getroot()]
        for fname in z.namelist():
            if not fname.startswith('xl/worksheets/sheet'):
                continue
            for _,r in ET.iterparse(z.open(fname)):
                if not r.tag.endswith('}row'):
                    continue
                cells = {c.get('r').rstrip('0123456789'):c for c in r}
                if 'D' in cells and cells['D'].get('t')=='s':
                    file = shared[int(cells['D'].findtext('{*}v'))]
                    if file in names:
                        s = int(cells['C'].findtext('{*}v'))
                        calendar[file].add(date.fromordinal(s+693594).isoformat())
                r.clear()
    assert len(calendar)==12 and all(len(ds)==1 for ds in calendar.values())
    result = {}
    for key,folder in zip(('S04','S62R'),paths[2:4]):
        records = []
        for file in sorted(main.worksheets(folder,key)):
            remote = key=='S62R'
            day = (next(iter(calendar[file.stem])) if remote else
                   date.fromordinal(date(2018,1,1).toordinal()+int(file.stem[2:5])-1).isoformat())
            s = xlrd.open_workbook(str(file)).sheet_by_index(0)
            stamps = {i+1:[Decimal(str(c.value)) for c in row if c.ctype==2]
                      for i,row in enumerate(s.get_rows()) if remote or i}
            if not remote:
                stamps = {i:[Decimal(str(s.cell(i-1,k).value))
                             for k in range(4,s.ncols) if s.cell(i-1,k).ctype==2] for i in stamps}
            for i,v in stamps.items():
                if len(v)<7 or any(x>=y for x,y in pairwise(v[:7])):
                    continue
                g = [Fraction(b-a) for a,b in pairwise(v[:7])]
                near = any(abs(t-u)<=Decimal('.002') for t in v[:7]
                           for j,w in stamps.items() if j!=i for u in w)
                if not strict or not near:
                    records.append((day,f'{file.stem}/{i}',tuple(g)))
        # On these versions no cross-file copies or old dates are removed.
        freq = Counter(r[0] for r in records)
        d,l,g = zip(*(r for r in records if freq[r[0]]>1))
        result[key+('-strict' if strict else '')] = d,l,g
    return result


def slots(t):
    for pos in range(1,6):
        v = t[:pos]+t[pos+1:]
        costs = []
        for j,(a,b) in enumerate(pairwise(v),1):
            guess = v[:j]+[(a+b)/2]+v[j:]
            x = [float((y-z)/t[-1]) for z,y in pairwise(guess)]
            def curve(y):
                return [abs(u-2*w+r) for u,w,r in zip(y,y[1:],y[2:])]
            a1,a2 = curve(x),curve(list(map(log,x)))
            costs.append([-float((b-a)/t[-1]),fsum(a1),max(a1),fsum(a2),
                          fsum(y*y for y in a2),max(a2)])
        row = []
        for k in zip(*costs):
            winners = [isclose(x,min(k),rel_tol=1e-12,abs_tol=1e-14) for x in k]
            row.append(winners[pos-1]/sum(winners))
        yield row


def blocks(paths):
    # Rebuild the seven times, then select the first row of every
    # shared-time component. Earlier file matching is unnecessary
    # on these pins, as the resulting selections verify.
    calls = defaultdict(list)
    with paths[5].open(encoding='utf-8-sig') as f:
        for j,row in enumerate(csv.DictReader(f),2):
            g = [Decimal(row[f'ICI{k}']) for k in range(1,7)]
            if min(g)>0:
                t = list(accumulate(g,initial=Decimal(row['TfS'])))
                calls['S05'].append((row['Recording'],j,t))
    for old,p in main.inventory([paths[5],paths[6],paths[3]]):
        if old or not p.stem.startswith('CETI23'):
            continue
        s = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for j,row in enumerate(s.get_rows(),1):
            t = [Decimal(str(c.value)) for c in row if c.ctype==2][:7]
            if len(t)==7 and all(a<b for a,b in pairwise(t)):
                calls['CETI23'].append((p.stem,j,t))
    for key,rows in calls.items():
        result = []
        for k,(name,row,t) in enumerate(rows):
            if not any(s==name and set(t)&set(v) for s,i,v in rows[:k]):
                result.append((name,f'{name}/{row}',tuple(Fraction(b-a) for a,b in pairwise(t))))
        yield key,tuple(zip(*result))


if __name__=='__main__':
    paths = main.arguments().paths
    train,panels = main.panels(paths)
    check_data(paths[:2],train)
    verified = dict(blocks(paths))
    for strict in (False,True):
        verified.update(extra(paths,strict))
    ns = nt = 0
    for dst,ref in verified.items():
        panel = panels[dst]
        days,lines,g = panel
        assert list(zip(*ref))==list(zip(*panel))
        block = dst in ('S05','CETI23')
        if not block:
            scores = np.asarray([list(slots(list(accumulate(v,initial=0)))) for v in g])
            np.testing.assert_array_equal(main.score(np.asarray(g,float)),scores)
            ns += len(g)*25
        for src,library in train.items():
            for key in main.TIMES:
                test = (np.zeros(len(g)),lines,g) if block else panel
                ans = verify(library,test,key)
                p,t,_ = main.predict(library,panel,key)
                calc = main.summary(days,abs(p-t[:,None]),block)[0]
                np.testing.assert_allclose(ans,calc,rtol=0,atol=1e-12)
                nt += len(g)
    for suffix in ('','-strict'):
        expected = list(zip(*verified['S04'+suffix]))+list(zip(*verified['S62R'+suffix]))
        mixed = panels['mixed'+suffix]
        assert expected==list(zip(*mixed))
        counts = Counter(mixed[0])
        w = [1/counts[d] for d in mixed[0]]
        for src,library in train.items():
            for key in main.TIMES:
                p,t,_ = main.predict(library,mixed,key)
                e = abs(p-t[:,None])
                np.testing.assert_allclose(main.summary(mixed[0],e,False)[0],
                                           np.average(e,axis=0,weights=w))
    print('checked slot decisions',ns,'timing decisions',nt,'including strict reruns')
