"""T-639 scalar input and augmented least-squares check."""
import csv
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean
import sys
import numpy as np


def data(path):
    pin = '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError('file mismatch')
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    days = sorted({r['date'] for r in rows})
    assert len(days)==23
    for i,r in enumerate(rows,2):
        seq = r['autovpkcodastr']
        if len(seq)<4 or set(seq[:4])-{'a','i'}:
            continue
        g1,g2,g3,g4 = (Fraction(r['ICI'+str(j)] or '0') for j in range(1,5))
        if min(g1,g2)<Fraction(3,200) or g3<=0:
            continue
        code = int(seq[:3].replace('a','0').replace('i','1'),2)
        target = int(seq[2]!=seq[3])
        mid = bool(len(seq)>4 and seq[4] in 'ai' and g4>0)
        yield i,days.index(r['date']),code,g1,g2,target,mid


def fit(x,y,rows,weight):
    raw = x[rows]
    center = np.average(raw,weights=weight,axis=0)
    scale = np.sqrt(np.average((raw-center)**2,weights=weight,axis=0))
    scale[scale<1e-12] = 1.
    z = np.column_stack((np.ones(len(x)),(x-center)/scale))
    augmented = np.vstack((z[rows]*np.sqrt(weight[:,None]),.1*np.eye(z.shape[1])[1:]))
    rhs = np.r_[y[rows]*np.sqrt(weight),np.zeros(x.shape[1])]
    coeff = np.linalg.lstsq(augmented,rhs,rcond=None)[0]
    return np.clip(z @ coeff,0,1),coeff[-1]/scale[-1]


def check(path,tsv):
    cases = list(data(path))
    line,day,code,_,_,y,inside = map(np.asarray,zip(*cases))
    tr = day<12
    weights = np.array([1/np.sum(day==d) for d in day[tr]])
    weights /= weights.sum()
    with tsv.open() as f:
        rows = list(csv.DictReader(f,delimiter='\t'))
    expected = {(r['mode'],int(r['line'])):r for r in rows}
    assert len(rows)==len(expected)
    errors = []
    for mode in ['primary','rounded','interior']:
        features = []
        for _,_,_,a,b,_,_ in cases:
            if mode=='rounded':
                a,b = [Fraction(round(v*1000),1000) for v in (a,b)]
            h = log(b)-log(a)
            s = log(a+b)
            features.append([s,s*s,abs(h),h])
        x = np.column_stack((np.eye(8)[code],features))
        base,_ = fit(x[:,:-1],y,tr,weights)
        full,slope = fit(x,y,tr,weights)
        x[~tr,-1] *= -1
        reversed_p,_ = fit(x,y,tr,weights)
        panel = ~tr & inside if mode=='interior' else ~tr
        for i in np.flatnonzero(panel):
            r = expected.pop((mode,line[i]))
            assert int(r['switch'])==y[i]
            values = (weights@y[tr],base[i],full[i],reversed_p[i])
            names = ('prevalence','base','full','reversed')
            errors.extend(abs(float(r[k])-v) for k,v in zip(names,values))
        g = (base-y)**2-(full-y)**2
        gains = [float(g[panel & (day==d)].mean()) for d in sorted(set(day[panel]))]
        signs = [0.]
        for value in gains:
            signs = [s+v for s in signs for v in (value,-value)]
        print(mode,panel.sum(),'gain %.12f'%mean(gains),'slope %.10f'%slope)
        if mode=='primary':
            print('tail',sum(s>=sum(gains)-1e-12 for s in signs),len(signs))
    assert not expected and max(errors)<1e-10
    print('checked rows',len(rows),'largest error %.4g'%max(errors))


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
