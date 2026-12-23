"""Rebuild row lists, QR ridge and six integer costs independently."""
from collections import Counter, defaultdict
from itertools import pairwise, accumulate
from decimal import Decimal
import csv
from datetime import date
from fractions import Fraction
from itertools import permutations
from math import lcm, log, isclose, fsum
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import held_marks as main
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from hashlib import sha256


def encode(values):
    ticks = lcm(*(v.denominator for v in values))
    a, b, c, d, e, f = [int(v*ticks) for v in values]
    total = a + b + c
    row = [log(i / ticks) for i in (a, b, c, total)]
    row.extend(i / total for i in (a, b, c, *sorted((a, b, c))))
    diff = [a-b, b-c, c-a]
    row.extend(1 if w > 0 else -1 if w < 0 else 0 for w in diff)
    squares = [w**2 for w in row]
    gaps = [abs(w)/total for w in diff]
    x, y = values[:3], values[3:]
    sx = sorted(Fraction(i, total) for i in (a, b, c))
    sy = sorted(Fraction(i, d+e+f) for i in (d, e, f))
    unique = all(max(sx[j], sy[j]) < min(sx[j+1], sy[j+1]) for j in (0, 1))
    def flags(v):
        s = sum(v)
        # Imbalance measured by relative distance from the midpoint.
        p,q = sorted(abs(t-u)/(t+u) for t,u in zip(v,v[1:]))
        m = max(abs(2*v[0]-s),abs(2*v[2]-s))/s
        return [int(m<p),int(m<q)]
    return [1,*row,*squares,*gaps,min(gaps),*flags(x)], [int(unique),*flags(y)], x, y


def readers(paths):
    calendar, panels, all_days = set(), {}, set()
    for key, path in zip(('S01', 'S02', 'S782M', 'S03'), paths):
        data, omit = [], set()
        with path.open(encoding='utf-8-sig', newline='') as source:
            table = csv.reader(source)
            next(table)
            for line, r in enumerate(table, 2):
                try:
                    if key == 'S01':
                        d = date(*reversed(list(map(int, r[1].replace('-', '/').split('/')))))
                        n, v = int(r[2]), r[4:10]
                    elif key == 'S02':
                        d = date.fromisoformat(r[6])
                        if r[4].strip() in ('', 'GAL'):
                            omit.add(d)
                        n, v = int(r[10]), r[12:18]
                    elif key == 'S782M':
                        d = date(*map(int, r[15:18]))
                        n, v = int(r[4]), r[6:12]
                    else:
                        d = date.fromisoformat(r[12])
                        n, v = 7, r[13:19]
                    all_days.add(d)
                    if key in ('S01', 'S02'):
                        calendar.add(d)
                    elif d in calendar:
                        continue
                    if n >= 7:
                        g = list(map(Fraction, v))
                        if min(g) > 0:
                            data.append((d, line, *encode(g)))
                except (ValueError, ZeroDivisionError):
                    continue
        sizes = Counter(r[0] for r in data)
        labels = ('S02', 'noGAL') if key == 'S02' else (key,)
        for label in labels:
            kept = [(d.isoformat(), *fields) for d, *fields in data
                    if sizes[d] >= 2 and (label != 'noGAL' or d not in omit)]
            dates, lines, z, outcome, x, y = zip(*kept)
            panels[label] = dates, lines, np.array(z), np.array(outcome), x, y
    v = independent(paths[4],all_days)
    d,l,x,y,a,b = zip(*v)
    panels['S28V'] = d,l,np.array(x),np.array(y),a,b
    return panels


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


def ridge(x, t, z):
    sd = x.std(0)
    sd[sd < 1e-12] = 1.
    sd[0] = 0.
    q, r = np.linalg.qr(np.vstack((x, np.sqrt(10.)*np.diag(sd))))
    beta = np.linalg.solve(r, q[:len(t)].T @ t)
    return (z @ beta).clip(0, 1), beta[-1]*sd[-1]



