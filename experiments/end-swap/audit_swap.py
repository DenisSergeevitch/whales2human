"""Direct pairwise score from the frozen roster. Independent of the vectorized scores."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from math import fsum
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

CLOCK = np.linspace(1.5, 7.5, 61)


def template(d):
    return np.clip(1.5-abs(CLOCK-(d+3)), 0, 1)


def angles(mag, stamp, fs):
    # Each local lookup uses the original integer tick with exact interpolation indices.
    ticks = int(10*stamp) + np.array([1,-1])[:,None]*np.arange(15,76)
    def sample(t):
        raw = t*int(2*fs)
        ix, r = np.divmod(raw,20)
        return (mag[ix]*(20-r[...,None])+mag[ix+1]*r[...,None])/20
    a,b = sample(ticks-5),sample(ticks+5)
    norm = lambda v: np.sqrt(np.sum(v**2,axis=-1,keepdims=True))
    a,b = a/norm(a), b/norm(b)
    # The half-angle formula avoids the cross product and arccos.
    return np.log1p(np.degrees(2*np.arctan2(norm(a-b),norm(a+b)))[...,0])


def replay(root, keys, ref):
    assert sha256(keys.read_bytes()).hexdigest() == (
        'e959f52b593563e549fa7ab1237ea26aa5fe482d067be80f3a985e7a8231366c')
    selected = {int(q.split()[1]) for q in keys.read_text().splitlines()}
    pins = ref/'heard-call.sha256'
    assert sha256(pins.read_bytes()).hexdigest() == (
        '04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3')
    with (root/'S19A/retag.csv').open(encoding='utf-8-sig', newline='') as src:
        table = dict(enumerate(DictReader(src),2))
    names = defaultdict(set)
    stats = defaultdict(list)
    within = defaultdict(list)
    counts = Counter()
    used = set()
    for line in pins.read_text().splitlines():
        digest, file = line.split()
        path = root/file
        assert sha256(path.read_bytes()).hexdigest() == digest
        if path.suffix != '.mat':
            continue
        tag = 'sw'+path.name[5:9]
        date = path.name[:8]
        name = Counter(r['Name'] for r in table.values()
                       if r['Tag']==tag and float(r['Focal'] or 'nan')==1)
        names[date].add(name.most_common(1)[0][0])
        mat = loadmat(path, variable_names=['fs','M'])
        fs = float(mat['fs'].item())
        by_count = defaultdict(list)
        for i in sorted(selected):
            r = table[i]
            if r['Tag'] != tag:
                continue
            n = int(r['nClicks'])
            xs = [D(r['ICI'+str(j)] or 'NaN') for j in range(1,n)]
            if not all(x.is_finite() and x > 0 for x in xs):
                counts['invalid'] += 1
                continue
            counts['valid'] += 1
            s = D(r['TsTo'])
            by_count[n].append((s, i, (r['REC'],r['Bout']),
                                template(float(sum(xs))),
                                template(float(min(3,(n-1)*xs[0]))),
                                angles(mat['M'],s,fs)))
        for calls in by_count.values():
            for (s,i,bi,hi,pi,yi),(t,j,bj,hj,pj,yj) in combinations(sorted(calls),2):
                if t-s < 10:
                    continue
                u = hi-hj
                X = np.column_stack([np.ones_like(CLOCK), CLOCK, template(0), pi, pj])
                w = u-X@np.linalg.lstsq(X,u,rcond=1e-10)[0]
                if np.linalg.norm(w)<1e-9:
                    w[:] = 0
                row = [u@u,w@w,*((yj-yi)@w)]
                stats[date].append(row)
                if bi == bj:
                    within[date].append(row)
                used.update([i,j])
    assert counts == {'valid':596,'invalid':3}
    groups = []
    for date in names:
        group = {date}
        for comp in groups[:]:
            if any(names[z] & names[date] for z in comp):
                group |= comp
                groups.remove(comp)
        groups.append(group)
    print('events, scoring dates, groups', len(used), len(stats), len(groups))
    for label, data in [('primary',stats),('same bout',within)]:
        byday = {d:np.mean(rows,axis=0) for d,rows in sorted(data.items())}
        raw,energy,post,pre = np.sum(list(byday.values()),axis=0)
        print(label, sum(map(len,data.values())), 'pairs, energy/raw and post,pre,net',
              *(f'{v:.8f}' for v in (energy/raw, post/energy,pre/energy,(post-pre)/energy)))
        if label == 'primary':
            totals = [fsum(byday[d][2]-byday[d][3] for d in days if d in byday)
                      for days in groups if any(d in byday and byday[d][1]>0 for d in days)]
            exceed = sum(fsum(w*s for w,s in zip(totals,x)) >= post-pre-1e-10
                         for x in product([1,-1],repeat=len(totals)))
            print('tail',exceed,2**len(totals))


if __name__ == '__main__':
    replay(*map(Path, sys.argv[1:]))
