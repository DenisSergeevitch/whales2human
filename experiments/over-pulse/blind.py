"""Withhold or propose a specific overlapping pair from pooled marks."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(HERE/'split.py'))
M = S['M']
METHODS = ('timing','pulse','count','gap')


def propose(t,p):
    n = len(t)
    if not 6 <= n <= 16 or len(set(t)) < n:
        return {}

    def timing(g):
        return sum(abs(t[i]-2*t[j]+t[k]) for i,j,k in zip(g,g[1:],g[2:]))

    def pulse(g):
        x = sorted(p[i] for i in g)
        mid = x[(len(x)-1)//2]
        return sum(abs(i-mid) for i in x)

    result = {}
    for method, cost in [('timing',timing),('pulse',pulse)]:
        if method == 'pulse' and None in p:
            continue
        best = None
        for a,b in S['parts'](n):
            v = cost(a)+cost(b)
            if best is None or v < best:
                best = v
                candidate = frozenset((frozenset(a),frozenset(b)))
            elif v == best:
                candidate = None
        if candidate is None:
            continue
        single = cost(tuple(range(n)))
        result[method] = (Fraction(single-best,single) if single else 0,candidate)
        if method == 'timing':
            result['count'] = (n,candidate)
            result['gap'] = (-min(b-a for a,b in zip(t,t[1:])),candidate)
    return result


def records(path):
    _,rows,_ = M['load'](path)
    with open(path,newline='') as f:
        raw = list(csv.DictReader(f))
    refs = defaultdict(list)
    for a,b in M['DEV']+M['HELD']:
        offset = M['offset'](rows,a,b)[0]
        refs[a].append(M['outcomes'](rows,a,b,offset))
        refs[b].append(M['outcomes'](rows,b,a,-offset))
    for tag in sorted(refs):
        role = 'dev' if tag in M['DEV'][0] else 'held'
        for cl in M['clusters'](rows,tag):
            keys = cl['rows']
            if any(rows[k]['maxici'] > 1 for k in keys):
                continue
            marks = sorted((round(float(t)*1e6), k,j) for k in keys
                           for j,t in enumerate(rows[k]['clicks'],1))
            t = tuple(v for v,_,_ in marks)
            p = tuple(S['sample'](raw[k]['IPI'+str(j)]) for _,k,j in marks)
            offers = propose(t,p)
            yield dict(tag=tag,role=role,kind=M['ctype'](rows,cl),t=t,
                       confirmed=all(any(r[k]=='same' for r in refs[tag]) for k in keys),
                       complete=None not in p,offers=offers,supported=set(offers),truth=cl['truth'])


def evaluate(path):
    data = list(records(path))
    cuts = {}
    for method in METHODS:
        scores = sorted((r['offers'][method][0] for r in data if r['role']=='dev'
                         and r['confirmed'] and r['kind']=='single' and method in r['supported']),
                        reverse=True)
        cuts[method] = scores[2] if len(scores)>=3 else float('-inf')
    for r in data:
        r['cuts'] = cuts
        r['issued'] = {m for m,(v,_) in r['offers'].items() if v>cuts[m]}
        r['right'] = {m for m in r['issued'] if r['kind']=='overlapping'
                      and r['offers'][m][1]==r['truth']}
    return data


def main(path):
    data = [r for r in evaluate(path) if r['confirmed']]
    assert Counter((r['role'],r['kind']) for r in data) == {
        ('dev','single'):216, ('dev','sequential'):12, ('dev','overlapping'):56,
        ('held','single'):217, ('held','sequential'):30, ('held','overlapping'):13}
    with (HERE/'blind.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('role scope class method threshold views supported issued exact false held_back'.split())
        for role in ('dev','held'):
            rows = [r for r in data if r['role']==role]
            dates = sorted({r['tag'][:5] for r in rows})
            scopes = ['all'] + dates + (['omit-'+d for d in dates] if role=='held' else [])
            for scope in scopes:
                panel = [r for r in rows if scope in ('all',r['tag'][:5])
                         or (scope.startswith('omit-') and r['tag'][:5]!=scope[5:])]
                for kind in ('all','single','sequential','overlapping'):
                    part = [r for r in panel if kind in ('all',r['kind'])]
                    for m in METHODS:
                        support,n,k = [sum(m in r[key] for r in part)
                                       for key in ('supported','issued','right')]
                        out.writerow([role,scope,kind,m,data[0]['cuts'][m],len(part),
                                      support,n,k,n-k,len(part)-n])


if __name__ == '__main__':
    main(sys.argv[1])
