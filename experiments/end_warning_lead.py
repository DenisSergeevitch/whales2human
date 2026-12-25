"""Use only the nonwearer pulse stream for the warning and move the cutoff earlier."""
from bisect import bisect_left
from collections import Counter
from math import log
from pathlib import Path
from statistics import mean
import sys

from .end_warning import FACTOR, Q, S, features, flag, inputs, intervals


def test(rows,lead):
    times = sorted(t for x in rows if not x.b for t in x.t)
    group = intervals(rows,Counter())
    for _,elapsed,i,_ in group:
        risk = {}
        for e,length,j,_ in group:
            if length<elapsed:
                continue
            t = e+elapsed-lead
            k = bisect_left(times,t)
            z = k>=2 and Q<=t-times[k-1]<2*S and times[k-1]-times[k-2]<=2*Q
            (w,_),f = features(rows,t)
            risk[j] = w, f[0], z

        def gain(index,unweighted):
            p = sum((1 if unweighted else v[0])*v[index] for v in risk.values())
            p /= sum(1 if unweighted else v[0] for v in risk.values())
            return log((FACTOR if risk[i][index] else 1)/(1+(FACTOR-1)*p))
        yield (gain(1,False),gain(2,False),gain(2,True),int(risk[i][2]),
               int(len({v[2] for v in risk.values()})>1))


if __name__=='__main__':
    for day, calls in inputs(Path(sys.argv[1])).items():
        flag(calls)
        for lead in [0,Q]:
            groups = {name:list(test([x for x in calls if x.sheet==name],lead))
                      for name in sorted({x.sheet for x in calls})}
            a,b,c,z,v = zip(*(r for g in groups.values() for r in g))
            print('lead',day,lead,len(a),mean(a),mean(b),mean(c),sum(z),sum(v))
            for name in groups:
                q = [r for s,g in groups.items() if s!=name for r in g]
                print('delete',lead,name,*map(mean,list(zip(*q))[:3]))
