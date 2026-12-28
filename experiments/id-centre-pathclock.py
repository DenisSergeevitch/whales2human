"""Individual sensitivity budgets. Selection adapted from id-bandnull-pathalts."""
from fractions import Fraction as F
from math import inf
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


def times(r):
    t = D(r['TsTo'])
    if not t.is_finite():
        return []
    out = [t]
    for j in range(1, int(r['nClicks'])):
        gap = D(r.get('ICI'+str(j)) or 'NaN')
        if not gap.is_finite() or gap <= 0:
            break
        out.append(out[-1]+gap)
    return out


def reconstruct(root, radius):
    data = read(root/'S19A/retagged.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(root/'coda-pairs-62225543.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = dict(enumerate(data, 2))
    for r in rows.values():
        day = r['Date'].replace('מרץ','03').replace('מאי','05')
        assert datetime.strptime(day,'%d-%m-%Y').timetuple().tm_yday == int(r['Tag'][2:5])
        r['Date'] = day
    seq = {i:times(r) for i,r in rows.items()}
    tags = defaultdict(list)
    for i, marks in seq.items():
        tags[rows[i]['Tag']].extend((t,i) for t in marks)
    masked = set()
    for marks in (tags.values() if radius else []):
        marks.sort()
        ts = [t for t,i in marks]
        for t,i in marks:
            if any(j != i for _,j in marks[bisect_left(ts,t-radius*MS):bisect_right(ts,t+radius*MS)]):
                masked.add((i,t))

    raw = defaultdict(list)
    for p in pairs:
        if p['table'] == 'S19A':
            a,b = sorted([(p['tag'],int(p['line'])),
                          (p['other_tag'],int(p['other_line']))])
            assert rows[a[1]]['Tag'] == a[0] and rows[b[1]]['Tag'] == b[0]
            assert all(rows[i][k] for _,i in (a,b) for k in ('REC','Bout','TsTo'))
            raw[a[0],b[0]].append((a[1],b[1]))
    groups = defaultdict(dict)
    audit = defaultdict(Counter)
    for links in raw.values():
        day = rows[links[0][0]]['Date']
        assert all(rows[a]['Date']==day for a,b in links)
        audit[day].update(tag_pairs=1, duplicate_links=len(links)-len(set(links)))
        freq = Counter(i for link in links for i in link)
        audit[day].update(repeated_endpoints=sum(count>1 for count in freq.values()))
        for a,b in links:
            day = rows[a]['Date']
            assert day == rows[b]['Date']
            c = audit[day]
            c['raw'] += 1
            if freq[a] != 1 or freq[b] != 1:
                continue
            c['unique'] += 1
            x,y = seq[a],seq[b]
            candidates = [(u,v) for u,v in product(x,y) if abs((u-x[0])-(v-y[0])) <= MS]
            left = Counter(u for u,v in candidates)
            right = Counter(v for u,v in candidates)
            matched = [(u,v) for u,v in candidates if left[u] == right[v] == 1]
            keep = [((u+v)/2,v-u) for u,v in matched if (a,u) not in masked and (b,v) not in masked]
            c.update(matched=len(matched), retained=len(keep), nonempty=int(bool(keep)), short=int(0<len(keep)<3))
            if keep:
                key = tuple((rows[i]['Tag'],rows[i]['REC'],rows[i]['Bout']) for i in (a,b))
                groups[day,key][a,b] = keep
    assert sum(c['unique'] for c in audit.values()) == 455
    return groups


def violation(p,q):
    return abs(p[1]-q[1]) > D('0.006')*abs(p[0]-q[0])+4*D('0.5')*MS


def graph(links):
    neighbors = {v:set() for v in links}
    internal = sum(any(violation(p,q) for p,q in combinations(seq,2)) for seq in links.values())
    edges = set()
    for u,v in combinations(sorted(links),2):
        if any(violation(p,q) for p,q in product(links[u],links[v])):
            neighbors[u].add(v)
            neighbors[v].add(u)
            edges.add((u,v))
    color, root = {}, {}
    failed = bool(internal)
    for start in links:
        if start in color:
            continue
        root[start],color[start] = start,0
        stack = [start]
        while stack:
            u = stack.pop()
            for v in neighbors[u]:
                if v not in color:
                    root[v],color[v] = start,1-color[u]
                    stack.append(v)
                elif color[v]==color[u]:
                    failed = True
    pairs = {}
    for u,v in combinations(sorted(links),2):
        pairs[u,v] = ('unclassified' if failed else 'free' if root[u]!=root[v]
                      else 'different' if color[u]!=color[v] else 'same')
    # Check every reported parity by independently testing both constraints.
    # A parity union-find on two copies propagates each edge to opposite copies.
    parent = {(u,i):(u,i) for u in links for i in (0,1)}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for u,v in edges:
        for i in (0,1):
            parent[find((u,i))] = find((v,1-i))
    contradiction = any(find((u,0))==find((u,1)) for u in links)
    assert failed == bool(internal or contradiction)
    for (u,v),kind in pairs.items():
        check = ('unclassified' if failed else 'same' if find((u,0))==find((v,0))
                 else 'different' if find((u,0))==find((v,1)) else 'free')
        assert check==kind
    return edges,pairs,internal,failed


def select(root):
    views = []
    for radius in range(3):
        groups = reconstruct(root,radius)
        if radius == 1:
            primary = groups
        for minimum in (1,3):
            forced = set()
            for group, links in groups.items():
                retained = {k:v for k,v in links.items() if len(v)>=minimum}
                if len(retained)<2:
                    continue
                _,rel,_,_ = graph(retained)
                forced.update((group,a,b) for (a,b),kind in rel.items() if kind=='different')
            views.append(forced)
    selected = sorted(set.intersection(*views))
    assert len(selected)==6 and sum(g[0]!=MARCH for g,a,b in selected)==3
    return selected, primary



SETTINGS = {'primary':(6,F(1,2)), 'error_double':(6,1),
            'rate_double':(12,F(1,2)), 'both_double':(12,1)}


def thresholds(points):
    # Seconds on the midpoint axis, milliseconds on the lag axis.
    diffs = [(abs(t-u),abs(y-z)) for (t,y),(u,z) in combinations(points,2)]
    error = max(max(0,y-6*t)/F(4) for t,y in diffs)
    rate = max(max(0,y-2)/t if t else (inf if y>2 else 0) for t,y in diffs)
    if rate>2000:
        rate = inf
    if rate != inf:
        assert all(y <= rate*t+2 for t,y in diffs)
        assert not rate or any(y == rate*t+2 for t,y in diffs)
    assert all(y <= 6*t+4*error for t,y in diffs)
    assert not error or any(y == 6*t+4*error for t,y in diffs)
    return error, rate


def conflicts(points, rate, delta):
    # Check via the cone envelope at every observed midpoint.
    return any(min(z+2*delta+rate*abs(t-u) for u,z in points) < y-2*delta
               for t,y in points)


def assess(group,a,b,links):
    points = [(F(t),1000*F(y)) for t,y in links[a]+links[b]]
    trials = [points] + [points[:i]+points[i+1:] for i in range(len(points))]
    budgets = [thresholds(v) for v in trials]
    result = dict(date=group[0], left='-'.join(map(str,a)),right='-'.join(map(str,b)),
                  left_matches=len(links[a]),right_matches=len(links[b]))
    for j,key in enumerate(('error_ms','rate_ms_s')):
        result[key] = float(budgets[0][j])
        result[key+'_drop_min'] = float(min(c[j] for c in budgets[1:]))
        result[key+'_drop_max'] = float(max(c[j] for c in budgets[1:]))
    for label,(rate,delta) in SETTINGS.items():
        failures = [conflicts(v,rate,delta) for v in trials]
        for failed,(e,r) in zip(failures,budgets):
            if rate==6:
                assert failed == (e>delta)
            if delta==F(1,2):
                assert failed == (r>rate)
        assert failures[0] or not any(failures)
        result[label] = int(failures[0])
        result[label+'_drop_all'] = int(all(failures[1:]))
        result[label+'_rescuing_deletions'] = sum(not f and failures[0] for f in failures[1:])
    assert result['primary']==1
    return result


def write(suffix, rows):
    with Path(__file__).with_suffix(suffix).open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


selected, primary = select(Path(sys.argv[1]))
rows = [assess(group,a,b,primary[group]) for group,a,b in selected]
write('.csv',rows)
totals = []
for day in sorted({d for d,key in primary})+['all','without_Mar31']:
    subset = [r for r in rows if day in ('all',r['date']) or (day=='without_Mar31' and r['date']!=MARCH)]
    fields = [k+s for k in SETTINGS for s in ('','_drop_all')]
    totals.append(dict(date=day,comparisons=len(subset),**{k:sum(r[k] for r in subset) for k in fields}))
write('.dates.csv',totals)
