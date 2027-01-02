"""Compare #3342 forced relations across collision masks. Reconstruction adapted from id-bandnull-pathdrop."""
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


def count(links):
    edges,pairs,internal,failed = graph(links)
    c = Counter(groups=1, links=len(links), marks=sum(map(len,links.values())), internal=internal,
                edges=len(edges), one=int(not edges and not internal),
                two_only=int(not failed and bool(edges)), fail=int(failed), pairs=len(pairs),
                same=0, different=0, free=0, unclassified=0)
    c.update(pairs.values())
    assert c['pairs']==sum(c[x] for x in ('same','different','free','unclassified'))
    return c,pairs


def compare(views):
    pool = set.union(*(set(v) for v in views))
    common = set.intersection(*(set(v) for v in views))
    c = Counter(union=len(pool),missing=len(pool-common),common=len(common),
                unclassified=0, feasible=0, same=0,different=0,free_all=0,variable=0,reversed=0)
    for key in common:
        kinds = {v[key] for v in views}
        if 'unclassified' in kinds:
            c['unclassified']+=1
            continue
        c['feasible']+=1
        if len(kinds)==1:
            kind = kinds.pop()
            c[kind if kind!='free' else 'free_all']+=1
        else:
            c['variable']+=1
            c['reversed']+=int({'same','different'}<=kinds)
    return c


def save(name,rows):
    with Path(__file__).with_suffix(name).open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


source = {r:reconstruct(Path(sys.argv[1]),r) for r in range(3)}
assert source[1]==source[2]
keys = sorted(source[0])
dates = sorted({d for d,key in keys})
assert len(dates)==5
triangle = [(2678,2748),(2681,2751),(2682,2752)]
april, = [k for k in keys if set(triangle)<=source[0][k].keys()]
base = source[1][april]
base_edges = graph(base)[0]
assert len(base)==23 and set(combinations(triangle,2))<=base_edges
stats,cert,comparisons = [],[],[]
views = defaultdict(dict)
for minimum,r in product((1,3),range(3)):
    perday = {d:Counter({k:0 for k in count({})[0]}) for d in dates}
    for day,key in keys:
        links = {k:v for k,v in source[r].get((day,key),{}).items() if len(v)>=minimum}
        if (day,key)==april:
            edges,pairs,_,failed = graph(links)
            intact = {e for e in base_edges if set(e)<=links.keys()}
            cert.append(dict(minimum=minimum,radius_ms=r,links=len(links),
                             **{f'vertex_{i+1}_marks':len(source[r][april].get(k,[])) for i,k in enumerate(triangle)},
                             vertices_kept=len(set(triangle)&links.keys()),
                             triangle_edges=len(set(combinations(triangle,2))&edges),
                             edges=len(edges),lost_vertex=len(base_edges-intact),
                             lost_witness=len(intact-edges),added=len(edges-base_edges),two_fail=int(failed)))
        if len(links)<2:
            continue
        c,rel = count(links)
        perday[day].update(c)
        views[minimum,r][day,key] = rel
    for label in dates+['all','without_Mar31']:
        combined = Counter({k:0 for k in count({})[0]})
        for d,c in perday.items():
            if label in ('all',d) or (label=='without_Mar31' and d!=MARCH):
                combined.update(c)
        if (minimum,r,label)==(1,1,'all'):
            assert [combined[k] for k in ('links','marks','edges','same','different','fail')]==[448,2065,28,6,16,1]
        stats.append(dict(minimum=minimum,radius_ms=r,date=label,**combined))

for minimum in (1,3,'both'):
    panels = [p for p in views if minimum in ('both',p[0])]
    for label in dates+['all','without_Mar31']:
        sums = Counter({k:0 for k in compare([{}])})
        for day,key in keys:
            if label in ('all',day) or (label=='without_Mar31' and day!=MARCH):
                sums.update(compare([views[p].get((day,key),{}) for p in panels]))
        comparisons.append(dict(minimum=minimum,date=label,**sums))
save('.csv',stats)
save('.triangle.csv',cert)
save('.common.csv',comparisons)
