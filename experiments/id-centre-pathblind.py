"""Prefix-vote clock, excluding the query recording. Prefix and suffix checks adapted from id-centre-pathabsent."""
from statistics import median
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import csv
import sys

getcontext().prec = 60
MS = D('0.001')
MARCH = '31-03-2015'


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input {path}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def times(r, held_out=2):
    n = int(r['nClicks'])-held_out
    if n<2:
        return ()
    out = [D(0)]
    for j in range(1,n):
        gap = D(r.get('ICI'+str(j)) or 'NaN')
        if not gap.is_finite() or gap<=0:
            return ()
        out.append(out[-1]+gap)
    return tuple(out)


def best_prefix(x,y):
    # Every feasible pairing has a minimum observed lag. In each window
    # find all longest chains ending at each compatible index pair.
    lags = [(i,j,v-u) for i,u in enumerate(x) for j,v in enumerate(y)]
    best = {()}
    for low in {lag for i,j,lag in lags}:
        endings = {}
        for i,j,lag in lags:
            if not low<=lag<=low+2*MS:
                continue
            options = {()}
            for (p,q),chains in endings.items():
                if p<i and q<j:
                    options.update(chains)
            length = max(map(len,options))
            extensions = {chain+((i,j),) for chain in options if len(chain)==length}
            endings[i,j] = extensions
            if length+1>len(next(iter(best))):
                best.clear()
            if not best or length+1==len(next(iter(best))):
                best.update(extensions)
    return best


def issue(a,pool,alignments,scores):
    top = max(scores[j] for j in pool)
    winners = [j for j in pool if scores[j]==top]
    if top<2:
        return 'weak',None,None
    if len(winners)>1:
        return 'candidate_tie',None,None
    winner, = winners
    if len(alignments[winner])>1:
        return 'alignment_tie',None,None
    path, = alignments[winner]
    lags = [prefix[winner][j]-prefix[a][i] for i,j in path]
    lag = (min(lags)+max(lags))/2
    x,y = times(rows[a],0),times(rows[winner],0)
    if not x or not y:
        return 'issued',winner,'missing'
    assert x[:-2]==prefix[a] and y[:-2]==prefix[winner]
    passed = all(abs(y[i]-x[i]-lag)<=MS for i in (-2,-1))
    return 'issued',winner,'confirmed' if passed else 'veto'


