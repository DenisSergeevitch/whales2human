"""T-639. Predict a spectral code change from timing order at click three."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path

import numpy as np

PIN = '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'
PREFIXES = [''.join(k) for k in product('ai',repeat=3)]
RULES = ('no_switch','prevalence','base','full','reversed')


def sample(path):
    if sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('S03 digest mismatch')
    seen, rows, issued = set(), [], Counter()
    with path.open(encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            day = datetime.strptime(r['date'],'%Y%m%d').date().isoformat()
            key = day, r['codanum']
            if day[:4]!='2023' or key in seen:
                raise ValueError('date or key')
            seen.add(key)
            text = r['autovpkcodastr']
            a,b,c,d = (D(r[f'ICI{j}'] or 0) for j in range(1,5))
            if text[:3] not in PREFIXES or min(a,b)<D('.015'):
                continue
            issued[day] += 1
            if len(text)<4 or text[3] not in 'ai' or c<=0:
                continue
            inside = len(text)>=5 and text[4] in 'ai' and d>0
            rows.append((line,day,text[:3],a,b,int(text[3]!=text[2]),inside))
    dates = sorted({k[0] for k in seen})
    if len(dates)!=23:
        raise ValueError('date count')
    print('rows',len(seen),'issued',issued.total(),'scored',len(rows))
    for group in dates[:12], dates[12:]:
        part = [r for r in rows if r[1] in group]
        print('panel',group[0],group[-1],'input / issued / scored / changed',
              sum(k[0] in group for k in seen),sum(issued[d] for d in group),len(part),sum(r[5] for r in part))
    return rows,issued,dates


def design(rows,rounded):
    x = []
    for _,_,prefix,a,b,_,_ in rows:
        if rounded:
            a,b = (z.quantize(D('.001'),rounding=ROUND_HALF_EVEN) for z in (a,b))
        total,h = log(a+b),log(b/a)
        x.append([*(prefix==word for word in PREFIXES),total,total**2,abs(h),h])
    return np.array(x)


def weights(days):
    counts = Counter(days)
    return np.array([1/(len(counts)*counts[d]) for d in days])


def fit(x,y,w,test):
    center = w @ x
    sd = np.sqrt(w @ ((x-center)**2))
    sd[np.ptp(x,axis=0)==0] = 1
    z = (x-center)/sd
    h = z.T*w
    scale = np.linalg.solve(h @ z + .01*np.eye(z.shape[1]), h @ (y-w@y))
    return w @ y + (test-center) @ (scale/sd), scale[-1]/sd[-1]


def forecast(rows,train,rounded=False):
    x = design(rows,rounded)
    y = np.asarray([r[5] for r in rows])
    w = weights([r[1] for r,keep in zip(rows,train) if keep])
    model = x[train]
    test = x[~train]
    base,_ = fit(model[:,:-1],y[train],w,test[:,:-1])
    full,slope = fit(model,y[train],w,test)
    rev = full-2*slope*test[:,-1]
    print('unscaled signed coefficient',slope)
    return np.column_stack((np.zeros(len(test)),np.full(len(test),w@y[train]),base,full,rev)).clip(0,1)


def evaluate(label,rows,p,issued,details):
    lines,days,_,_,_,y,_ = map(np.asarray,zip(*rows))
    losses = (p-y[:,None])**2
    dates = np.unique(days)
    daily = np.array([losses[days==d].mean(axis=0) for d in dates])
    gain = daily[:,2] - daily[:,3]
    print(label,'scored switches dates',len(y),y.sum(),len(dates))
    print('equal date',daily.mean(axis=0),'gain',gain.mean(),'relative',gain.mean()/daily[:,2].mean())
    print('pooled',losses.mean(axis=0))
    if label=='primary':
        count = sum(sum(s*v for s,v in zip(seq,gain))>=gain.sum()-1e-12
                    for seq in product((-1,1),repeat=len(dates)))
        print('upper sign tail',count,2**len(dates))
        for d,l,g in zip(dates,daily,gain):
            m = days==d
            print('date',d,issued[d],m.sum(),y[m].sum(),
                  *(f'{v:.9f}' for v in [l[2],l[3],g,(gain.sum()-g)/(len(gain)-1)]))
        influence = weights(days)*(losses[:,2]-losses[:,3])
        for i in [influence.argmax(),influence.argmin()]:
            print('extreme',lines[i],days[i],y[i],p[i,2],p[i,3],influence[i])
    if details:
        for i,d,t,q in zip(lines,days,y,p):
            details.writerow([label,i,d,t,*q])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--details',type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=10)
    rows,issued,dates = sample(args.source)
    train = np.array([r[1] in dates[:12] for r in rows])
    tests = [r for r in rows if r[1] in dates[12:]]
    interior = np.array([r[-1] for r in tests])
    print('order',*RULES)
    out = args.details.open('w',newline='') if args.details else None
    try:
        writer = csv.writer(out,delimiter='\t',lineterminator='\n') if out else None
        if writer:
            writer.writerow(['mode','line','date','switch',*RULES])
        original = forecast(rows,train)
        evaluate('primary',tests,original,issued,writer)
        evaluate('interior',[r for r in tests if r[-1]],original[interior],issued,writer)
        evaluate('rounded',tests,forecast(rows,train,True),issued,writer)
    finally:
        if out:
            out.close()


if __name__=='__main__':
    main()
