"""Independent Newton replay of multi-seed models using the supplied table."""
from pathlib import Path
import csv
import gzip
from itertools import groupby
import numpy as np
from scipy.special import logsumexp


def fit(x,ok,y):
    # Centre and scale only true candidate slots; mask can make a hole.
    valid=x[ok]
    mu=valid.mean(0)
    sd=valid.std(0)
    assert (sd>0).all()
    def design(x,m):
        a=np.zeros((*m.shape,x.shape[-1]+1))
        a[m,0]=1
        a[m,1:]=(x[m]-mu)/sd
        return a
    a=design(x,ok)
    penalty=np.eye(a.shape[2])
    penalty[0,0]=0
    truth=(np.arange(a.shape[1])==y[:,None])
    assert not (truth & ~ok).any()
    chosen=a[truth].sum(0)
    def objective(b):
        logits=np.where(ok,a@b,-np.inf)
        norm=np.logaddexp(logsumexp(logits,axis=1),0)
        return norm.sum()-chosen@b+0.5*b@penalty@b,np.exp(logits-norm[:,None])
    b=np.zeros(a.shape[2])
    for step in range(50):
        loss,p=objective(b)
        avg=(p[:,None]@a)[:,0]
        g=avg.sum(0)-chosen+penalty@b
        h=a[ok].T@(a[ok]*p[ok,None])-avg.T@avg+penalty
        if np.max(abs(g))<1e-7:
            break
        delta=np.linalg.solve(h,g)
        t=1.
        while objective(b-t*delta)[0]>loss+1e-9:
            t*=.5
            assert t>1e-9
        b-=t*delta
    else:
        raise ArithmeticError('Newton did not converge')
    assert np.max(abs(g)) < 1e-7
    def score(x,m):
        z=np.where(m,design(x,m)@b,-np.inf)
        return np.exp(z-np.logaddexp(0,logsumexp(z,axis=1))[:,None])
    return score


def read():
    with gzip.open(Path(__file__).with_name('id-delayfusion-slots.csv.gz'),'rt') as f:
        rows = [list(g) for _,g in groupby(csv.DictReader(f),key=lambda r:r['query'])]
    names = np.array([group[0]['file'] for group in rows])
    masked = np.array([group[0]['masked']=='1' for group in rows])
    original = np.array([group[0]['split']=='transfer' for group in rows])
    valid = np.arange(max(map(len,rows))) < np.array(list(map(len,rows)))[:,None]
    x = np.zeros((*valid.shape,11))
    y = np.full(len(rows),-1)
    cols = 'logit available hit shift residual_ms w1 w2 w3 b1 b2 b3'.split()
    for i,group in enumerate(rows):
        for j,r in enumerate(group):
            assert int(r['query'])==i
            if r['truth']==r['seed']:
                y[i] = j
            x[i,j] = [float(r[k]) for k in cols]
    assert (y[masked]==-1).all()
    return names,masked,original,valid,x,y


def report():
    names,masked,train,valid,x,y = read()
    date = np.array([f.split('.')[1][:8] for f in names])
    methods = {'local':[0], 'full':[0,1,2], 'shift':[0,1,3], 'residual':[0,1,2,4],
               'wave':[0,1,2,5,6,7], 'both':[0,1,2,4,5,6,7], 'control':[0,1,2,4,8,9,10]}
    print('sample method rule day known outside calls correct outsider_calls masked_calls')
    for method,columns in methods.items():
        z = x[:,:,columns]
        for sample,test in [('interior',~train),('transfer',train)]:
            p = np.zeros(valid.shape)
            fixed = np.zeros(len(y),bool)
            for day in (sorted(set(date[test])) if sample=='transfer' else [None]):
                use = train if day is None else train&(date!=day)
                held = test if day is None else test&(date==day)
                prob = fit(z[use],valid[use],y[use])(z,valid)
                p[held] = prob[held]
                limit = np.quantile(prob[use&~masked].max(1),.70)
                fixed[held] = prob[held].max(1)>=limit
            score = p.max(1)
            winner = p.argmax(1)
            quota = np.zeros(len(y),bool)
            for file in set(names[test]):
                ids = np.where((names==file)&~masked)[0]
                n = len(ids)*3//10
                if n:
                    selected = sorted(ids,key=lambda i:-score[i])[:n]
                    quota[selected] = True
                    quota |= (names==file)&masked&(score>=score[selected[-1]])
            rules = {'quota':quota,'fixed':fixed}
            if method=='residual':
                selected = x[np.arange(len(y)),winner]
                rules['confirmed'] = fixed&(selected[:,1]==1)&(selected[:,2]==1)
            for rule,issued in rules.items():
                for day in ['all',*sorted(set(date[test]))]:
                    sub = test if day=='all' else test&(date==day)
                    real = sub&~masked
                    c = issued&real
                    print(sample,method,rule,day,(real&(y>=0)).sum(),(real&(y<0)).sum(),
                          c.sum(),(c&(winner==y)).sum(),(c&(y<0)).sum(),(sub&masked&issued).sum())


if __name__ == '__main__':
    report()