def catalogue():
    pairs = read(root/'coda-pairs-62225543.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    listed = defaultdict(list)
    for p in pairs:
        if p['table']=='S19A':
            a,b = int(p['line']),int(p['other_line'])
            tags = p['tag'],p['other_tag']
            assert tags==(rows[a]['Tag'],rows[b]['Tag'])
            listed[tags].append((a,b))
    assert set(listed)==set(tags_list)
    unique = set()
    for links in listed.values():
        freq = Counter(k for link in links for k in link)
        unique.update((a,b) for a,b in links if freq[a]==freq[b]==1)
    all_links = set().union(*listed.values())
    assert len(all_links)==461 and len(unique)==455
    return all_links,unique


root = Path(sys.argv[1])
rows = dict(enumerate(read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
bytag = defaultdict(list)
for i,r in rows.items():
    bytag[r['Tag']].append(i)
    r['Date'] = r['Date'].replace('מרץ','03').replace('מאי','05')
    assert datetime.strptime(r['Date'],'%d-%m-%Y').timetuple().tm_yday==int(r['Tag'][2:5])
prefix = {i:times(r) for i,r in rows.items()}
tags_list = list(combinations(('sw078a','sw078b','sw078c'),2))+[(t+'a',t+'b') for t in ('sw090','sw091','sw119','sw133')]
start = {i:D(r['TsTo']) for i,r in rows.items()}
rec = {i:r['REC'] for i,r in rows.items()}
assert all(start[i].is_finite() and rec[i] for tags in tags_list for tag in tags for i in bytag[tag])


def calibrate(votes,held):
    bins = defaultdict(list)
    for a,b,d in votes:
        if rec[a]!=held:
            bins[round(d)].append((a,b,d))
    if not bins:
        return 'no_vote',None,set()
    mx = max(map(len,bins.values()))
    modes = [v for v in bins.values() if len(v)==mx]
    if len(modes)!=1:
        return 'tied',None,set()
    win, = modes
    used = {b for a,b,d in win}
    if mx<3 or len(used)<3 or len({a for a,b,d in win})<3:
        return 'few',None,set()
    assert all(rec[a]!=held for a,b,d in win)
    return 'calibrated',median(d for a,b,d in win),used


def search(a,tb,fold):
    status,d,used = fold
    pool,nearest,winner,confirmed = [],None,None,None
    if d is not None:
        residual = {b:abs(start[b]-start[a]-d) for b in bytag[tb]}
        pool = [b for b,e in residual.items() if e<=1]
        if pool:
            best = min(residual.values())
            choices = [b for b in pool if residual[b]==best]
            nearest = choices[0] if len(choices)==1 else None
        usable = [b for b in pool if prefix[b]]
        if prefix[a] and usable:
            paths = {b:best_prefix(prefix[a],prefix[b]) for b in usable}
            scores = {b:len(next(iter(chains))) for b,chains in paths.items()}
            _,winner,decision = issue(a,usable,paths,scores)
            if decision=='confirmed':
                confirmed = winner
    return status,used,set(pool),nearest,winner,confirmed


def predict():
    results = {}
    for ta,tb in tags_list:
        votes = [(a,b,start[b]-start[a]) for a,b in product(bytag[ta],bytag[tb])
                 if min(len(prefix[a]),len(prefix[b]))>=3 and
                 all(abs(D(rows[a]['ICI'+str(k)])-D(rows[b]['ICI'+str(k)]))<=2*MS for k in (1,2))]
        folds = {cal:calibrate(votes,cal) for cal in set(rec[a] for a in bytag[ta])}
        for a in bytag[ta]:
            voting = {j for i,j,d in votes if rec[i]!=rec[a]}
            results[a,tb] = (*search(a,tb,folds[rec[a]]),voting)
    return results


def evaluate(predictions):
    listed,unique = catalogue()
    targets = defaultdict(set)
    for a,b in listed:
        targets[a,rows[b]['Tag']].add(b)
    records = []
    for (a,tb),(status,used,pool,nearest,winner,confirmed,voting) in predictions.items():
        truth = targets[a,tb]
        label = 'unique' if any((a,b) in unique for b in truth) else 'ambiguous' if truth else 'unlisted'
        c = Counter(queries=1)
        c[status]+=1
        used_rec = {rec[b] for b in used}
        assert used<=voting
        for side,indices in [('candidate',pool),('target',truth)]:
            c[side+'_line'] = int(bool(indices & used))
            c[side+'_rec'] = int(any(rec[b] in used_rec for b in indices))
            if status=='calibrated':
                c[side+'_allvote_line'] = int(bool(indices & voting))
                c[side+'_allvote_rec'] = int(any(rec[b] in {rec[i] for i in voting} for b in indices))
        c['target_used'] = int(bool(pool & truth))
        c['window'] = int(bool(pool))
        c['singleton'] = int(len(pool)==1)
        for k,b in [('nearest',nearest),('prefix',winner),('confirmed',confirmed)]:
            if b is not None:
                c[k]+=1
                c[k+'_agree' if b in truth else k+'_other']+=1
                c[k+'_line']+=int(b in used)
                c[k+'_rec']+=int(rec[b] in used_rec)
        records.append((rows[a]['Date'],rows[a]['Tag']+'-'+tb,label,rec[a],c))
    return records


records = evaluate(predict())
assert len(records)==977
fields = 'queries no_vote tied few calibrated window singleton target_used candidate_line candidate_rec target_line target_rec'.split()
fields += [s+'_allvote_'+k for s in ('candidate','target') for k in ('line','rec')]
fields += [k+s for k in ('nearest','prefix','confirmed') for s in ('','_agree','_other','_line','_rec')]
out = []
scopes = sorted({d for d,t,l,r,c in records})+sorted({t for d,t,l,r,c in records})+['all','without_Mar31']
for scope in scopes:
    for label in ('unique','ambiguous','unlisted','all'):
        subset = [(t,r,c) for d,t,l,r,c in records if label in ('all',l) and
                  (scope in (d,t,'all') or (scope=='without_Mar31' and d!=MARCH))]
        for exclude in ('none','candidate_line','target_line','either_line','candidate_rec','target_rec','either_rec','either_allvote_rec'):
            totals = Counter()
            folds = {}
            for t,r,c in subset:
                if exclude!='none':
                    keys = [exclude.replace('either',s) for s in ('candidate','target')]
                    if not c['calibrated'] or any(c[k] for k in keys):
                        continue
                totals.update(c)
                folds[t,r]=c['calibrated']
            if totals['queries']:
                out.append(dict(scope=scope,label=label,exclude=exclude,folds=len(folds),
                                fit_folds=sum(folds.values()),**{k:totals[k] for k in fields}))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
