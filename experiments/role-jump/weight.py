"""Refit after deleting each unit and vary training and scoring weights."""
from collections import Counter
import csv
from pathlib import Path
from runpy import run_path
import sys
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent


def weights(d,u):
    counts = Counter(d)
    days = Counter(dict(zip(d,u)).values())
    w = np.array([1/(days[group]*counts[day]) for day,group in zip(d,u)])
    return w*len(w)/w.sum()


def balanced(x,y,train,w):
    mu = np.average(x[train],axis=0,weights=w)
    sd = np.sqrt(np.average((x[train]-mu)**2,axis=0,weights=w))
    z = np.column_stack((np.ones(len(y)),(x-mu)/np.where(sd>0,sd,1)))
    a = z[train]
    b = np.zeros(a.shape[1])
    ridge = np.diag([0]+[1]*x.shape[1])
    for _ in range(50):
        p = expit(a@b)
        g = a.T@(w*(p-y[train]))+ridge@b
        if abs(g).max()<1e-8:
            return z[~train]@b
        b -= np.linalg.solve((a.T*(w*p*(1-p)))@a+ridge,g)
    raise ArithmeticError('No convergence')


def evaluate(m,x,y,d,u,training):
    loss = np.empty((len(y),2))
    for group in np.unique(u):
        train = u!=group
        w = weights(d[train],u[train])
        for j,features in enumerate((x[:,:5],x)):
            if training=='pair':
                z = m['fit'](features,y,train)
            else:
                z = balanced(features,y,train,w)
            loss[~train,j] = np.logaddexp(0,z)-y[~train]*z
    return loss


def main(r,c,helper):
    m = run_path(str(helper))
    x,y,d,u = m['load'](r,c)
    original = len(m['parent']['read'](r,m['parent']['R']))
    print('selected,original',len(d)+len(set(d)),original)
    with (HERE/'weight.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('omitted train evaluation pairs baseline extended gain positive_dates positive_units'.split())
        for omit in ['none',*np.unique(u)]:
            k = u!=omit
            day,unit = d[k],u[k]
            for training in ('pair','unit'):
                loss = evaluate(m,x[k],y[k],day,unit,training)
                w = weights(day,unit)
                gain = loss[:,0]-loss[:,1]
                posdates = sum(gain[day==s].mean()>0 for s in np.unique(day))
                posunits = sum(np.dot(gain[unit==s],w[unit==s])>0 for s in np.unique(unit))
                def record(scope,idx,wt):
                    a,b = np.average(loss[idx],axis=0,weights=wt)
                    out.writerow([omit,training,scope,idx.sum(),*(f'{v:.9f}' for v in (a,b,a-b)),posdates,posunits])
                for name,wt in [('pair',None),('unit',w)]:
                    record(name,np.ones(len(day),bool),wt)
                if omit=='none':
                    for s in np.unique(day):
                        record(s,day==s,None)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:3]),Path(sys.argv[3]) if len(sys.argv)>3 else HERE/'model.py')
