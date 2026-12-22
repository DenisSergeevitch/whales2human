import csv
import math
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import file_digest
from itertools import accumulate, combinations, pairwise
from math import ceil, floor, log, sqrt
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

# Follow the date, release and source-credit choices of PR 760.
TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = ('114b', '119b', '078a', '085a', '090b')
LATER = ('091a', '097a', '100b', '133a', '134a')
RELEASE = {'114b': 23390, '119b': 31620, '078a': 35600, '085a': 34260, '090b': 32485}


# T-207 dual-credit audit (including the five additional pairs).
DISPUTED = {*range(7284, 7289), *range(7452, 7455), *range(7564, 7570),
            *range(8533, 8545), *range(8566, 8574), *range(8610, 8627)}


def verify(path, sha):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != sha:
            raise ValueError(f'Wrong input version: {path.name}')


FILES = {
    'sw14_114bprh10.mat': 'f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6',
    'sw14_119bprh10.mat': '782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e',
    'sw15_078aprh10.mat': 'd5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
    'sw15_085aprh10.mat': '4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc',
    'sw15_090bprh10.mat': '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
    'sw15_091aprh10.mat': 'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'sw15_097aprh10.mat': '10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5',
    'sw15_100bprh10.mat': '4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b',
    'sw16_133aprh10.mat': '06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261',
    'sw16_134aprh13.mat': 'c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6',
}


class Call(NamedTuple):
    line: int
    rec: str
    own: bool
    clicks: tuple
    pulse: object

    @property
    def t(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]

    @property
    def n(self):
        return len(self.clicks)


def sensors(tag):
    source = next(key for key in FILES if '_'+tag+'prh' in key)
    path = Path(sys.argv[2])/source
    verify(path, FILES[source])
    x = loadmat(path, variable_names=['fs', 'A', 'M', 'p'], squeeze_me=True)
    rate = F(25, 2) if tag == '134a' else F(10)
    assert x['fs'] == rate and len(x['p']) == len(x['A']) == len(x['M'])
    stop = len(x['p']) - int(60*rate)
    if tag in RELEASE:
        stop = min(stop, int((RELEASE[tag]-30)*rate))
    return rate, x['A'][:stop].astype(float), x['M'][:stop].astype(float)


def calls(path, tag):
    rows = []
    total = banned = 0
    with path.open(newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if r['Tag'] != 'sw'+tag:
                continue
            total += 1
            if int(r['codaNUM2018']) in DISPUTED:
                banned += 1
                continue
            n = int(r['nClicks'])
            if not 3<=n<=12:
                continue
            start = F(r['TsTo'])
            gaps = [F(r[f'ICI{j}'] or 0) for j in range(1,n)]
            if min(gaps)<=0 or sum(gaps)>2:
                continue
            own = r['Whale']=='1'
            assert r['Focal'] == ('1.0' if own else '0.0')
            p = [F(r[f'IPI{j}']) for j in range(1,n+1)
                 if float(r[f'IPI{j}'] or 0)>0 and math.isfinite(float(r[f'IPI{j}']))]
            pulse = median(p) if p else None
            rows.append(Call(i,r['REC'],own,tuple(accumulate(gaps,initial=start)),pulse))
    print('flow', tag, total, banned, len(rows))
    return sorted(rows,key=lambda x:(x.t,x.line))


def pair(rows):
    pool = [(y.t-x.t,x.t,x.line,y.line,x,y) for x,y in combinations(rows,2)
            if x.rec==y.rec and x.own!=y.own and 1<=y.t-x.t<=12]
    used = set()
    for _,_,i,j,x,y in sorted(pool):
        if i not in used and j not in used:
            used.update([i,j])
            yield x,y


def evaluate(rows,rate,a,m):
    def levels(r,shift):
        def window(start,end):
            i,j = ceil((start-shift)*rate),ceil((end-shift)*rate)
            if i<0 or j>len(a) or not np.isfinite(a[i:j]).all():
                raise ValueError("incomplete window")
            return log(sqrt((np.diff(a[i:j],axis=0)**2).sum(1).mean())+1e-10)
        return np.array([window(r.t-2,r.t-1),window(r.t-1,r.t),
                         window(r.t,r.t+F(1,2)),window(r.end,r.end+F(1,2))])
    motion = {r:[levels(r,dt) for dt in (0,8)] for r in rows}
    def correct(z):
        return (1+np.sign(z))/2
    out = defaultdict(list)
    for first,last in pair(rows):
        own,other = (first,last) if first.own else (last,first)
        def record(k,values):
            out['main'+k].append(values)
            out[('first' if first.own else 'second')+k].append(values)
        def diff(j):
            a,b,c,d = motion[own][j]-motion[other][j]
            return (b-a,b-c,d-c),(b,-c,d)
        change,level = diff(0)
        early,_ = diff(1)
        for j in range(3):
            record(str(j+1),[correct(change[j]),correct(level[j]),correct(early[j]),0.5])
        if not own.pulse or not other.pulse:
            continue
        for local in [False,True]:
            p = [r.pulse for r in rows if r.own and r.pulse and r.end<first.t
                 and (not local or r.rec==first.rec)]
            if len(p)<3:
                continue
            ref = median(p[-3:])
            z = abs(other.pulse-ref)-abs(own.pulse-ref)
            pulse = (1+int(z>0)-int(z<0))/2
            def combined(rise):
                return correct(rise) if abs(rise)>log(2) else pulse
            record('4rec' if local else '4',[combined(change[0]),correct(change[0]),pulse,
                                             combined(early[0]),0.5])
    for k,v in out.items():
        yield k,len(v),np.mean(v,axis=0)


def report(label, data):
    # Columns per test are observed followed by its fixed comparison values.
    def show(row):
        return ' '.join(f'{x:.8f}' for x in row)
    for k,subset in sorted(data.items()):
        for tag,(count,row) in subset.items():
            print('day', label, k, tag, count, show(row))
        y = np.array([r for _,r in subset.values()])
        adv = y[:,:1]-y[:,1:]
        leave = [(np.delete(adv,i,axis=0)).mean(axis=0) for i in range(len(y))]
        print(label,k,sum(c for c,_ in subset.values()),len(y),show(y.mean(0)),
              'wins',*(adv>0).sum(0),'min',show(np.min(leave,0)),
              'max',show(np.max(leave,0)))


if __name__ == '__main__':
    table = Path(sys.argv[1])
    verify(table, TABLE)
    for group, tags in [('dev',DEV), ('later',LATER)]:
        data = defaultdict(dict)
        for tag in tags:
            for k,count,row in evaluate(calls(table,tag),*sensors(tag)):
                data[k][tag] = count,row
        report(group,data)
