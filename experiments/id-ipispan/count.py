"""Recount component spans without using parent traversal or repair code."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path
from runpy import run_path

OLD = Path(__file__).resolve().parents[1]/'recheck-company-identity-conflicts'


def prepare():
    a = run_path(str(OLD/'analyze.py'))
    stored = json.loads((OLD/'summary.json').read_text())
    groups = sorted(set(a['GROUPS'])-{'2022'})
    a['load'](['2022'])
    raw,cases,_ = a['load'](groups)
    manifest = a['git']('show',a['BASE']+':experiments/faster-side.sha256').decode()
    expected = {p:h for h,p in map(str.split,manifest.splitlines())}
    assert len(expected)==22 and expected==stored['inputs']==a['hashes']
    ids = dict(enumerate(sorted(raw),1))
    disputed = set().union(*cases)
    assert disputed=={ids[i] for i in stored['flagged']}
    near = {ids[i] for i in stored['nearest_disputed']}
    assert near==a['nearest'](cases)
    best = {ids[i] for i in stored['15']['best']}
    assert best<=disputed
    fixed = raw-disputed
    graphs = dict(fixed=fixed,raw=raw,nearest=fixed|near,consistent=fixed|best)
    assert list(map(len,graphs.values()))==[365,407,386,386]
    peak = {}
    for g in groups:
        for r in a['rows'](f'who/{g}-peaks.csv'):
            k = g,r['recording'],r['whale']
            x = a['peaks'][k]
            if x is not None:
                values = {Decimal(v.split('/')[0]) for v in r['peaks'].split()
                          if float(v.split('/')[0])==x}
                peak[k], = values
    return groups,graphs,peak


def recount(groups,edges,peak):
    parent = {}
    def root(k):
        parent.setdefault(k,k)
        while parent[k]!=k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    for x,y in sorted(edges):
        assert x[0]==y[0]
        parent[root(x)] = root(y)
    sizes = Counter(root(x) for x,y in edges)
    values = defaultdict(list)
    for k in parent:
        values[root(k)].append(peak[k])
    counts = {g:Counter() for g in groups}
    for k,v in values.items():
        c = counts[k[0]]
        c['components'] += 1
        c['edges'] += sizes[k]
        span = max(v)-min(v)
        for t in (100,200):
            if span*1000>=t:
                c[t,'bad'] += 1
                c[t,'edges'] += sizes[k]
                c[t,'equal'] += int(span*1000==t)
    return counts


if __name__ == '__main__':
    groups,graphs,peak = prepare()
    print('graph group components edges violating_components affected_edges boundary_components at 100 then 200 microseconds')
    columns = ['components','edges']+[(t,k) for t in (100,200) for k in ('bad','edges','equal')]
    for name,e in graphs.items():
        counts = recount(groups,e,peak)
        all_counts = sum(counts.values(),Counter())
        assert all_counts['edges']==len(e)
        for label,c in [*counts.items(),('pooled',all_counts)]:
            print(name,label,*(c[k] for k in columns))
        for op in (min,max):
            print(name,'omit_'+op.__name__,*(op(all_counts[k]-c[k] for c in counts.values()) for k in columns))
