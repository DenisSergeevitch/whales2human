"""Reciprocal S19A choices with a separate clock per pair of held recordings."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import runpy
import sys


def sibling(name,worktree):
    local = Path(__file__).with_name(name)
    if local.exists():
        return local
    return local.resolve().parents[2]/worktree/'experiments'/name


paths = sys.argv[2:]
driver = Path(paths[0]) if paths else sibling('id-centre-pathboth.py','research-id-centre')
blind = Path(paths[1]) if len(paths)>1 else sibling('id-centre-pathblind.py','research-id-pathsupport')
m = runpy.run_path(str(driver))
ctx = m['load'](Path(sys.argv[1]),blind)
rows = ctx['rows']
methods = ('nearest','prefix','confirmed')
decisions = {}
for reverse in (False,True):
    predictions,folds = m['predict'](ctx,reverse=reverse)
    decisions[reverse] = predictions

records = []
for reverse,predictions in decisions.items():
    opposite = decisions[not reverse]
    for (i,tb),p in predictions.items():
        ta = rows[i]['Tag']
        tags = (tb,ta) if reverse else (ta,tb)
        assert tags in ctx['tags_list']
        for j in p['pool']:
            back = opposite[j,ta]
            assert i in back['pool'] and p['residual'][j]==back['residual'][i]
        results = {}
        for method in methods:
            j = p[method]
            mutual = j is not None and opposite[j,ta][method]==i
            if j is not None:
                assert j in p['pool']
            results[method] = j,mutual
        records.append(dict(direction='reverse' if reverse else 'forward',i=i,
                            target_tag=tb,pair=tags,day=rows[i]['Date'],
                            candidates=len(p['pool']),results=results))

# Independent intersection of oriented edge lists before looking up labels.
for method in methods:
    directed = []
    for reverse,table in decisions.items():
        directed.append({(p[method],i) if reverse else (i,p[method])
                         for (i,tb),p in table.items() if p[method] is not None})
    expected = directed[0] & directed[1]
    for side in ('forward','reverse'):
        found = set()
        for r in records:
            j,mutual = r['results'][method]
            if r['direction']==side and mutual:
                found.add((r['i'],j) if side=='forward' else (j,r['i']))
        assert expected==found

# Derive both directional truth sets only after reciprocal decisions are fixed.
listed,unique = ctx['catalogue']()
references = defaultdict(set)
for i,j in listed:
    references[i,rows[j]['Tag']].add(j)
    references[j,rows[i]['Tag']].add(i)
for r in records:
    i,tb = r['i'],r['target_tag']
    truth = references[i,tb]
    if not truth:
        label = 'unlisted'
    elif len(truth)==1 and len(references[next(iter(truth)),rows[i]['Tag']])==1:
        label = 'unique'
    else:
        label = 'ambiguous'
    assert (label=='unique')==any((i,j) in unique or (j,i) in unique for j in truth)
    r.update(label=label,truth=truth)


def counts(panel,direction,method,items):
    c = Counter(queries=len(items),unique=0,ambiguous=0,unlisted=0,pool=0,
                unique_reachable=0)
    for k in ('calls','agree','disagree','ambiguous_calls','unlisted_calls','listed'):
        for prefix in ('','mutual_','removed_'):
            c[prefix+k]=0
    targets = Counter()
    retained = Counter()
    for r in items:
        label = r['label']
        c[label]+=1
        c['pool']+=int(r['candidates']>0)
        if label=='unique':
            p = decisions[direction=='reverse'][r['i'],r['target_tag']]
            c['unique_reachable']+=int(bool(r['truth'] & p['pool']))
        j,mutual = r['results'][method]
        if j is None:
            continue
        targets[r['pair'],j]+=1
        if mutual:
            retained[r['pair'],j]+=1
        named = j in r['truth']
        outcome = ('agree' if named else 'disagree') if label=='unique' else label+'_calls'
        for prefix in ('','mutual_' if mutual else 'removed_'):
            c[prefix+'calls']+=1
            c[prefix+outcome]+=1
            c[prefix+'listed']+=int(named)
    for prefix,freq in (('',targets),('mutual_',retained)):
        c[prefix+'reused_targets'] = sum(n>1 for n in freq.values())
        c[prefix+'excess'] = sum(n-1 for n in freq.values())
        assert c[prefix+'calls']==sum(c[prefix+k] for k in ('agree','disagree','ambiguous_calls','unlisted_calls'))
    assert c['mutual_excess']==0
    return dict(panel=panel,direction=direction,method=method,**c,
                coverage=c['calls']/c['queries'],mutual_coverage=c['mutual_calls']/c['queries'])


dates = sorted({r['day'] for r in records},key=lambda d:d[6:]+d[3:5]+d[:2])
panels = {'all':records,'omit_March31':[r for r in records if r['day']!='31-03-2015']}
for d in dates:
    panels[d] = [r for r in records if r['day']==d]
for pair in ctx['tags_list']:
    panels['+'.join(pair)] = [r for r in records if r['pair']==pair]
out = []
for panel,subset in panels.items():
    for method in methods:
        both = []
        for direction in ('forward','reverse'):
            items = [r for r in subset if r['direction']==direction]
            rec = counts(panel,direction,method,items)
            if panel=='all':
                assert rec['unique']==455
            both.append(rec)
        for key in ('mutual_calls','mutual_agree','mutual_listed'):
            assert both[0][key]==both[1][key]
        out.extend(both)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
