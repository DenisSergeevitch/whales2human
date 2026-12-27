"""Equal daily issue counts for time-only and suffix-confirmed retrieval."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
helpers = Path(sys.argv[2]) if len(sys.argv)>2 else here


def load(stem,digest):
    path = helpers/f'id-centre-path{stem}.py'
    assert sha256(path.read_bytes()).hexdigest()==digest
    return path


early = load('early','454f97e878b134981fe41088579aa9c75735df0038a0d3cd7b813126d8a2cdbd')
blind = load('blind','89cba6478ff7cc98c36bac4048c3686e2adf1857992ae8cc2af3cfd3c9a5c320')
pair = load('both','f3545f4f4e94cb29c578615e47481cde7d143c41c287031cf9a210b7205b56d8')
module = runpy.run_path(str(early))
both = runpy.run_path(str(pair))
ctx = both['load'](Path(sys.argv[1]),blind)
train,test,trimmed = module['split'](ctx)
pred,folds = module['predict'](ctx,both,train,test)
rows = ctx['rows']
daily = defaultdict(set)
options = {}
errors = {}
for q,r in pred.items():
    i,tb = q
    assert i in test[rows[i]['Tag']]
    assert r['pool']<=test[tb]
    daily[rows[i]['Date']].add(q)
    if r['pool']:
        errors[q] = min(r['residual'].values())
        options[q] = sorted(b for b,v in r['residual'].items() if v==errors[q])
        assert r['nearest']==(options[q][0] if len(options[q])==1 else None)
    if r['confirmed'] is not None:
        assert r['confirmed'] in r['pool']


def choose(keys):
    # No catalogue argument. Keep entire tie blocks for later marginal bounds.
    quota = sum(pred[q]['confirmed'] is not None for q in keys)
    rank = sorted((errors[q],q,options[q][0]) for q in keys if q in errors)
    assert quota<=len(rank)
    selected = {q:b for _,q,b in rank[:quota]}
    if not quota:
        return selected,set(),set(),0
    edge = rank[quota-1][0]
    fixed = {q for v,q,b in rank if v<edge}
    boundary = {q for v,q,b in rank if v==edge}
    return selected,fixed,boundary,quota-len(fixed)


panels = {}
for day,keys in daily.items():
    multi = {q for q in keys if len(pred[q]['pool'])>=2}
    policy = choose(keys)
    panels[day,'all'] = keys,policy
    panels[day,'multi_slice'] = multi,policy
    panels[day,'multi_quota'] = multi,choose(multi)

listed,unique = ctx['catalogue']()
targets = defaultdict(set)
for i,j in listed:
    targets[i,rows[j]['Tag']].add(j)


def label(q):
    if any((q[0],j) in unique for j in targets[q]):
        return 'unique'
    return 'ambiguous' if targets[q] else 'unlisted'


def outcome(q,b):
    if label(q)!='unique':
        return label(q)
    return 'agree' if b in targets[q] else 'disagree'


def bounds(keys,fixed,boundary,k,category):
    # Outside-slice calls still consume places in the original daily quota.
    def indicators(q):
        return [int(q in keys and (category=='calls' or outcome(q,b)==category
                                    or (category=='unknown' and label(q)!='unique')))
                for b in options[q]]
    low = sum(min(indicators(q)) for q in fixed)
    high = sum(max(indicators(q)) for q in fixed)
    low += sum(sorted(min(indicators(q)) for q in boundary)[:k])
    high += sum(sorted((max(indicators(q)) for q in boundary),reverse=True)[:k])
    return low,high


totals = defaultdict(Counter)
for (day,panel),(keys,(selected,fixed,boundary,k)) in panels.items():
    time = {q:b for q,b in selected.items() if q in keys}
    confirm = {q:pred[q]['confirmed'] for q in keys if pred[q]['confirmed'] is not None}
    if panel!='multi_slice':
        assert len(time)==len(confirm)
    common = time.keys() & confirm.keys()
    c = Counter(n=len(keys),window=sum(q in options for q in keys),
                singleton=sum(len(pred[q]['pool'])==1 for q in keys),
                multiple=sum(len(pred[q]['pool'])>=2 for q in keys),
                candidate_ties=sum(len(options.get(q,[]))>1 for q in keys),
                issued_candidate_ties=sum(len(options[q])>1 for q in time),
                split_boundary=int(0<k<len(boundary)),boundary_slots=k,boundary_size=len(boundary),
                shared=len(common),changed=sum(time[q]!=confirm[q] for q in common),
                time_only=len(time)-len(common),confirm_only=len(confirm)-len(common))
    for status in ('unique','ambiguous','unlisted'):
        c[status] = sum(label(q)==status for q in keys)
    c['outside'] = sum(label(q)=='unique' and not (targets[q]&pred[q]['pool']) for q in keys)
    for name,picks in [('time',time),('confirm',confirm)]:
        c[name+'_calls'] = len(picks)
        for status in ('agree','disagree','ambiguous','unlisted'):
            c[name+'_'+status] = sum(outcome(q,b)==status for q,b in picks.items())
        c[name+'_unknown'] = c[name+'_ambiguous']+c[name+'_unlisted']
        assert c[name+'_calls']==sum(c[name+'_'+z] for z in ('agree','disagree','unknown'))
    for z in ('agree','disagree','unknown','calls'):
        lo,hi = bounds(keys,fixed,boundary,k,z)
        assert lo<=c['time_'+z]<=hi
        c[z+'_min'],c[z+'_max'] = lo,hi
    for scope in [day,'all']+(['without_Mar31'] if day!='31-03-2015' else []):
        totals[scope,panel].update(c)

with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    fields = list(c)
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['scope','panel',*fields])
    for key,v in sorted(totals.items()):
        w.writerow([*key,*[v[k] for k in fields]])
