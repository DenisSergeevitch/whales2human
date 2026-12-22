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
    out = []
    total = banned = 0
    with path.open(newline='') as f:
        rows = csv.reader(f)
        header = next(rows)
        ix = header.index('ICI1')
        for i,r in enumerate(rows,2):
            def at(s):
                return r[header.index(s)]
            if at('Tag')[2:] != tag:
                continue
            total += 1
            if int(at('codaNUM2018')) in DISPUTED:
                banned += 1
                continue
            n = int(at('nClicks'))
            if not 2<=n<=41:
                continue
            times = [Decimal(at('TsTo'))]
            for g in r[ix:ix+n-1]:
                times.append(times[-1]+Decimal(g or 0))
            if any(v<=u for u,v in pairwise(times)):
                continue
            own = float(at('Focal')) == 1
            assert own == (int(at('Whale')) == 1)
            pulse = None
            out.append(Call(i,at('REC'),own,tuple(map(F,times)),pulse))
    print('flow', tag, total, banned, len(out))
    return sorted(out,key=lambda r:(r.t,r.line))


def features(a,m):
    field = [v/math.hypot(*v) for v in m]
    angles = [2*math.atan2(math.dist(v,w),math.hypot(*(v+w))) for v,w in pairwise(field)]
    steps = [y-x for x,y in pairwise(a)]
    squares = [v@v for v in steps]
    return (sum((math.hypot(*v)-math.hypot(*w))**2 for v,w in pairwise(a))/sum(squares),
            log(mean(angles)+1e-10),mean(int(u@v<0) for u,v in pairwise(steps)),
            max(squares)/sum(squares),log(mean(squares))/2)


def evaluate(rows,rate,a,m):
    for strict in (False,True):
        changes = defaultdict(list)
        for call in rows:
            windows = {}
            end = call.t*rate
            for stop in [0,1,6,7]:
                right = end-stop*rate
                indices = [i for i in range(floor(right-rate),floor(right)+1)
                           if right-rate<=i<right and (not strict or i>right-rate)]
                if min(indices)<0 or max(indices)>=len(m):
                    break
                v,w = a[indices],m[indices]
                if not np.isfinite(v).all() or not np.isfinite(w).all():
                    break
                if any(not math.hypot(*z) for z in w) or np.all(v==v[0]):
                    break
                windows[stop] = features(v,w)
            if len(windows)==4:
                for dt in (0,6):
                    changes[call.own,dt].append(np.subtract(windows[dt],windows[dt+1]))
        n = len(changes[True,0])
        print('roles', strict, rows[0].rec,n,len(changes[False,0]))
        if min(n,len(changes[False,0]))<3:
            continue
        for j in range(5):
            u,v,w,z = [mean(x[j] for x in changes[key])
                       for key in [(True,0),(True,6),(False,0),(False,6)]]
            yield ('strict' if strict else 'main')+str(j+1),n,[u,0,v,w,z]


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
