"""Reconstruct S01 features and solve ridge logistic score equations."""
from decimal import Decimal
from math import log
from pathlib import Path
from runpy import run_path
import sys
import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit


def rebuild(roles, calls, links):
    m = run_path(str(Path(__file__).resolve().parents[1]/'tempo-merge/run.py'))
    table = m['read'](calls,m['C'])
    roster = m['roster'](m['read'](roles,m['R']), table, m['read'](links,m['PAIRS']))
    dates, values, labels = [], [], []
    for (date, _, _, n), events in roster:
        last = None
        for e in sorted(events,key=lambda item:item.time):
            row = table[e.cline]
            intervals = [Decimal(row[f'ICI{i}']) for i in range(1,n)]
            total = sum(intervals)
            shape = [v/total for v in intervals]
            duration = log(float(total))
            assert abs(duration-e.value)<1e-14
            if last:
                prev, old, length = last
                g = log(float(e.time-prev.time))
                l1 = sum(abs(a-b) for a,b in zip(old,shape,strict=True))
                values.append([g,g*g,length,duration,abs(length-duration),float(l1)])
                labels.append(int(e.role != prev.role))
                dates.append(date.isoformat())
            last = e, shape, duration
    return np.array(dates), np.array(values), np.array(labels)


def losses(x,y,test):
    train = x[~test]
    scale = train.std(axis=0)
    scale[scale==0] = 1
    design = np.column_stack([np.ones(len(y)), (x-train.mean(axis=0))/scale])
    a = design[~test]

    def score(w):
        return a.T@(expit(a@w)-y[~test]) + np.r_[0.,w[1:]]

    result = least_squares(score,np.zeros(a.shape[1]),method='lm',xtol=1e-13)
    assert result.success and np.max(np.abs(score(result.x)))<1e-8
    return np.logaddexp(0,(1-2*y[test])*(design[test]@result.x))


def run(roles,calls,links):
    dates,x,y = rebuild(roles,calls,links)
    units = np.where(dates=='2015-04-01','2015-03-31',dates)
    assert len(y)==1569 and len(set(dates))==13 and len(set(units))==12
    means = []
    print('date pairs switches baseline extended')
    for day in sorted(set(units)):
        test = units==day
        loss = np.column_stack([losses(features,y,test) for features in (x[:,:5],x)])
        by_day = []
        for date in sorted(set(dates[test])):
            measured = loss[dates[test]==date].mean(axis=0)
            by_day.append(measured)
            print(date,sum(dates==date),y[dates==date].sum(),*measured)
        means.append(np.mean(by_day,axis=0))
    gain = np.array(means)@[1.,-1.]
    print('switches losses gain positive',y.sum(),*np.mean(means,axis=0),gain.mean(),sum(gain>0))
    print('unit gain omitted_gain')
    for i,day in enumerate(sorted(set(units))):
        print(day,gain[i],np.delete(gain,i).mean())


if __name__ == '__main__':
    a,b = map(Path,sys.argv[1:3])
    run(a,b,Path(sys.argv[3]) if len(sys.argv)>3 else a.with_name('pairs.csv'))