def verify(train,test):
    # Rebuild every choice date by date. Use all six assignments per pair.
    days,_,x,y,_,later = train
    z = test[2]
    results = []
    for dim in (slice(1,4),slice(4,5)):
        votes = []
        for d in sorted(set(days)):
            idx = np.flatnonzero(np.asarray(days)==d)
            dist = np.zeros((len(z),len(idx)))
            for col in range(dim.start,dim.stop):
                dist += (z[:,col,None]-x[idx,col])**2
            votes.append(idx[np.argmin(dist,axis=1)])
        results.append(np.array(votes).T)
    count = Counter(days)
    weights = np.array([1/len(count)/count[d] for d in days])
    before = [tuple(v/sum(r) for v in r) for r in test[4]]
    after = [tuple(v/sum(r) for v in r) for r in later]
    rank = {v:i for i,v in enumerate(sorted({a for r in before+after for a in r}))}
    a,b,c = np.array([[rank[v] for v in r] for r in after]).T
    out = []
    for i,r in enumerate(before):
        values = [rank[v] for v in r]
        costs = np.stack([abs(a-s)+abs(b-t)+abs(c-u) for s,t,u in permutations(values)])
        flags = np.c_[(costs==costs.min(0)).sum(0)==1,y[:,1:]]
        out.append([*(flags[v[i]].mean(0) for v in results),np.average(flags,0,weights)])
    return np.array(out)



def clock(gaps):
    def labels(g):
        return sum(2**i for i,x in enumerate(g) if x==max(g)),sum(
            g[j-1]<g[j]>g[j+1] for j in range(1,5))
    actual = labels(gaps)
    v = labels([int(t+Fraction(1,2)) for t in gaps])
    stamps = [sum(gaps[:k]) for k in range(7)]
    divs = sorted({0,1,*(1-t%1 for t in stamps)})
    changes = [0,0]
    for x,y in pairwise(divs):
        z = [int(u+(x+y)/2) for u in stamps]
        alt = labels([v-u for u,v in pairwise(z)])
        for j in (0,1):
            if alt[j]!=actual[j]:
                changes[j] += y-x
    return [(int(v[j]!=actual[j]),changes[j]) for j in (0,1)]



