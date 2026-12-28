"""Free-offset within-link audit. Fixed roster and graph adapted from id-centre-pathmask."""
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
    return groups, {i:[u for u in vals if (i,u) not in masked] for i,vals in seq.items()}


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
        groups, clean = reconstruct(root,radius)
        if radius == 1:
            primary, arrivals = groups, clean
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
    return selected, primary, arrivals


def maxima(x,y):
    # Enumerate increasing chains, pruning only impossible lag ranges and
    # branches too short even if every remaining arrival could be used.
    best = set()
    length = 0

    def search(i,j,path,lo,hi):
        nonlocal best,length
        if len(path)>length:
            length = len(path)
            best.clear()
        if len(path)==length:
            best.add(path)
        if len(path)+min(len(x)-i,len(y)-j)<length:
            return
        for a,b in product(range(i,len(x)),range(j,len(y))):
            lag = y[b]-x[a]
            low,high = (min(lo,lag),max(hi,lag)) if path else (lag,lag)
            if high-low<=2*MS:
                search(a+1,b+1,path+(((x[a]+y[b])/2,lag),),low,high)
    search(0,0,(),None,None)

    # Every feasible pairing has a smallest observed lag. Check all such
    # windows by a longest ordered matching dynamic program.
    bound = 0
    for low in {v-u for u,v in product(x,y)}:
        last = [0]*(len(y)+1)
        for u in x:
            row = [0]
            for j,v in enumerate(y):
                row.append(max(row[-1],last[j+1],last[j]+int(low<=v-u<=low+2*MS)))
            last = row
        bound = max(bound,last[-1])
    assert bound==length and all(len(p)==bound for p in best)
    # Verify the full tie set by directly choosing two ordered subsequences.
    check = set()
    for a,b in product(combinations(x,bound),combinations(y,bound)):
        lags = [v-u for u,v in zip(a,b)]
        if max(lags)-min(lags)<=2*MS:
            check.add(tuple(((u+v)/2,v-u) for u,v in zip(a,b)))
    assert check==best
    return best


def main(root):
    selected,primary,arrivals = select(root)
    out = []
    for group,a,b in selected:
        record = dict(date=group[0], left='-'.join(map(str,a)),right='-'.join(map(str,b)))
        choices = []
        for label,k in [('left',a),('right',b)]:
            x,y = (arrivals[i] for i in k)
            original = tuple(primary[group][k])
            alternatives = maxima(x,y)
            assert len(next(iter(alternatives)))>=len(original)>=3
            info = dict(clean_A=len(x),clean_B=len(y),original=len(original),
                        best=len(next(iter(alternatives))),maxima=len(alternatives),
                        includes_original=int(original in alternatives),
                        first_changed=sum(p[0]!=original[0] for p in alternatives))
            record.update({label+'_'+key:v for key,v in info.items()})
            choices.append(alternatives)
        assert any(violation(p,q) for p,q in product(primary[group][a],primary[group][b]))
        invalid = compatible = conflicts = 0
        for one,two in product(*choices):
            if any(violation(p,q) for path in (one,two) for p,q in combinations(path,2)):
                invalid += 1
            elif any(violation(p,q) for p,q in product(one,two)):
                conflicts += 1
            else:
                compatible += 1
        out.append(dict(**record,invalid=invalid,compatible=compatible,conflicting=conflicts,
                        unavoidable=int(compatible==0 and conflicts>0)))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
