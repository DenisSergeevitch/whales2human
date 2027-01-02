"""Exact unordered partitions of curated overlapping pairs."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE.parent/'hear-overlap-crossview'/'run.py'))


def sample(value):
    try:
        v = Decimal(value)
    except InvalidOperation:
        return None
    if not v.is_finite() or v <= Decimal('2.72') or v == 65535:
        return None
    return int((120*v).to_integral_value(rounding=ROUND_HALF_UP))


def views(path, counts=None):
    if counts is None:
        counts = defaultdict(Counter)
    _, rows, _ = M['load'](path)
    with open(path, newline='') as f:
        raw = list(csv.DictReader(f))
    refs = defaultdict(list)
    for a,b in M['DEV']+M['HELD']:
        offset = M['offset'](rows,a,b)[0]
        refs[a].append(M['outcomes'](rows,a,b,offset))
        refs[b].append(M['outcomes'](rows,b,a,-offset))
    for tag in sorted(refs):
        role = 'dev' if tag in M['DEV'][0] else 'held'
        for cl in M['clusters'](rows,tag):
            ks = cl['rows']
            if M['ctype'](rows,cl) != 'overlapping':
                continue
            if any(rows[k]['maxici'] > 1 or not any(r[k]=='same' for r in refs[tag]) for k in ks):
                continue
            c = counts[role,tag[:5]]
            c['all'] += 1
            if len(ks) != 2:
                c['other'] += 1
                continue
            if len(cl['t']) > 16:
                c['large'] += 1
                continue
            stamps = sorted((round(float(t)*1e6), k, j) for k in ks
                            for j,t in enumerate(rows[k]['clicks'],1))
            t = tuple(v for v,_,_ in stamps)
            if len(set(t)) < len(t):
                c['same_time'] += 1
                continue
            p = tuple(sample(raw[k]['IPI'+str(j)]) for _,k,j in stamps)
            if None in p:
                c['missing'] += 1
                continue
            truth = tuple(i for i,(_,k,_) in enumerate(stamps) if k == stamps[0][1])
            assert frozenset(truth) in cl['truth']
            c['eligible'] += 1
            yield dict(role=role,tag=tag,t=t,p=p,truth=truth,
                       tracker=M['tracker'](cl['t'],1.1,.6,.9)==cl['truth'])


def parts(n):
    for size in range(3,n-2):
        for rest in combinations(range(1,n),size-1):
            a = (0,)+rest
            b = tuple(i for i in range(1,n) if i not in a)
            if a[-1] > b[0]:
                yield a,b


def scores(view):
    t,p = view['t'],view['p']
    def pulse(group):
        x = sorted(p[i] for i in group)
        mid = x[(len(x)-1)//2]
        return sum(abs(v-mid) for v in x)
    def tempo(group):
        return sum(abs(t[i]-2*t[j]+t[k]) for i,j,k in zip(group,group[1:],group[2:]))
    for key, cost in [('pulse',pulse),('tempo',tempo)]:
        choices = sorted((cost(a)+cost(b),a) for a,b in parts(len(t)))
        if choices[0][0] == choices[1][0]:
            yield key,'hold'
        else:
            yield key,'right' if choices[0][1] == view['truth'] else 'wrong'


def main(path):
    counts = defaultdict(Counter)
    for v in views(path,counts):
        c = counts[v['role'],v['tag'][:5]]
        for key,status in scores(v):
            c[key+'_'+status] += 1
        c['tracker_right' if v['tracker'] else 'tracker_wrong'] += 1
    cols = 'all other large same_time missing eligible pulse_right pulse_wrong pulse_hold tempo_right tempo_wrong tempo_hold tracker_right tracker_wrong'.split()
    with (HERE/'split.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['role','date_code',*cols])
        for (role,date),c in sorted(counts.items()):
            out.writerow([role,date,*(c[k] for k in cols)])
    assert [sum(c['all'] for (role,_),c in counts.items() if role==x) for x in ('dev','held')] == [56,13]


if __name__ == '__main__':
    main(sys.argv[1])
