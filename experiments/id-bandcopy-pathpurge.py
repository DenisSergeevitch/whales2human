"""Common clock after removal of all recordings supplying initial candidates."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import runpy
import sys

here = Path(__file__).resolve().parent
fallback = here.parents[1]/'research-id-centre'/'experiments'


def find(name,digest):
    source = next(p/name for p in (here,fallback) if (p/name).exists())
    assert sha256(source.read_bytes()).hexdigest()==digest
    return source


driver = find('id-centre-pathblind.py','89cba6478ff7cc98c36bac4048c3686e2adf1857992ae8cc2af3cfd3c9a5c320')
module = find('id-centre-pathboth.py','f3545f4f4e94cb29c578615e47481cde7d143c41c287031cf9a210b7205b56d8')
m = runpy.run_path(str(module))
ctx = m['load'](Path(sys.argv[1]),driver)
rec,start,rows = (ctx[k] for k in ('rec','start','rows'))
original,folds = m['predict'](ctx)
assert len(original)==977
rerun = {}
choices = ('nearest','prefix','confirmed')
for ta,tb in ctx['tags_list']:
    votes = m['votes'](ctx,ta,tb)
    cache = {}
    for a in ctx['bytag'][ta]:
        before = original[a,tb]
        pool = before['pool']
        exclude = frozenset(rec[b] for b in pool)
        key = rec[a],exclude
        if key not in cache:
            f = m['fit'](ctx,votes,rec[a],set(exclude))
            keep = [(i,j,t) for i,j,t in votes if rec[i]!=rec[a] and rec[j] not in exclude]
            assert {j for i,j,t in keep}==f['voting']
            assert ctx['calibrate'](keep,rec[a])==(f['status'],f['offset'],f['used'])
            cache[key] = f
        f = cache[key]
        offset = f['offset']
        vr = {rec[b] for b in f['voting']}
        ur = {rec[b] for b in f['used']}
        assert not vr & exclude and ur<=vr
        residual = {}
        if offset is not None:
            for b in ctx['bytag'][tb]:
                diff = abs(start[b]-start[a]-offset)
                if diff<=1:
                    residual[b]=diff
        raw = set(residual)
        rawrec = {rec[b] for b in raw}
        leak = bool(rawrec & vr)
        assert not leak or rawrec-exclude
        final = set() if leak else raw
        chosen = m['choose'](ctx,a,{} if leak else residual)
        c = Counter(n=1,initial=int(bool(pool)),initial_multi_REC=int(len(exclude)>1),
                    excluded_REC=len(exclude),rescanned=int(bool(raw)),window=int(bool(final)),
                    new_REC=int(bool(rawrec-exclude)),any_vote_line=int(bool(raw & f['voting'])),
                    winning_REC=int(bool(rawrec & ur)),winning_line=int(bool(raw & f['used'])),
                    leaked=int(leak),initial_lines=len(pool),final_lines=len(final),
                    changed=int(final!=pool),lost_lines=len(pool-final),added_lines=len(final-pool))
        for reason in ('calibrated','few','tied','no_vote'):
            c[reason] = int(f['status']==reason)
        if len(exclude)==1:
            assert f==folds[ta,tb,rec[a],next(iter(exclude))]
            assert all(residual[b]==before['residual'][b] for b in pool)
        c['initial_multi_line'] = int(len(pool)>1)
        c['rescan_unexcluded'] = int(offset is not None and not exclude)
        c['rescan_other_lines'] = sum(rec[b] not in exclude for b in ctx['bytag'][tb]) if offset is not None else 0
        rivalvotes = set().union(*(folds[ta,tb,rec[a],r]['voting'] for r in exclude))
        allvotes = set().union(*(v['voting'] for (u,vtag,ar,br),v in folds.items()
                                 if u==ta and vtag==tb and ar==rec[a]))
        c['initial_any_fold_overlap'] = int(bool(exclude & {rec[b] for b in allvotes}))
        c['initial_issuing_fold_overlap'] = int(bool(exclude & {rec[b] for b in rivalvotes}))
        rerun[a,tb] = c,final,chosen,vr,f['voting']

listed,unique = ctx['catalogue']()
targets = defaultdict(set)
for i,j in listed:
    targets[i,rows[j]['Tag']].add(j)
totals = defaultdict(Counter)
for (a,tb),(c,final,after,vr,voting) in rerun.items():
    before = original[a,tb]
    ref = targets[a,tb]
    day = rows[a]['Date']
    label = ('unique' if any((a,b) in unique for b in ref) else 'ambiguous' if ref else 'unlisted')
    c['target_voted_line'] = int(bool(ref & voting))
    c['target_voted_REC'] = int(bool({rec[b] for b in ref} & vr))
    c['target_initial'] = int(bool(ref & before['pool']))
    c['target_final'] = int(bool(ref & final))
    for k in choices:
        u,v = before[k],after[k]
        assert v is None or v in final
        c[k+'_initial'] = int(u is not None)
        c[k+'_final'] = int(v is not None)
        c[k+'_withdrawn'] = int(u is not None and v is None)
        c[k+'_new'] = int(u is None and v is not None)
        c[k+'_switched'] = int(None not in (u,v) and u!=v)
        if label=='unique':
            for stage,b in [('initial',u),('final',v)]:
                c[k+'_'+stage+'_agree'] = int(b in ref)
                c[k+'_'+stage+'_other'] = int(b is not None and b not in ref)
    for panel in [day,'all',rows[a]['Tag']+'-'+tb]+(['without_Mar31'] if day!=ctx['MARCH'] else []):
        for status in (label,'all'):
            totals[panel,status].update(c)

columns = list(dict.fromkeys(k for c in totals.values() for k in c))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['scope','status',*columns])
    for (panel,status),c in sorted(totals.items()):
        assert c['final_lines']==c['initial_lines']+c['added_lines']-c['lost_lines']
        assert c['n']==sum(c[k] for k in ('calibrated','few','tied','no_vote'))
        for k in choices:
            assert c[k+'_final']==c[k+'_initial']+c[k+'_new']-c[k+'_withdrawn']
        w.writerow([panel,status,*['' if (status!='unique' and k.endswith(('_agree','_other')))
                                  or (status=='unlisted' and k.startswith('target_')) else c[k]
                                  for k in columns]])
