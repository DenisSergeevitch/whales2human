"""Can history alone place the selected clock? All definitions are in plan.md."""
import csv
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax

ROOT = Path(__file__).resolve().parents[1] / "group-turns"
CLOCKS = np.r_[0, np.arange(-48,-14,3), np.arange(15,55,3)] * 60
HASHES = {
    'known': ('f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed',
              'f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de',
              '372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285'),
    'new': ('2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58',
            '7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0',
            '58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa')}


def read(panel):
    groups = []
    for name, digest in zip(('encounters','moments','pieces'), HASHES[panel]):
        path = ROOT / panel / (name + '.csv')
        assert sha256(path.read_bytes()).hexdigest() == digest
        records = defaultdict(list)
        with path.open() as f:
            for row in csv.DictReader(f):
                records[int(row['encounter'])].append(row)
        groups.append(records)
    enc, moments, pieces = groups
    for i, [r] in enc.items():
        at = float(r['clock'])
        dates = {datetime.fromtimestamp(at+t, timezone.utc).date().isoformat()
                 for t in (-7200,0,7200)}
        dep = r['deployment']
        data = {int(v['moment']):v for v in moments[i]}
        counts = np.array(r['clicks'].split(),int)
        drop = (r['holes'] or len(counts)!=280 or
                (dep=='dep04_s9' and max(dates)>='2020-04-02') or
                any(m not in data or data[m]['whole']!='1' for m in CLOCKS))
        if drop:
            print('excluded for coverage or date',panel,i)
            continue
        ends = np.array([int(t['at'])+30 for t in pieces[i]])
        rate = np.array([float(t['way']) for t in pieces[i]])

        def net(v):
            return ((v>=.3).sum()-(v<=-.3).sum())/(len(v)+3)

        X, Y = [], []
        for m in CLOCKS:
            x = []
            for end in (m-60,m-420,m-780):
                j = (end+4080)//30
                assert 12 <= j <= 280
                w = rate[(ends>end-360)&(ends<=end)]
                x.extend((np.log1p(counts[j-12:j].sum()), np.log1p(len(w)), net(w)))
            X.append(x)
            y = float(data[m]['net'])
            v = rate[(ends>m+390)&(ends<=m+1110)]
            assert abs(net(v)-y) < .000051
            Y.append(y)
        yield dict(panel=panel, dates=dates, dep=dep, i=i, x=X, net=Y)


def split():
    records = list(read('known')) + list(read('new'))
    links = []
    for r in records:
        days = r['dates'].copy()
        for old in links[:]:
            if old & days:
                links.remove(old)
                days.update(old)
        links.append(days)
    for r in records:
        r['block'] = min(next(g for g in links if g & r['dates']))
    test = [r for r in records if r['panel']=='new']
    used = {r['block'] for r in test}
    train = []
    for r in records:
        if r['panel']=='known':
            if r['block'] in used:
                print('excluded for overlap',r['i'], sorted(r['dates']))
            else:
                train.append(r)
    for label, data in [('train',train),('test',test)]:
        k = len({r['block'] for r in data})
        assert k >= 20
        print(label,len(data),'groups',k)
        for r in data:
            print(label,r['i'],r['dep'],r['block'],','.join(sorted(r['dates'])))
    return train, test


def center(rows):
    v = np.array([r['x'] for r in rows])
    return v-v.mean(axis=1,keepdims=True)


