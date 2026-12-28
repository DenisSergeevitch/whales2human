"""Post hoc transfer support screens, unchanged held predictions."""
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.special import expit

HERE = Path(__file__).resolve().parent
transfer = runpy.run_path(str(HERE/'transfer.py'))


def masks(train,test,selected,extra):
    def types(roster,d):
        return np.array([roster[i][0][2] for i in d['group']])
    source = types(selected,train)
    target = types(extra,test)
    for x,u,kind,novel in zip(test['X'],test['unit'],target,test['novel'],strict=True):
        ok = train['unit']!=u
        X = train['X'][ok]
        outside = (x<X.min(axis=0)) | (x>X.max(axis=0))
        values = X[source[ok]==kind,-1]
        assert novel==(not len(values))
        strict = not (outside.any() or novel)
        yield outside[-1],outside.any(),novel,strict,strict and values.min()<=x[-1]<=values.max()


def evaluate(R,C):
    train,test = transfer['data'](R,C)
    selected,extra,*_ = transfer['groups'](R,C)
    shape,anywhere,novel,strict,local = np.array(list(masks(train,test,selected,extra))).T
    z = transfer['logits'](train,test)
    y = test['y']
    loss = np.logaddexp(0,z)-y[:,None]*z
    for name,k in [('all',np.ones_like(shape)),('outside_shape',shape),('inside_shape',~shape),
                   ('outside_any',anywhere),('novel',novel),('seen',~novel),
                   ('strict',strict),('type_range',local)]:
        row = [name,sum(k),len(set(test['unit'][k])),sum(y[k])]
        if k.any():
            b,s = transfer['mean_loss'](loss,test,k)
            row += [f'{b-s:.8f}',f'{np.mean(loss[k,0]-loss[k,1]):.8f}']
        else:
            row += ['','']
        for j in (0,1):
            prob = expit(z[:,j])
            take = k & ((prob>=.9)|(1-prob>=.9))
            row += [sum(take),sum(take & ((prob>=.9)!=y))]
        yield row


if __name__ == '__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    with (HERE/'support.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('scope pairs units changes unit_gain pair_gain base_take base_errors shape_take shape_errors'.split())
        out.writerows(rows)
