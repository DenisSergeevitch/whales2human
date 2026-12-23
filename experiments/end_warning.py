"""May transfer of a pause warning on fixed, within-sheet risk sets."""
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from math import floor, log, log1p
from pathlib import Path
from random import Random
from statistics import mean
import sys

import soundfile
import xlrd

S = 10**9
Q = S//4
FACTOR = .781


@dataclass
class Call:
    sheet: str
    i: int
    b: bool
    t: list
    bad: bool


def inputs(root):
    data = defaultdict(list)
    checked = {}
    for f in ['inputs.sha256','may-audio.sha256']:
        for line in Path(__file__).with_name(f).read_text().splitlines():
            h, name = line.split()
            if name.startswith('S04/'):
                path = root/name
                assert sha256(path.read_bytes()).hexdigest()==h
                checked[path.stem, path.suffix] = path
    assert len(checked)==54
    for (name, ext), path in sorted(checked.items()):
        if ext!='.xls':
            continue
        ws = xlrd.open_workbook(path).sheet_by_index(0)
        if set(ws.col_values(1)[1:]) != {0,1}:
            print('skip roles', name, ws.nrows-1)
            continue
        if name in ('sw140b_Coda_27','sw143a_Coda_8'):
            print('skip disputed', name, ws.nrows-1)
            continue
        info = soundfile.info(checked[name,'.flac'])
        day = 20 if name.startswith('sw140') else 23
        for i in range(1,ws.nrows):
            row = ws.row_values(i)
            t = [round(x*S) for x in row[4:] if x!='']
            bad = len(t)<2 or t!=sorted(set(t)) or t[0]<0 or t[-1]>=round(info.duration*S)
            data[day].append(Call(name, i+1, bool(row[1]), t, bad))
        print('input', name, info.samplerate, info.frames, ws.nrows-1)
    return data


def flag(calls):
    for x,y in combinations(calls,2):
        if x.sheet[:6]!=y.sheet[:6] and (x.b or y.b) and len(x.t)==len(y.t)>=2:
            if all(abs((b-a)-(v-u))<=2_000_000 for a,b,u,v in zip(x.t,x.t[1:],y.t,y.t[1:])):
                x.bad = y.bad = True
        if x.sheet==y.sheet and x.b!=y.b:
            if any(abs(a-b)<=2_000_000 for a,b in product(x.t,y.t)):
                x.bad = y.bad = True


def intervals(calls, c):
    wearer = sorted((x for x in calls if x.b), key=lambda x:x.t[0])
    c['wearer'] += len(wearer)
    c['other'] += len(calls)-len(wearer)
    c['flagged'] += sum(x.bad for x in calls)
    c['terminal'] += bool(wearer)
    kept = []
    for x,y in zip(wearer,wearer[1:]):
        e, s = x.t[-1], y.t[0]
        if s-e<=Q:
            c['early'] += 1
        elif s-e>60*S:
            c['late'] += 1
        elif x.bad or y.bad or any(z.bad and z.t[-1]>=e-60*S and z.t[0]<=s for z in calls):
            c['bad'] += 1
        else:
            kept.append((e,s-e,x.i,y.i))
    return sorted(kept)


def features(calls,t):
    b = sum(x.b and t-60*S<x.t[-1]<t for x in calls)
    ages, ends = [], []
    for x in calls:
        if not x.b:
            n = bisect_left(x.t,t)
            if n>=2:
                ages.append(t-x.t[n-1])
                if n==len(x.t):
                    ends.append(ages[-1])
    a = sum(2*S<=u<60*S for u in ages)
    weights = [(1+a)**p*(1+b)**q for p,q in ((.18,-.204),(.16,-.194))]
    flags = [any(lo<=u<hi for u in seq) for lo,hi,seq in
             ((Q,8*Q,ages),(9*Q,16*Q,ages),(0,8*Q,ends),(Q,8*Q,ends))]
    return weights, flags


def score(sheet, calls, c):
    group = intervals(calls, c)
    for i, (e,L,x,y) in enumerate(group):
        risk = {j:features(calls,a+L) for j,(a,b,_,_) in enumerate(group) if b>=L}
        w = [v[0][0] for v in risk.values()]
        alternate = [v[0][1] for v in risk.values()]
        ix = list(risk).index(i)
        flags = list(zip(*(v[1] for v in risk.values())))
        z = flags[0]
        base = log(sum(w)/w[ix])
        other = log(sum(alternate)/alternate[ix])
        gains = [log1p((FACTOR-1)*f[ix])-log1p((FACTOR-1)*sum(a*b for a,b in zip(w,f))/sum(w))
                 for f in flags]
        c['events'] += 1
        c['single'] += len(w)==1
        c['contrast'] += len(set(z))>1
        c['flags'] += z[ix]
        c['false_hit'] += z[ix] and not flags[-1][ix]
        c['slots'] += len(w)
        c['pauses'] += sum(z)
        c['false'] += sum(a and not b for a,b in zip(z,flags[-1]))
        c['uniform'] += mean(z)
        c['expected'] += sum(a*b for a,b in zip(w,z))/sum(w)
        print('event',sheet,x,y,L,len(w),sum(z),*(int(f[ix]) for f in flags),base,other,*gains)
        yield sheet, [base,other,base-gains[0],*gains], w, z, ix


def summary(rows):
    return [mean(v) for v in zip(*(x[1] for x in rows))]


def shifted(w,z,ix,fraction):
    h = floor(fraction*len(w))
    v = z[-h:]+z[:-h]
    return log1p((FACTOR-1)*v[ix])-log1p((FACTOR-1)*sum(a*b for a,b in zip(w,v))/sum(w))


def report(days):
    def average(skip=None):
        return mean(mean(r[1][3] for r in rows if r[0]!=skip) for rows in days.values())
    observed = average()
    names = sorted({r[0] for rows in days.values() for r in rows})
    for name in names:
        print('omit',name,average(name))
    x = [summary(rows)[3] for rows in days.values()]
    signs = sum(mean(i*j for i,j in zip(x,k))>=observed-1e-12
                for k in product((1,-1),repeat=len(days)))
    rng = Random(466)
    null = []
    for _ in range(999):
        draw = {k:rng.random() for k in names}
        null.append(mean(mean(shifted(w,z,i,draw[k]) for k,_,w,z,i in rows)
                         for rows in days.values()))
    print('overall',observed,signs,2**len(days),1+sum(v>=observed-1e-12 for v in null),
          1+len(null),mean(null))


if __name__ == '__main__':
    dates = {}
    for day, calls in inputs(Path(sys.argv[1])).items():
        flag(calls)
        groups,c = defaultdict(list),Counter()
        for x in calls:
            groups[x.sheet].append(x)
        rows = []
        for name, group in sorted(groups.items()):
            r = list(score(name,group,c))
            rows.extend(r)
            print('sheet',name,len(r),*summary(r))
        print('flow', day, dict(c))
        print('day', day, *summary(rows))
        dates[day] = rows
    report(dates)
