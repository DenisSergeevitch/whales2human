"""Role transition classification conditional on the published tempo roster."""
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE.parent/'tempo-merge/run.py'))


def load(R,C):
    read = parent['read']
    calls = read(C,parent['C'])
    roster = parent['roster'](read(R,parent['R']),calls,
                             read(HERE.parents[1]/'tools/coda-pairs.csv',parent['PAIRS']))
    X,y,days,units = [],[],[],[]
    for (date,_,_,n),events in roster:
        day = date.isoformat()
        unit = '2015-03-31' if day=='2015-04-01' else day
        def shape(event):
            gaps = np.array([float(calls[event.cline][f'ICI{i}']) for i in range(1,n)])
            return gaps/gaps.sum()
        for a,b in zip(events,events[1:]):
            g = np.log(float(b.time-a.time))
            X.append([g,g*g,a.value,b.value,abs(b.value-a.value),abs(shape(a)-shape(b)).sum()])
            y.append(int(a.role!=b.role))
            days.append(day)
            units.append(unit)
    assert len(X)==1569 and len(set(days))==13 and len(set(units))==12
    return tuple(map(np.array,(X,y,days,units)))


def fit(X,y,train):
    m,s = X[train].mean(axis=0),X[train].std(axis=0)
    Z = np.column_stack((np.ones(len(X)),(X-m)/np.where(s>0,s,1)))
    A = Z[train]
    b = np.zeros(Z.shape[1])
    penalty = np.eye(len(b))
    penalty[0,0] = 0
    for _ in range(50):
        p = expit(A@b)
        g = A.T@(p-y[train])+penalty@b
        if abs(g).max()<1e-8:
            break
        b -= np.linalg.solve((A.T*(p*(1-p)))@A+penalty,g)
    else:
        raise ArithmeticError('No convergence')
    return Z[~train]@b


def folds(X,y,dates,units):
    for unit in np.unique(units):
        test = units==unit
        z = fit(X,y,~test)
        loss = np.logaddexp(0,z)-y[test]*z
        yield [(day,loss[dates[test]==day].mean()) for day in np.unique(dates[test])]


def score(X,y,dates,units):
    return np.array([np.mean([loss for _,loss in fold]) for fold in folds(X,y,dates,units)])


def main(R,C):
    X,y,d,u = load(R,C)
    b,f = [dict(row for fold in folds(x,y,d,u) for row in fold) for x in (X[:,:5],X)]
    with (HERE/'scores.csv').open('w',newline='') as stream:
        out = csv.writer(stream,lineterminator='\n')
        out.writerow('date unit pairs switches baseline extended gain'.split())
        for day in sorted(b):
            k = d==day
            out.writerow([day,u[k][0],k.sum(),y[k].sum(),
                          *(f'{x:.9f}' for x in (b[day],f[day],b[day]-f[day]))])
    base,full = (score(x,y,d,u) for x in (X[:,:5],X))
    delta = base-full
    omitted = (delta.sum()-delta)/(len(delta)-1)
    print(len(y),y.sum(),base.mean(),full.mean(),delta.mean(),sum(delta>0),min(omitted),max(omitted))


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
