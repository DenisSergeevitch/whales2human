"""Predict depth speed when another voice enters a wearer's ongoing coda."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import log, log1p
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b':26830,'078a':35600,'085a':34260,'106a':30655,'119a':33470}
SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
SECOND = 10**18
MS = SECOND//1000


def ticks(value):
    d = Decimal(value or '0')*SECOND
    if int(d)!=d:
        raise ValueError(value)
    return int(d)


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Input changed at {path.name}')
    return path


def depth(data,tag):
    pins = (Path(__file__).parent/'translator/sensors.sha256').read_text()
    digest,name = next((d,n) for d,n in map(str.split,pins.splitlines()) if n[5:9]==tag)
    fields = loadmat(verify(data/'S06'/name,digest),variable_names=['p','fs'],squeeze_me=True)
    if fields['fs']!=10:
        raise ValueError('Rate')
    p = np.asarray(fields['p'],dtype=float)
    return p[:10*(END[tag]-30)] if tag in END else p


@dataclass
class Case:
    tag: str
    line: int
    cue: tuple
    first: bool
    short: bool
    acoustic: list
    pressure: np.ndarray


def cases(data):
    table = verify(data/'S19A/retag.csv',SOURCE)
    group = defaultdict(list)
    with table.open(encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            group[r['Tag'][2:]].append((line,ticks(r['TsTo']),r))
    exclusions = Counter()
    out = []
    for tag in TAGS:
        p = depth(data,tag)
        calls = group[tag]
        other = [(j,t) for j,t,r in calls if r['Focal']=='0.0']
        for line,a,r in calls:
            if r['Focal']!='1.0':
                continue
            x,y = ticks(r['ICI1']),ticks(r['ICI2'])
            if int(r['nClicks'])<3 or min(x,y)<=0:
                exclusions['incomplete'] += 1
                continue
            mid,b = a+x,a+x+y
            # No arrivals after b enter even the coincidence screen.
            observed = [(j,t) for j,t in other if a-2*MS<=t<=b]
            if any(min(abs(t-m) for m in (a,mid,b))<=2*MS for j,t in observed):
                exclusions['within 2 ms'] += 1
                continue
            if any(t>b-20*MS for j,t in observed):
                exclusions['late entry'] += 1
                continue
            cue = tuple(j for j,t in observed if a<t<=b-20*MS)
            i = (10*b)//SECOND
            if i<100 or i+31>=len(p) or not np.isfinite(p[i-100:i+32]).all():
                exclusions['pressure'] += 1
                continue
            n = Counter(q['Focal'] for _,t,q in calls if a-10*SECOND<=t<a)
            sound = [log(x/SECOND),log(y/SECOND),log((x+y)/SECOND),log1p(n['1.0']),log1p(n['0.0'])]
            out.append(Case(tag,line,cue,any(a<t<mid for j,t in observed),
                            x+y<=800*MS,sound,p[i-100:i+32].copy()))
    print('eligible',len(out),'sequential exclusions',dict(exclusions))
    return out


def design(rows,early):
    p = np.stack([r.pressure for r in rows])
    j = 60 if early else 100
    time = np.arange(-10,11)/10
    def trend(end):
        window = p[:,end-20:end+1]
        return (window-window.mean(axis=1,keepdims=True))@time/(time@time)
    x = [np.array([r.acoustic for r in rows]),p[:,j]]
    for end in (j-40,j-20,j):
        v = trend(end)
        x.extend([v,abs(v)])
    cue = np.array([bool(r.cue) for r in rows])
    return np.column_stack([*x,cue]),np.log1p(abs(trend(j+31))),np.log1p(abs(v)),cue


def fit(x,y,tags):
    scores = np.zeros((len(y),2))
    slopes = np.zeros(len(y))
    for hold in sorted(set(tags)):
        train,test = tags!=hold,tags==hold
        counts = Counter(tags[train])
        w = np.array([1/(len(counts)*counts[k]) for k in tags[train]])
        mean,intercept = w@x[train],w@y[train]
        scale = np.sqrt(w@((x[train]-mean)**2))
        if not np.all(scale>0):
            raise ValueError('Constant feature')
        z = (x-mean)/scale
        for col,k in enumerate((x.shape[1]-1,x.shape[1])):
            a = z[train,:k].T*w
            coef = np.linalg.solve(a@z[train,:k]+.01*np.eye(k),a@(y[train]-intercept))
            scores[test,col] = np.maximum(0,intercept+z[test,:k]@coef)
        slopes[test] = coef[-1]/scale[-1]
    return scores,slopes


def score(rows,mode,writer):
    tags = np.array([r.tag for r in rows])
    x,y,last,cue = design(rows,mode=='earlier')
    pred,slopes = fit(x,y,tags)
    pred = np.column_stack((last,pred))
    err = np.column_stack(((pred-y[:,None])**2,abs(np.expm1(pred)-np.expm1(y[:,None]))))
    short = cue & np.array([r.short for r in rows])
    if writer:
        for i,r in enumerate(rows):
            writer.writerow([mode,r.tag,r.line,','.join(map(str,r.cue)),int(r.short),y[i],*pred[i],slopes[i]])
    for label,mask in [('cued',cue),('all',np.ones_like(cue)),('short cued',short)]:
        if mode=='earlier' and label!='short cued':
            continue
        if mode=='second' and label=='short cued':
            continue
        units = sorted(set(tags[mask]))
        parts = []
        signs = []
        for tag in units:
            ix = mask & (tags==tag)
            v = err[ix].mean(0)
            parts.append(v)
            s = slopes[ix][0]
            signs.append(s<0)
            if mode=='main' and label=='cued':
                print(tag,ix.sum(),sum(tags==tag),'base full gain slope',v[1],v[2],v[1]-v[2],s)
        mean = np.mean(parts,axis=0)
        gains = np.array([v[1]-v[2] for v in parts])
        print(mode,label,'n dates',mask.sum(),len(units),'negative slopes',sum(signs))
        print('MSE then MAE m/s, persist base full',*mean)
        print('gain',gains.mean(),'relative',gains.mean()/mean[1])
        if mode=='main' and label=='cued':
            delete = (gains.sum()-gains)/(len(gains)-1)
            tail = sum(np.dot(v,gains)>=gains.sum()-1e-12 for v in product((-1,1),repeat=len(gains)))
            print('wins',sum(gains>0),'omission',min(delete),max(delete),'tail',tail,2**len(gains))
            gain = err[:,1]-err[:,2]
            print('helped, hurt, tied',sum(gain[mask]>0),sum(gain[mask]<0),sum(gain[mask]==0))
            for choose in (min,max):
                i = choose(np.flatnonzero(mask),key=lambda k:gain[k])
                r = rows[i]
                print('S19A row and cues',r.line,r.cue,'actual, base, full m/s',
                      *np.expm1([y[i],pred[i,1],pred[i,2]]))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--details',type=Path,help='new local TSV, forecasts in log1p m/s')
    args = parser.parse_args()
    rows = cases(args.root)
    file = args.details.open('x',newline='') if args.details else None
    try:
        writer = csv.writer(file,delimiter='\t',lineterminator='\n') if file else None
        if writer:
            writer.writerow('mode tag wearer_line entry_lines short y persistence base full slope'.split())
        score(rows,'main',writer)
        score(rows,'earlier',writer)
        score([r for r in rows if not r.first],'second',writer)
    finally:
        if file:
            file.close()
