"""Decode role predictions with an independently supplied previous annotation."""
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
model = runpy.run_path(str(HERE/'model.py'))


def results(R,C):
    X,y,days,units = model['load'](R,C)
    p = model['parent']
    read = p['read']
    roster = p['roster'](read(R,p['R']),read(C,p['C']),
                         read(HERE.parents[1]/'tools/coda-pairs.csv',p['PAIRS']))
    previous,target = np.array([(a.role,b.role) for key,events in roster
                                for a,b in zip(events,events[1:])]).T
    assert np.array_equal(previous^target,y)
    for name,x in [('base',X[:,:5]),('shape',X)]:
        prob = np.zeros(len(y))
        for u in np.unique(units):
            k = units==u
            prob[k] = expit(model['fit'](x,y,~k))
        for threshold in (.5,.8,.9,.95):
            switch = prob>=threshold
            take = switch | (1-prob>=threshold)
            focal = take & ((previous^switch)==1)
            for omit in ['none',*np.unique(units)]:
                mask = units!=omit
                k = mask & take
                f = mask & focal
                yield [name,threshold,omit,sum(mask),sum(k),len(set(units[k])),
                       sum(k & switch & (y==0)),sum(k & ~switch & (y==1)),
                       sum(f & (target==0)),sum(f & (target==1)),sum(mask & (target==1)),
                       len(set(units[f]))]


if __name__ == '__main__':
    data = list(results(*map(Path,sys.argv[1:])))
    with (HERE/'decisions.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('model cutoff omitted total decided units false_switch missed_switch false_focal true_focal focal_total focal_units'.split())
        out.writerows(data)
