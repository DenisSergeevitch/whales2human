"""Fixed train rosters under two alternatives to ordinary block scoring."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import runpy
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'split-timing'))
import anchor
import phase

VARIANTS = ('strict','translation')
RULES = ('top','threshold','reciprocal')


def graph():
    check = runpy.run_path(str(HERE/'split-timing'/'check.py'))
    adj = defaultdict(dict)
    trains = anchor.sample(HERE/'who-clicks')
    for a,b in anchor.paired(trains):
        x,y = a.clicks,b.clicks
        gap = abs(a.voice-b.voice)
        if gap>=100 or x is None or y is None or not anchor.exposed(x,y):
            continue
        c, centers = phase.counts(x,y)
        ordinary = phase.rank(c)
        strict, reason = phase.strict(c,centers)
        u,v = phase.translation(x,y), phase.translation(y,x)
        linear = None if u is None or v is None else (u+v)/2
        left,right = x.tolist(), y.tolist()
        assert check['circle'](left,right,100000)[:2] == (ordinary,strict)
        assert (check['translation'](left,right),check['translation'](right,left)) == (u,v)
        item = dict(ordinary=ordinary,strict=strict,reason=reason,translation=linear,ipi=-gap)
        adj[a.line][b.line] = adj[b.line][a.line] = item
    by_id = {t.line:t for t in trains}
    for i,opts in adj.items():
        for j,r in opts.items():
            if i<j:
                for lab in ('original','skip'):
                    r[lab] = anchor.label(by_id[i],by_id[j],skip=lab=='skip')
    return adj,by_id


def complete(opts, method):
    return all(r[method] is not None for r in opts.values())


def decide(adj, method):
    chosen = {}
    for i,opts in adj.items():
        if complete(opts,method):
            best = max(v[method] for v in opts.values())
            ids = [j for j,v in opts.items() if v[method]==best]
            if len(ids)==1:
                chosen[i] = ids[0]
    out = {}
    for i,j in chosen.items():
        out[i,'top'] = j
        if adj[i][j][method] >= Fraction(9,10):
            out[i,'threshold'] = j
            if chosen.get(j)==i:
                out[i,'reciprocal'] = j
    return out


def credit(ids, adj, info, lab, method):
    groups = defaultdict(list)
    for i in ids:
        plus,minus = [[r[method] for r in adj[i].values() if r[lab]==s] for s in '+-']
        groups[info[i].night,info[i].site].append(mean(
            Fraction(int(a>b)+int(a>=b),2) for a in plus for b in minus))
    nights = defaultdict(list)
    for (night,_),values in groups.items():
        nights[night].append(mean(values))
    return {d:mean(v) for d,v in nights.items()}


def outcomes(ids, adj, info, lab, rule, ordinary, variant):
    base = {i:ordinary[i,rule] for i in ids if (i,rule) in ordinary}
    curr = {i:variant[i,rule] for i in ids if (i,rule) in variant}
    labels = Counter(adj[i][j][lab] for i,j in curr.items())
    return dict(n=len(ids), nights=len({info[i].night for i in ids}), issued=len(curr),
                flags=len({tuple(sorted(x)) for x in curr.items()}),
                issue_nights=len({info[i].night for i in curr}),
                plus=labels['+'], minus=labels['-'], unresolved=labels['?'], few=labels['few'],
                holds=len(ids)-len(curr), lost=len(base.keys()-curr.keys()),
                gained=len(curr.keys()-base.keys()),
                switched=sum(curr[i]!=base[i] for i in curr.keys() & base.keys()))


def evaluate(adj, info):
    focal = {i for i in adj if len(adj[i])>=2}
    ordinary = decide(adj,'ordinary')
    results, ranking = [], []
    for method in VARIANTS:
        variant = decide(adj, method)
        good = {i for i,r in adj.items() if complete(r,method)}
        common = focal & good
        reverse = {i for i in common if set(adj[i])<=good}
        for lab in ('original','skip'):
            mixed = {i for i in focal if {'+','-'} <= {r[lab] for r in adj[i].values()}}
            for rule in RULES:
                paired = reverse if rule=='reciprocal' else common
                for panel,ids in [('full',focal),('paired',paired)]:
                    for mask,keep in [('all',ids),('mixed',ids & mixed)]:
                        for label,chosen in [('ordinary',ordinary),(method,variant)]:
                            results.append(dict(control=method, labels=lab, rule=rule, panel=panel,
                                                subset=mask, score=label,
                                                **outcomes(keep,adj,info,lab,rule,ordinary,chosen)))
            ids = common & mixed
            credits = {k:credit(ids,adj,info,lab,k) for k in ('ordinary',method,'ipi')}
            days = sorted(credits[method])
            for omit in ['none', *days]:
                kept = [d for d in days if d!=omit]
                row = dict(control=method,labels=lab,omit=omit,nights=len(kept),
                           mixed=sum(info[i].night!=omit for i in ids))
                for k,scores in credits.items():
                    name = 'variant' if k==method else k
                    row[name] = f'{float(mean(scores[d] for d in kept)):.9f}' if kept else ''
                ranking.append(row)
    return results,ranking


if __name__ == '__main__':
    adj, info = graph()
    edges = [r for i,v in adj.items() for j,r in v.items() if i<j]
    print('Edges',len(edges),Counter(r['reason'] for r in edges),
          'translation missing',sum(r['translation'] is None for r in edges))
    for suffix,data in zip(('choices','ranking'),evaluate(adj,info)):
        with (HERE/f'id-splitmask-{suffix}.csv').open('w',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