def check_tags(paths):
    def date_key(s):
        return date(*map(int,reversed(s.replace('מרץ','3').replace('מאי','5').replace('-','/').split('/'))))
    with paths[0].open(encoding='utf-8-sig') as f:
        prior = {r[0]:date_key(r[1]) for r in list(csv.reader(f))[1:]}
    with paths[1].open(encoding='utf-8-sig') as f:
        blocked = {r[6] for r in list(csv.reader(f))[1:]}
    records,accepted = [],defaultdict(list)
    with paths[-1].open(encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        names = next(reader)
        for i,r in enumerate(reader,2):
            n = int(r[15])
            day = date_key(r[names.index('Date')])
            assert day in prior.values()
            if day.isoformat() in blocked or n<7 or n>41:
                continue
            v = list(map(Decimal,r[16:16+n-1]))
            if min(v[:6])<=0:
                continue
            times = [Decimal(r[1])+sum(v[:j]) for j in range(7)]
            limit = Decimal('0.002')
            for tag,g,t in accepted[day]:
                if tag==r[0] and min(abs(a-b) for a in t for b in times)<=limit:
                    break
                if tag!=r[0] and len(v)==len(g) and max(map(abs,(a-b for a,b in zip(g,v))))<limit:
                    break
            else:
                accepted[day].append((r[0],v,times))
                records.append((r[13] in prior,day.isoformat(),i,*encode(list(map(Fraction,v[:6])))))
    out = {}
    for key,skip in [('tag',False),('unseen-ID',True)]:
        freq = Counter(r[1] for r in records if not (skip and r[0]))
        d,i,x,y,a,b = zip(*(r[1:] for r in records if freq[r[1]]>1 and not (skip and r[0])))
        out[key] = d,i,np.array(x),np.array(y),a,b
    return out


def independent_picks(g):
    clocks = list(accumulate(g,initial=Fraction(0)))
    for slot in range(1,6):
        t = clocks[:slot]+clocks[slot+1:]
        trial = []
        for j,(left,right) in enumerate(pairwise(t)):
            v = t[:j+1]+[(left+right)/2]+t[j+1:]
            x = [float((y-z)/t[-1]) for z,y in pairwise(v)]
            values = [-float((right-left)/t[-1])]
            for u in (x,list(map(log,x))):
                bend = [abs(a-2*b+c) for a,b,c in zip(u,u[1:],u[2:])]
                values.append(fsum(bend))
                if u is not x:
                    values.append(fsum(s*s for s in bend))
                values.append(max(bend))
            trial.append(values)
        votes = []
        for costs in zip(*trial):
            best = min(costs)
            winners = [isclose(x,best,rel_tol=1e-12,abs_tol=1e-14) for x in costs]
            votes.append(winners[slot-1]/sum(winners))
        yield votes


def validate(key,panel):
    d,lines,_,_,x,y = panel
    raw = [a+b for a,b in zip(x,y)]
    scores = np.array([list(independent_picks(v)) for v in raw])
    np.testing.assert_array_equal(scores,main.omissions(np.asarray(raw,float)))
    first = { (d[i],tuple(raw[i])):i for i in reversed(range(len(raw))) }
    counts = Counter(day for day,v in first)
    idx = sorted(i for (day,_),i in first.items() if counts[day]>1)
    assert idx==main.tests(d,raw,True).tolist()
    labels = sorted(set(d[i] for i in idx))
    means = np.array([scores[[i for i in idx if d[i]==day]].mean((0,1)) for day in labels])
    gains = means[:,1:]-means[:,:1]
    sample = np.random.default_rng(4751).choice(len(labels),(19999,len(labels)))
    weights = np.array([np.bincount(row,minlength=len(labels)) for row in sample])
    bounds = np.quantile(weights@gains/len(labels),.05/34,axis=0)
    a,b = main.summarize(key,np.array(d)[idx],np.array(lines)[idx],scores[idx],False)
    np.testing.assert_allclose(a,gains.mean(0),atol=1e-12,rtol=0)
    np.testing.assert_allclose(b,bounds,atol=1e-12,rtol=0)
    print('checked',key,'omissions',scores.size)


if __name__=='__main__':
    paths = main.arguments().paths
    first,_ = main.panels(paths)
    first.update(main.tagged(paths))
    second = readers(paths)
    tagged = check_tags(paths)
    second.update(tagged)
    for name,panel in second.items():
        for j in (0,1,3,4,5):
            np.testing.assert_array_equal(panel[j],first[name][j])
        np.testing.assert_allclose(panel[2][:,1:],first[name][2],atol=1e-12,rtol=0)
        if name in ('S782M','S03','S28V'):
            validate(name,panel)
        if name not in tagged:
            continue
        expected = main.rounding(name,first[name],False)
        comparison = [(d,i,clock([1000*z for z in (a+b)]))
                      for d,i,a,b in zip(*panel[:2],*panel[4:]) if min(a+b)>=Fraction(1,1000)]
        assert expected==comparison
        print('checked clocks',name,len(expected))
    pairs,cases = 0,0
    for src in ('S02','noGAL'):
        train = second[src]
        for dst in tagged:
            test = second[dst]
            checks = verify(train,test)
            actual = main.donors(first[src],first[dst])
            np.testing.assert_allclose(checks,actual,atol=1e-10,rtol=0)
            for j in range(3):
                def make(row):
                    upto = 30 if j==0 else 14
                    return np.c_[row[:,:upto],row[:,30+j]]
                x,z = make(train[2]),make(test[2])
                t = train[3][:,j]
                b,_ = ridge(x[:,:-1],t,z[:,:-1])
                f,beta = ridge(x,t,z)
                pred,slope = main.model(first[src],first[dst],j)
                p = np.c_[b,f,np.full(len(z),t.mean())]
                np.testing.assert_allclose(p,pred,atol=1e-9,rtol=0)
                assert abs(beta-slope)<1e-9
                weights = Counter(test[0])
                scores = np.average((np.c_[p,checks[:,:,j]]-test[3][:,j,None])**2,0,
                                    weights=[1/weights[d] for d in test[0]])
                print('checked',src,dst,main.TASKS[j],*np.round(scores,9))
                cases += len(z)
            pairs += len(x)*len(z)
    print('pairs',pairs,'predictions',cases)
