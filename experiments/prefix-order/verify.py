"""Check independent tables, compute clock challenges and absolute shuffle losses."""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as a
import guards
import screen as s


def read(path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def crosscheck(out, other):
    ids = [r for r in read(other/'private_ids.csv') if r['kind']=='timed']
    kept = [v['key'] for v in read(out/'private_inventory.csv') if v['status']=='kept']
    assert sorted(kept) == sorted(r['key'] for r in ids)
    for panel in ('expanded','strict'):
        these = [(r['previous'], r['target']) for r in read(out/f'private_{panel}_pairs.csv')]
        alt = [(v['previous'], v['key']) for v in ids if v['previous']
               and (panel == 'expanded' or v['supported'] == '1')]
        assert sorted(these) == sorted(alt)
    comparisons = 0
    for path in [*sorted(out.glob('private_*_personal.csv')), *sorted(out.glob('private_*_pooled.csv'))]:
        ours = {r['target']:r for r in read(path)}
        theirs = read(other/path.name)
        assert len(ours)==len(theirs)>0
        for row in theirs:
            for k,v in row.items():
                result = ours[row['target']][k]
                if k in a.MODELS or k.startswith('conditional_'):
                    if v:
                        assert abs(float(v)-float(result)) < 1e-12, (k,v,result)
                        comparisons += 1
                    else:
                        assert result == ''
                else:
                    assert v==result, (row['target'],k,v,result)
    print('Independent IDs, edge sets, support, errors and', comparisons, 'losses agree')


def shuffled(runs, prior, labels):
    priors, blocks, _ = a.arrange(runs, prior)
    edges = a.events(blocks, [[m.kind for m in r] for r in blocks])
    for pooled in (False,True):
        samples = defaultdict(list)
        size, stream = a.vary(edges, blocks, 'types')
        for draw in stream:
            for rec in a.summaries(a.score(draw, priors, labels, pooled, True)):
                if rec['sample'] == 'all':
                    samples[rec['date']].append(rec)
        for r in a.summaries(a.score(edges, priors, labels, pooled, True)):
            if r['sample'] != 'all':
                continue
            vals = samples[r['date']]
            assert size == len(vals) == 36
            result = dict(method='pooled' if pooled else 'personal', date=r['date'], n=r['n'], orders=size)
            for key in ('A','B','AB','GP','MP'):
                result[key] = r[key]
                result['shuffled_'+key] = fmean(v[key] for v in vals)
                result['min_'+key] = min(v[key] for v in vals)
                result['max_'+key] = max(v[key] for v in vals)
            yield result


def split(runs, keys):
    out = []
    for r in runs:
        for i,m in enumerate(r):
            if i==0 or m.key in keys:
                out.append([])
            out[-1].append(m)
    return out


def exercises(root, out, other):
    crosscheck(out, other)
    panels, prior, labels, _ = a.cohort.build(root, out)
    runs = panels['expanded']
    s.write(out/'shuffle_dates.csv', shuffled(runs, prior, labels))
    # Recover historical days after contested identities and noise were removed.
    old = {int(i['key']) for i in read(other/'private_ids.csv') if i['kind']=='early'}
    days = defaultdict(set)
    for r in s.read(root, 'old.csv'):
        if int(r['codaNUM2018']) in old:
            days[r['IDN']].add(r['Date'])
    multiple = {w:c for w,c in prior.items() if len(days[w])>1}
    test = list(guards.table(root, out, True))
    questionable = {r['target'] for r in test if r['possible']}
    both = {r['target'] for r in test if not r['view_both'] or r['possible']}
    results = []
    for label, fragments, history in [('main',runs,prior), ('repeat_dates',runs,multiple),
            ('exclude_possible',split(runs,questionable),prior), ('dual_view',split(runs,both),prior)]:
        p, blocks, _ = a.arrange(fragments, history)
        edges = a.events(blocks, [[m.kind for m in r] for r in blocks])
        for shared in (False, True):
            rows = a.score(edges,p,labels,shared,True)
            v = dict(test=label, method='pooled' if shared else 'personal',
                     n=len(rows), edges=len(edges), dates=len({r['date'] for r in rows}),
                     wearers=len({r['wearer'] for r in rows}),
                     turns=sum((r[1].day,r[1].who) in p for r in blocks),
                     changes=sum(r['switch'] for r in rows),
                     informed_changes=sum(r['switch'] and r['donors']>0 for r in rows),
                     distinct_position=sum(r['different'] for r in rows),
                     **a.contrasts(rows))
            results.append(v)
    s.write(out/'checks.csv',results)
    s.write(out/'historical.csv', (dict(wearer=name, prior=c.total(), dates=len(days[w]),
                   first=min(days[w],key=lambda v: a.cohort.datetime.strptime(v,'%d/%m/%Y')),
                   last=max(days[w],key=lambda v: a.cohort.datetime.strptime(v,'%d/%m/%Y')),
                   n113=c['1+1+3'], n7i=c['7i']) for w,name in sorted({(r[0].who,r[0].name)
                   for r in runs if r[0].who in prior}) for c in [prior[w]]))
    # Refit after withholding a whole timed date even from the past.
    # Original target-only deletions are preserved in influence.csv.
    sensitivity = []
    for day in sorted({r[0].day for r in runs}):
        p, blocks, _ = a.arrange([r for r in runs if r[0].day != day],prior)
        e = a.events(blocks,[[m.kind for m in r] for r in blocks])
        for pooled in (False, True):
            sample = a.score(e,p,labels,pooled,True)
            sensitivity.append(dict(excluded=day, method='pooled' if pooled else 'personal',
                                n=len(sample), changes=sum(r['switch'] for r in sample),
                                informed=sum(r['switch'] and r['donors']>0 for r in sample),
                                **a.contrasts(sample)))
    s.write(out/'refit.csv',sensitivity)
    # Check equality of the full vectors, even for categories never chosen.
    p, blocks, _ = a.arrange(runs,prior)
    events = a.events(blocks,[[m.kind for m in r] for r in blocks])
    for left, target, x, y, band, pos in events:
        if (target.day,target.who) not in p:
            continue
        earlier = [(old, new, gap, order) for _,m,old,new,gap,order in events
                   if m.who==target.who and m.day<target.day]
        assert all(old==x for old, *_ in earlier)
        assert len({order for old,new,gap,order in earlier if gap==band})<=1
    special, = [r for r in read(out/'private_extended_personal.csv') if r['switch']=='1']
    assert special['target']=='6958' and float(special['conditional_A'])==4
    assert results[0]['n']==23 and results[0]['informed_changes']==results[0]['distinct_position']==0
    print('Key counterexample and recomputed guards passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Re-enable assertions')
    exercises(*map(Path,sys.argv[1:]))