def model(X, weights, check=False):
    rms = np.sqrt(weights @ (X*X).mean(axis=1)/weights.sum())
    z = X / np.where(rms<1e-10,1,rms)
    d = z.shape[-1]
    b = np.zeros(d)
    def objective(beta):
        u = z @ beta
        return weights @ (logsumexp(u,axis=1)-u[:,0])+5*(beta@beta)

    for _ in range(60):
        t = z @ b
        prob = np.exp(t-t.max(axis=1,keepdims=True))
        prob /= prob.sum(axis=1,keepdims=True)
        means = np.einsum('ij,ijk->ik',prob,z)
        grad = weights @ (means-z[:,0,:])+10*b
        if max(abs(grad))<1e-6:
            break
        a = z.reshape((-1,d))
        second = a.T @ (a*(weights[:,None]*prob).reshape(-1,1))
        hessian = second - means.T @ (means*weights[:,None]) + 10*np.eye(d)
        step = np.linalg.solve(hessian,grad)
        old = objective(b)
        while objective(b-step)>old+1.e-11:
            step /= 2
        b -= step
    else:
        raise ArithmeticError('fit did not converge')
    if check:
        def derivative(beta):
            R = softmax(z @ beta,axis=1)
            R[:,0] -= 1
            return np.einsum('i,ij,ijk->k',weights,R,z)+10*beta
        alt = minimize(objective, np.zeros(d), jac=derivative, method='BFGS',
                       options={'gtol':1.e-7})
        assert max(abs(alt.x-b))<2.e-6
    return b/np.where(rms<1e-10,1,rms)


def predict(Z, b):
    return softmax(Z @ b, axis=1)


LABELS = ['bits','top','p0','real','uniform','model','C','M','C-M','M-C/2','other26','weighted26']


def outcomes(p, y):
    best = p==p.max(axis=1,keepdims=True)
    real = y[:,0]
    ref = y.mean(axis=1)
    fitted = (p*y).sum(axis=1)
    c,m = real-ref, fitted-ref
    return np.column_stack((np.log2(27*p[:,0]),best[:,0]/best.sum(axis=1),p[:,0],
                             real,ref,fitted,c,m,c-m,m-c/2,y[:,1:].mean(axis=1),
                             (p[:,1:]*y[:,1:]).sum(axis=1)/p[:,1:].sum(axis=1)))


def display(label, v):
    print(label,' '.join(f'{val:.6f}' for val in v))


def member(rows):
    names = sorted({r['block'] for r in rows})
    return np.array([names.index(r['block']) for r in rows])


def draw(rng, ids):
    k = ids.max()+1
    return np.bincount(rng.integers(0,k,size=k),minlength=k)[ids]


def main():
    toy = np.zeros((5,27,1))
    assert np.allclose(predict(toy,model(toy,np.ones(5))),1/27)
    toy[:,0,0] = 1
    assert (predict(toy,model(toy,np.ones(5)))[:,0]>1/27).all()
    train, test = split()
    x,z = map(center,(train,test))
    y = np.array([r['net'] for r in test])
    one = np.ones(len(train))
    print(' '.join(LABELS))
    for label, which in [('clicks',slice(0,None,3)), ('full',slice(None))]:
        b = model(x[:,:,which],one,True)
        P = predict(z[:,:,which],b)
        assert np.allclose(predict(z[:,::-1,which],b),P[:,::-1])
        table = outcomes(P,y)
        display(label,table.mean(axis=0))
        if label=='full':
            for r,row in zip(test,table):
                display('test '+str(r['i']),row)
    for key in ('block','dep'):
        for omit in sorted({r[key] for r in train+test}):
            w = np.array([r[key]!=omit for r in train],int)
            keep = [r[key]!=omit for r in test]
            v = outcomes(predict(z,model(x,w)),y)[keep]
            display('omit '+omit,v.mean(axis=0))
    rng = np.random.default_rng(438603)
    A,B = member(train),member(test)
    draws = []
    for _ in range(10000):
        w, h = draw(rng,A),draw(rng,B)
        try:
            scores = outcomes(predict(z,model(x,w)),y)
            draws.append(h @ scores / h.sum())
        except ArithmeticError:
            continue
    print('draws',len(draws),'failures',10000-len(draws))
    print(' '.join(LABELS))
    for q,v in zip(['lower','median','upper'],np.quantile(draws,[.025,.5,.975],axis=0)):
        display(q,v)


if __name__=='__main__':
    main()
