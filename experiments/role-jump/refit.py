"""Independent score equations and decoded labels on the additional groups."""
import csv
from decimal import Decimal
from math import log
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit

HERE = Path(__file__).resolve().parent


def unit(day):
    return '2015-03-31' if day == '2015-04-01' else day


def fit(x, y, z):
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd==0] = 1
    a = np.column_stack((np.ones(len(x)),(x-mu)/sd))

    def equations(w):
        return a.T @ (expit(a@w)-y) + np.r_[0.,w[1:]]

    result = least_squares(equations, np.zeros(a.shape[1]), method='lm', xtol=1e-13)
    assert result.success and max(abs(equations(result.x))) < 1e-8
    return result.x[0]+((z-mu)/sd) @ result.x[1:]


def test_pairs(groups, bad, roles, calls):
    for (date, _, kind, n), events in sorted(groups):
        last = None
        for e in sorted(events, key=lambda a:a.time):
            r, c = roles[e.rline], calls[e.cline]
            assert kind == c['CodaType'] and e.time == Decimal(r['TsTo'])
            label = int(Decimal(r['Focal']))
            assert label == e.role
            intervals = [Decimal(c[f'ICI{i}']) for i in range(1,n)]
            total = sum(intervals)
            shape = [g/total for g in intervals]
            duration = log(float(total))
            if last:
                a,old,length,prev = last
                if a.rline not in bad and e.rline not in bad:
                    t = log(float(e.time-a.time))
                    l1 = float(sum(abs(x-y) for x,y in zip(old,shape,strict=True)))
                    yield date.isoformat(),kind,prev,label,[t,t*t,length,duration,abs(length-duration),l1]
            last = e,shape,duration,label


def write(name, columns, rows):
    with (HERE/name).open('w',newline='') as h:
        out = csv.writer(h,lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


def main(r,c,folder=HERE):
    rebuild = runpy.run_path(str(HERE/'check.py'))['rebuild']
    d,x,y = rebuild(r,c,HERE.parents[1]/'tools/coda-pairs.csv')
    selected,extra,bad,roles,calls = runpy.run_path(str(folder/'transfer.py'))['groups'](r,c)
    assert len(selected)==13 and len(extra)==11 and len(d)==1569
    for (day,_,_,_), events in selected:
        seq = sorted(events,key=lambda e:e.time)
        assert np.array_equal(y[d==day.isoformat()],[int(a.role!=b.role) for a,b in zip(seq,seq[1:])])
    assert not {e.rline for _,g in selected for e in g} & {e.rline for _,g in extra for e in g}
    dates,kinds,prev,nxt,z = map(np.array,zip(*test_pairs(extra,bad,roles,calls)))
    units = np.array(list(map(unit,dates)))
    tr_units = np.array(list(map(unit,d)))
    logits = np.zeros((len(z),2))
    novel = np.zeros(len(z),bool)
    for u in sorted(set(units)):
        keep, test = tr_units!=u, units==u
        seen = {key[2] for key,_ in selected if unit(key[0].isoformat())!=u}
        novel[test] = [k not in seen for k in kinds[test]]
        for j in (0,1):
            logits[test,j] = fit(x[keep,:5+j],y[keep],z[test,:5+j])
    change = prev!=nxt
    loss = np.logaddexp(0,logits*np.where(change,-1,1)[:,None])
    scores, decisions = [], []
    for scope, mask in [('all',units!=''),('unseen',novel)]:
        if not mask.any():
            continue
        def add(group, ix, value):
            scores.append([scope, group, ix.sum(), change[ix].sum(),len(set(units[ix])),
                           *(f'{v:.9f}' for v in [*value,value[0]-value[1]])])
        averages = {}
        for day in sorted(set(dates[mask])):
            ix = mask & (dates==day)
            averages[day] = loss[ix].mean(axis=0)
            add(day,ix,averages[day])
        means = {u: np.mean([a for k,a in averages.items() if unit(k)==u],axis=0)
                 for u in sorted(set(units[mask]))}
        add('pairs',mask,loss[mask].mean(axis=0))
        add('units',mask,np.mean(list(means.values()),axis=0))
        if len(means)>1:
            for u in means:
                add('omit_'+u,mask & (units!=u),np.mean([a for k,a in means.items() if k!=u],axis=0))
        for j,name in enumerate(('baseline','extended')):
            prob = expit(logits[:,j])
            for cut in (.5,.9):
                issue = mask & (np.maximum(prob,1-prob)>=cut)
                toggle = prob >= cut
                decoded = prev ^ toggle
                decisions.append([scope,name,cut,mask.sum(),issue.sum(),len(set(units[issue])),
                                  sum(issue & (decoded==nxt)),sum(issue & toggle & ~change),
                                  sum(issue & ~toggle & change), sum(issue & (decoded>nxt)),
                                  sum(issue & (decoded==1) & (nxt==1)),sum(nxt[mask])])
    write('refit.csv','scope group pairs switches units baseline extended gain',scores)
    write('refit-decisions.csv','scope model cut pairs issued units correct false_change missed_change false_one right_one true_one',decisions)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
