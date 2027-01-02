"""Distribution of seconds left at click two on later catalogue dates."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
COARSE = set("""1992-06-24 1992-09-11 1992-09-12 1992-09-14 1992-10-02
1992-10-03 1992-10-04 1992-10-22 1993-01-11 1993-02-04 1993-02-26
1993-02-27 1993-03-28 1993-04-13 1993-04-15 1993-04-16 1993-04-23
1993-04-24 1993-04-26 1993-04-27 1993-04-28""".split())
CLANS = 'FP PALI PO REG RI SH SI'.split()


def read(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError(path)
    data = defaultdict(list)
    loss, seen = Counter(), set()
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        day, clan, group = r['date'], r['clan_name'], r['grpvar']
        if len(day)!=10 or date.fromisoformat(day).year!=int(r['year']):
            loss['bad date'] += 1
            continue
        if day in COARSE:
            loss['coarse'] += 1
            continue
        if clan not in CLANS or group in ('', '#N/A'):
            loss['label'] += 1
            continue
        n = int(r['nclicks'])
        g = tuple(Decimal(r[f'ICI{i}'] or '0') for i in range(1, n))
        if not g or min(g)<=0 or g[0]<Decimal('.015'):
            loss['prefix or gaps'] += 1
            continue
        if (day, clan, g) in seen:
            loss['duplicate'] += 1
            continue
        seen.add((day, clan, g))
        data[clan].append((day, group, float(g[0]), n-2, float(sum(g[1:]))))
    print('Sequential exclusions',dict(loss),'kept',len(seen))
    assert len(seen)+loss.total()==24237
    return data


def partition(records):
    stop = defaultdict(str)
    days = defaultdict(list)
    for day, grp, *record in records:
        stop[grp] = max(day, stop[grp])
        days[day].append((grp, record))
    blocks, last = [], ''
    for day in sorted(days):
        if day>last:
            blocks.append([])
        blocks[-1].append(day)
        last = max([last]+[stop[g] for g,_ in days[day]])
    k = 2*len(blocks)//3
    a = {g for b in blocks[:k] for d in b for g,_ in days[d]}
    z = {g for b in blocks[k:] for d in b for g,_ in days[d]}
    assert not (a & z)
    rows = [np.array([x for d in b for _,x in days[d]]) for b in blocks]
    for which, part, values in [('train',blocks[:k],rows[:k]),('test',blocks[k:],rows[k:])]:
        print(which, len(part), sum(map(len,values)), 'stops', sum(int(sum(x[:,1]==0)) for x in values),
              ' '.join(f'{b[0]}..{b[-1]}:{len(x)}' for b,x in zip(part,values)))
    return np.vstack(rows[:k]), rows[k:], min(k,len(rows)-k)>=2


def distributions(rows):
    count, seconds = rows[:,1:].T
    pos = count>0
    p = pos.mean()
    assert (seconds[~pos]==0).all()
    x = seconds.copy()
    w = np.full(len(rows),1/len(rows))
    if p==0:
        return (x,w), (x,w)
    # Collapse identical count draws while preserving all ordered-pair masses.
    values, freq = np.unique(count[pos],return_counts=True)
    tempo = seconds[pos]/count[pos]
    v = np.r_[0., (values[:,None]*tempo).ravel()]
    q = np.r_[1-p, np.repeat((freq/len(rows))/len(tempo),len(tempo))]
    mu = q@v
    assert abs(q.sum()-1)<1e-11
    assert abs(mu-p*count[pos].mean()*tempo.mean())<1e-11
    return (x,w), (v,q)


def score(draw, target):
    x,w = draw
    order = np.argsort(x)
    x,w = x[order],w[order]
    f = np.r_[0.,np.cumsum(w)]
    area = np.r_[0.,np.cumsum(x*w)]
    i = np.searchsorted(x,target,side='right')
    # Half expected absolute difference between independent forecast values.
    half = ((x*f[:-1]-area[:-1])*w).sum()
    loss = target*(2*f[i]-1) + area[-1] - 2*area[i] - half
    # Independent CDF integral. Start at smallest forecast, add x<=y pieces
    # from the left and x>y pieces from the right, splitting the containing step.
    widths = np.diff(x)
    left = np.r_[0.,np.cumsum(widths*f[1:-1]**2)]
    right = np.r_[np.cumsum((widths*(1-f[1:-1])**2)[::-1])[::-1],0.]
    u,v = np.maximum(i-1,0),np.minimum(i,len(x)-1)
    integral = left[u]+right[v]+(target-x[u])*f[i]**2+(x[v]-target)*(1-f[i])**2
    np.testing.assert_allclose(loss,integral,rtol=0.,atol=1e-10)
    return loss,(target-area[-1])**2


def predict(train, test, bins):
    ranks = (np.arange(1,bins)*len(train)+bins-1)//bins
    cuts = np.sort(train[:,0])[ranks-1]
    ref = np.searchsorted(cuts,train[:,0])
    new = np.searchsorted(cuts,test[:,0])
    forecasts = {b:distributions(train[ref==b]) for b in sorted(set(ref))}
    losses = np.empty((len(test),4))
    for b in sorted(set(new)):
        k = min(forecasts,key=lambda i:abs(i-b))
        observed = test[new==b,2]
        scores = [score(x,observed) for x in forecasts[k]]
        losses[new==b] = np.array([scores[0][0],scores[1][0],scores[0][1],scores[1][1]]).T
    return losses


def checks():
    # Two ways of taking exactly one second. Recombination adds .5 and 2.
    a,b = distributions(np.array([[.15,1,1],[.15,2,1]]))
    assert np.allclose(sorted(b[0]), [0,.5,1,1,2])
    assert score(a,np.array([1]))[0][0]==0
    assert score(b,np.array([1]))[0][0]==.09375
    a,b = distributions(np.array([[.15,0,0],[.15,1,1],[.15,2,1]]))
    for x,w in (a,b):
        y = np.array([0,.12,.5,1,1.2,4])
        brute = np.abs(y[:,None]-x)@w - (w@np.abs(x[:,None]-x)@w)/2
        assert np.allclose(score((x,w),y)[0],brute)
        assert np.isclose(w[x==0].sum(),1/3)


def gain(loss):
    return 1-loss[...,0]/loss[...,1]


def summary(clan, train, test):
    values = []
    allrows = np.vstack(test)
    for bins in [1,10,20]:
        loss = predict(train,allrows,bins)
        block = np.array([v.mean(0) for v in np.split(loss,np.cumsum(list(map(len,test)))[:-1])])
        avg = block.mean(0)
        sample = np.random.default_rng(5076).choice(block,size=(5000,len(block))).mean(1)
        lo,hi = np.quantile(gain(sample),[.025,.975])
        print(clan,bins,'paired, product CRPS and MSE', ' '.join('%.8f'%v for v in avg),
              'relative gain and limits %.5f %.5f %.5f'%(gain(avg),lo,hi),
              'blocks better',int(sum(block[:,0]<block[:,1])),len(test))
        values.append(avg)
    return values


def main():
    checks()
    data = read(sys.argv[1])
    scores, sufficient = [], True
    for clan in CLANS:
        print(clan)
        train,test,ok = partition(data[clan])
        sufficient &= ok
        scores.append(summary(clan,train,test))
    scores = np.array(scores)
    for n,avg in zip([1,10,20],scores.mean(0)):
        print('pooled',n,'paired, product CRPS and MSE', ' '.join('%.8f'%v for v in avg),
              'relative gain %.5f'%gain(avg))
    main = scores[:,1,:]
    won = int((gain(main)>0).sum())
    omit = [gain(np.delete(main,i,0).mean(0)) for i in range(len(CLANS))]
    print('Ten bins. Leave one clan out',dict(zip(CLANS,[round(float(x),6) for x in omit])))
    print('Blocks sufficient',sufficient,'wins',won,'pass',bool(sufficient and won>=5
          and min(omit+[gain(main.mean(0))])>=.01))


if __name__=='__main__':
    main()
