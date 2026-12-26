"""Parity of order gaps conditional on measured temporal proximity."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path

source = Path(__file__).with_name('id-bandcopy-pathorder.py')
raw = source.read_bytes()
assert sha256(raw).hexdigest()=='4e8c7a07090da6bfc6e02629f2fbcbd3aec97ad722ee6fbb374a891245225316'
# Run the pinned reconstruction through link matching, before graph scoring or writing.
p = {}
exec(compile(raw.split(b'\nfor (date,_,_),values in groups.items():')[0],str(source),'exec'),p)


def overlap(a,b):
    for sign in (-1,1):
        left,right = [[t+sign*y/2 for t,y in marks] for marks in (a,b)]
        assert left==sorted(left) and right==sorted(right)
        if max(left[0],right[0])>=min(left[-1],right[-1]):
            return False
    return True


def match(v):
    start = [item[0] for item in v]
    series = [item[3] for item in v]
    gaps = {(i,j):start[j]-start[i] for i,j in combinations(range(len(v)),2)}
    over = {(i,j):overlap(series[i],series[j]) for i,j in gaps}
    selected,available = [],set()
    for flag in (True,False):
        odd,even = [[k for k in gaps if over[k]==flag and (k[1]-k[0])%2==r] for r in (1,0)]
        options = [(abs(gaps[o]-gaps[e]),o,e) for o in odd for e in even
                   if abs(gaps[o]-gaps[e])<=100]
        used = set()
        for delta,o,e in sorted(options):
            available.update((o,e))
            if o not in used and e not in used:
                selected.append((o,e))
                used.update((o,e))
    assert len({k for pair in selected for k in pair})==2*len(selected)
    kind,c = p['graph'](series)
    assert kind!='self'
    edges = {(i,j) for i,j in gaps if p['conflict'](series[i],series[j])}
    assert len(edges)==c['edges']
    for label,flag in [('combined',None),('overlap',True),('other',False)]:
        keys = [k for k in gaps if flag is None or over[k]==flag]
        rows = [(o,e) for o,e in selected if flag is None or over[o]==flag]
        n = len(rows)
        z = Counter(groups=1,matched_groups=int(n>0),matches=n,
                    sharing_link=sum(bool(set(o)&set(e)) for o,e in rows))
        for side,r in [('odd',1),('even',0)]:
            candidates = {k for k in keys if (k[1]-k[0])%2==r}
            z[side+'_pairs'] = len(candidates)
            z[side+'_edges'] = len(candidates & edges)
            z[side+'_available'] = len(candidates & available)
            z[side+'_edges_available'] = len(candidates & available & edges)
        for k,cond in [('odd_only',(True,False)),('even_only',(False,True)),
                       ('both',(True,True)),('neither',(False,False))]:
            z[k] = sum((o in edges,e in edges)==cond for o,e in rows)
        z['discordant_groups'] = int(z['odd_only']+z['even_only']>0)
        z['signed_ms'] = sum(gaps[o]-gaps[e] for o,e in rows)
        z['absolute_ms'] = sum(abs(gaps[o]-gaps[e]) for o,e in rows)
        z['difference'] = D(z['odd_only']-z['even_only'])/n if n else 0
        assert sum(z[k] for k in ('odd_only','even_only','both','neither'))==n
        assert z['absolute_ms']<=100*n
        yield label,z,c['nonbipartite'],kind


out = defaultdict(Counter)
for (date,_,_),items in p['groups'].items():
    if len(items)<2:
        continue
    for label,z,impossible,kind in match(sorted(items)):
        for view in p['views'](date):
            for subset in ['all']+([] if impossible else ['feasible'])+(['informative'] if kind=='informative' else []):
                out[view,subset,label].update(z)
assert [out['all',k,'combined']['groups'] for k in ('all','feasible','informative')]==[44,43,8]
total = out['all','all','combined']
assert total['odd_edges']+total['even_edges']==28 and total['even_edges']==3
assert total['odd_pairs']+total['even_pairs']==3815
table = []
for key,c in sorted(out.items()):
    if key[-1]=='combined':
        for k in ('matches','odd_edges','even_edges','odd_only','even_only','both','neither'):
            assert c[k]==sum(out[key[:2]+(flag,)][k] for flag in ('overlap','other'))
    row = dict(date=key[0],subset=key[1],stratum=key[2],**c)
    for k in ('signed_ms','absolute_ms','difference'):
        denominator = c['matched_groups' if k=='difference' else 'matches']
        value = row.pop(k)
        row['mean_'+k] = round(float(value)/denominator,6) if denominator else ''
    table.append(row)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=table[0],lineterminator='\n')
    w.writeheader()
    w.writerows(table)
