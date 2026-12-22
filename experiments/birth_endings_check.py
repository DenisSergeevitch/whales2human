"""Rebuild row lists, QR ridge and six integer costs independently."""
from collections import Counter, defaultdict
from itertools import pairwise
from decimal import Decimal
import xlrd
import csv
from datetime import date
from fractions import Fraction
from itertools import permutations
from math import lcm, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import birth_endings as main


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
    panels = {}
    for key, path in zip(('S01', 'S02'), paths):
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
    return panels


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


def additions(paths):
    groups, earlier = defaultdict(list), []
    with paths[2].open(encoding="utf-8-sig") as src:
        for i, row in enumerate(csv.reader(src)):
            if i:
                v = [Fraction(Decimal(g)) for g in row[4:10]]
                if all(g>0 for g in v):
                    groups["S05"].append((row[0], i+1, *encode(v)))
    for old, file in main.inventory(paths):
        s = xlrd.open_workbook(str(file)).sheet_by_index(0)
        for i,row in enumerate(s.get_rows(),1):
            stamps = [Decimal(str(c.value)) for c in row if c.ctype==2]
            v = [b-a for a,b in pairwise(stamps)]
            if len(v)<6 or min(v[:6])<=0:
                continue
            if not old:
                if any(len(v)==len(u) and k!=file and
                       max(map(abs,(a-b for a,b in zip(v,u))))<Decimal(".002")
                       for k,u in earlier):
                    continue
                g = [Fraction(d) for d in v[:6]]
                groups[file.stem.split("-")[0]].append((file.stem,i,*encode(g)))
            earlier.append((file,v))
    result = {}
    for key, samples in groups.items():
        if len(samples)>1:
            d,l,x,y,a,b = zip(*samples)
            result[key] = d,l,np.array(x),np.array(y),a,b
    return result


if __name__=='__main__':
    paths = main.arguments()
    first, second = {}, readers(paths)
    for key,path in zip(("S01","S02"),paths):
        first.update(main.read(key,path,set()))
    tests, segments = main.extension(paths,first)
    first.update(tests)
    second.update(additions(paths))
    assert set(first)==set(second)
    for name,panel in second.items():
        for j in (0,1,3,4,5):
            np.testing.assert_array_equal(panel[j],first[name][j])
        np.testing.assert_allclose(panel[2][:,1:],first[name][2],atol=1e-12,rtol=0)
        if name in tests:
            counted = 0
            for a,b in zip(panel[4],panel[5]):
                ms = [1000*t for t in a+b]
                if min(ms)>=1:
                    assert clock(ms)==main.change(ms)
                    counted += 1
            print("checked clocks",name,counted)
    pairs,cases = 0,0
    for src in ('S01','S02','noGAL'):
        train = second[src]
        for dst in tests:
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
                losses = (np.c_[p,checks[:,0,j]]-test[3][:,j,None])**2
                print('checked',src,dst,main.TASKS[j],*np.round(losses.mean(0),9))
                if dst=="S05":
                    g = losses[:,[0,2,3]]-losses[:,[1]]
                    omits = [np.mean([v for v,d in zip(g,test[0]) if d!=s],0) for s in segments]
                    expected = np.array([np.min(omits,0),np.max(omits,0)]).T.ravel()
                    np.testing.assert_allclose(expected,main.drop(g,test[0],segments),
                                               atol=1e-9,rtol=0)
                cases += len(z)
            pairs += len(x)*len(z)
    print('pairs',pairs,'predictions',cases)
