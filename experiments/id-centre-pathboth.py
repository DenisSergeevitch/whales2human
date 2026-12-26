"""Both-recording exclusion for #3342. Importing this module never runs a search."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys
from unittest.mock import patch


def load(inputs,driver):
    """Load pinned definitions and S19A only. Leave the catalogue unopened."""
    src = Path(driver).read_bytes()
    if sha256(src).hexdigest()!='89cba6478ff7cc98c36bac4048c3686e2adf1857992ae8cc2af3cfd3c9a5c320':
        raise ValueError('Expected original #3342 id-centre-pathblind.py')
    ctx = {}
    with patch.object(sys,'argv',[str(driver),str(inputs)]):
        exec(compile(src.split(b'\ndef search(')[0],str(driver),'exec'),ctx)
    return ctx


def votes(ctx,ta,tb):
    rows,bytag,prefix,start = (ctx[k] for k in ('rows','bytag','prefix','start'))
    return [(a,b,start[b]-start[a]) for a,b in product(bytag[ta],bytag[tb])
            if min(len(prefix[a]),len(prefix[b]))>=3 and
            all(abs(D(rows[a]['ICI'+str(k)])-D(rows[b]['ICI'+str(k)]))<=D('.002') for k in (1,2))]


def fit(ctx,votes,ar,excluded_B_recs):
    rec = ctx['rec']
    train = [(a,b,d) for a,b,d in votes if rec[a]!=ar and rec[b] not in excluded_B_recs]
    status,offset,used = ctx['calibrate'](train,ar)
    voting = {b for a,b,d in train}
    assert used<=voting and all(rec[b] not in excluded_B_recs for b in voting)
    return dict(status=status,offset=offset,used=used,voting=voting)


def choose(ctx,a,residual):
    """Residual values are absolute seconds, already restricted to the window."""
    assert all(0<=x<=1 for x in residual.values())
    nearest = winner = confirmed = None
    if residual:
        best = min(residual.values())
        tied = [b for b in residual if residual[b]==best]
        if len(tied)==1:
            nearest = tied[0]
    p = ctx['prefix']
    usable = [b for b in residual if p[b]]
    if p[a] and usable:
        paths = {b:ctx['best_prefix'](p[a],p[b]) for b in usable}
        scores = {b:len(next(iter(chains))) for b,chains in paths.items()}
        _,winner,decision = ctx['issue'](a,usable,paths,scores)
        if decision=='confirmed':
            confirmed = winner
    return dict(pool=set(residual),residual=dict(residual),nearest=nearest,prefix=winner,confirmed=confirmed)


def predict(ctx,reverse=False):
    rec,bytag,start = (ctx[k] for k in ('rec','bytag','start'))
    predictions,folds = {},{}
    for ta,tb in ctx['tags_list']:
        if reverse:
            ta,tb = tb,ta
        v = votes(ctx,ta,tb)
        for ar,br in product(sorted({rec[a] for a in bytag[ta]}),sorted({rec[b] for b in bytag[tb]})):
            folds[ta,tb,ar,br] = fit(ctx,v,ar,{br})
        for a in bytag[ta]:
            residual = {}
            for b in bytag[tb]:
                d = folds[ta,tb,rec[a],rec[b]]['offset']
                if d is not None:
                    e = abs(start[b]-start[a]-d)
                    if e<=1:
                        residual[b] = e
            predictions[a,tb] = choose(ctx,a,residual)
    return predictions,folds


def run(inputs,driver):
    ctx = load(inputs,driver)
    predictions,folds = predict(ctx)
    listed,unique = ctx['catalogue']()
    return dict(rows=ctx['rows'],predictions=predictions,folds=folds,listed=listed,unique=unique)


def summarize(data):
    rows = data['rows']
    rec = {i:r['REC'] for i,r in rows.items()}
    targets = defaultdict(set)
    for a,b in data['listed']:
        targets[a,rows[b]['Tag']].add(b)
    windows = defaultdict(dict)
    for (ta,tb,ar,br),fold in data['folds'].items():
        windows[ta,tb,ar][br] = fold

    records = []
    for (a,tb),pred in data['predictions'].items():
        ta = rows[a]['Tag']
        key = ta,tb,rec[a]
        fits = windows[key]
        target = targets[a,tb]
        label = 'unique' if any((a,b) in data['unique'] for b in target) else 'ambiguous' if target else 'unlisted'
        pool = pred['pool']
        delivery = {rec[b] for b in pool}
        calibrated = {br for br,f in fits.items() if f['offset'] is not None}
        assert delivery<=calibrated
        c = Counter(queries=1,any_fit=int(bool(calibrated)),target_fit=int(any(rec[b] in calibrated for b in target)),
                    window=int(bool(pool)),singleton=int(len(pool)==1),multi_rec=int(len(delivery)>1),
                    target_found=int(bool(pool & target)))
        for method in ('nearest','prefix','confirmed'):
            b = pred[method]
            if b is not None:
                c[method]+=1
                if target:
                    c[method+('_agree' if b in target else '_disagree')]+=1
        for scope,active in [('any',fits),('rival',delivery)]:
            for field in ('voting','used'):
                indices = {b for br in active for b in fits[br][field]}
                recordings = {rec[b] for b in indices}
                for name,subset in [('target',target),('candidate',pool)]:
                    # No recording can vote in its own fold. Any overlap is indirect.
                    c[f'{name}_{scope}_{field}_line'] = int(bool(indices & subset))
                    c[f'{name}_{scope}_{field}_rec'] = int(any(rec[b] in recordings for b in subset))
        records.append((rows[a]['Date'],ta+'-'+tb,label,key,c))
    assert len(records)==977
    fields = ['queries','any_fit','target_fit','window','singleton','multi_rec','target_found']
    fields += [method+s for method in ('nearest','prefix','confirmed') for s in ('','_agree','_disagree')]
    fields += [f'{name}_{scope}_{field}_{unit}' for name in ('target','candidate')
               for scope in ('any','rival') for field in ('voting','used') for unit in ('line','rec')]
    scopes = sorted({r[0] for r in records})+sorted({r[1] for r in records})+['all','without_Mar31']
    for scope in scopes:
        for label in ('all','unique','ambiguous','unlisted'):
            stats = Counter()
            keys = set()
            for day,tags,kind,key,c in records:
                if label in ('all',kind) and (scope in ('all',day,tags) or (scope=='without_Mar31' and day!='31-03-2015')):
                    keys.add(key)
                    stats.update(c)
            if not keys:
                continue
            counts = Counter(f['status'] for key in keys for f in windows[key].values())
            yield dict(scope=scope,label=label,folds=sum(counts.values()),
                       **{k:counts[k] for k in ('calibrated','few','tied','no_vote')},
                       **{k:stats[k] for k in fields})


if __name__=='__main__':
    output = list(summarize(run(*sys.argv[1:])))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
