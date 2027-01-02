"""Missing catalogue partner control. Prefix search adapted from id-bandnull-pathdecoy."""
from bisect import bisect_left, bisect_right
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


def reconstruct(root):
    data = read(root/'S19A/retagged.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(root/'coda-pairs-62225543.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = dict(enumerate(data, 2))
    for r in rows.values():
        day = r['Date'].replace('מרץ','03').replace('מאי','05')
        assert datetime.strptime(day,'%d-%m-%Y').timetuple().tm_yday == int(r['Tag'][2:5])
        r['Date'] = day
    raw = defaultdict(list)
    for p in pairs:
        if p['table']=='S19A':
            a,b = int(p['line']),int(p['other_line'])
            tags = p['tag'],p['other_tag']
            assert tags==tuple(sorted(tags))==(rows[a]['Tag'],rows[b]['Tag'])
            assert rows[a]['Date']==rows[b]['Date']
            raw[tags].append((a,b))
    out = []
    for links in raw.values():
        freq = Counter(i for link in links for i in link)
        for a,b in links:
            if freq[a]!=1 or freq[b]!=1:
                continue
            out.append((a,b))
    assert len(out)==455
    return rows,out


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


def roster_key(r):
    return r['Tag'],r['REC'],r['Bout']


def issue(a,b,pool,alignments,scores):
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


def evaluate(a,b):
    key = roster_key(rows[b])
    c = Counter(queries=1)
    for k,i in [('A',a),('B',b)]:
        if not prefix[i]:
            c[k+'_short' if int(rows[i]['nClicks'])<4 else k+'_incomplete']+=1
    other = [j for j in pools[key] if j!=b and prefix[j]]
    c['few_rivals'] = int(len(other)<2)
    if not prefix[a] or not prefix[b] or len(other)<2:
        return c
    c['supported'] = 1
    pool = other+[b]
    aligned = {j:best_prefix(prefix[a],prefix[j]) for j in pool}
    scores = {j:len(next(iter(paths))) for j,paths in aligned.items()}
    c['strong'] = int(sum(scores[j]>=2 for j in other)>=2)
    intact = issue(a,b,pool,aligned,scores)
    removed = issue(a,b,other,aligned,scores)
    if intact[1] is not None and intact[1]!=b:
        assert intact==removed
    for name,(status,winner,decision) in [('intact_',intact),('removed_',removed)]:
        c[name+status] += 1
        if status=='issued':
            c[name+decision] += 1
            label = 'correct' if winner==b else 'wrong'
            c[name+'issued_'+label] += 1
            if decision=='confirmed':
                c[name+'confirmed_'+label] += 1
    for stage,i in [('issued',0),('confirmed',2)]:
        if removed[i]==stage:
            origin = 'abstain' if intact[i]!=stage else 'correct' if intact[1]==b else 'wrong'
            c[stage+'_from_'+origin]+=1
    return c


rows,links = reconstruct(Path(sys.argv[1]))
prefix = {i:times(r) for i,r in rows.items()}
pools = defaultdict(list)
for i,r in rows.items():
    pools[roster_key(r)].append(i)
records = [(rows[a]['Date'],evaluate(a,b)) for a,b in links]
output = []
for date in sorted({d for d,c in records})+['all','without_Mar31']:
    subset = [c for d,c in records if date in ('all',d) or (date=='without_Mar31' and d!=MARCH)]
    for panel in ('all','strong'):
        stats = Counter()
        for c in subset:
            if panel=='all' or c['strong']:
                stats.update(c)
        r = dict(date=date,panel=panel)
        for k in ('queries','A_short','A_incomplete','B_short','B_incomplete','few_rivals','supported','strong'):
            r[k] = stats[k]
        for name in ('intact_','removed_'):
            for k in ('weak','candidate_tie','alignment_tie','issued','issued_correct','issued_wrong',
                      'missing','veto','confirmed','confirmed_correct','confirmed_wrong'):
                r[name+k] = stats[name+k]
            assert sum(stats[name+k] for k in ('weak','candidate_tie','alignment_tie','issued'))==stats['supported']
            assert sum(stats[name+k] for k in ('missing','veto','confirmed'))==stats[name+'issued']
        for stage in ('issued','confirmed'):
            for origin in ('abstain','correct','wrong'):
                k = stage+'_from_'+origin
                r[k] = stats[k]
            assert sum(stats[stage+'_from_'+o] for o in ('abstain','correct','wrong'))==stats['removed_'+stage]
        output.append(r)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)
