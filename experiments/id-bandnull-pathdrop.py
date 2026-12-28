"""Fixed-mask sensitivity of individual #3335 timing conflicts across S19A."""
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


def reconstruct(root):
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
    for marks in tags.values():
        marks.sort()
        ts = [t for t,i in marks]
        for t,i in marks:
            if any(j != i for _,j in marks[bisect_left(ts,t-MS):bisect_right(ts,t+MS)]):
                masked.add((i,t))

    raw = defaultdict(list)
    for p in pairs:
        if p['table'] == 'S19A':
            a,b = sorted([(p['tag'],int(p['line'])),
                          (p['other_tag'],int(p['other_line']))])
            assert rows[a[1]]['Tag'] == a[0] and rows[b[1]]['Tag'] == b[0]
            assert all(rows[i][k] for _,i in (a,b) for k in ('REC','Bout','TsTo'))
            raw[a[0],b[0]].append((a[1],b[1]))
    groups = defaultdict(list)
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
                groups[day,key].append(keep)
    for a,b,n,k in [(2092,2377,34,156),(2173,2460,42,226)]:
        key = tuple((rows[i]['Tag'],rows[i]['REC'],rows[i]['Bout']) for i in (a,b))
        block = groups[MARCH,key]
        assert len(block)==n and sum(map(len,block))==k
    return groups,audit


def violation(p,q):
    return abs(p[1]-q[1]) > D('0.006')*abs(p[0]-q[0])+4*D('0.5')*MS


def test(a,b=None):
    points = a if b is None else a+b
    pairs = list(combinations(range(len(a)),2) if b is None else
                 product(range(len(a)),range(len(a),len(points))))
    edges = [{i,j} for i,j in pairs if violation(points[i],points[j])]
    # Independent form in arrival coordinates, seconds times 1000.
    arrivals = [(t-y/2,t+y/2) for t,y in points]
    check = []
    for i,j in pairs:
        da = arrivals[i][0]-arrivals[j][0]
        db = arrivals[i][1]-arrivals[j][1]
        if 1000*abs(db-da) > 3*abs(db+da)+2:
            check.append({i,j})
    assert check == edges
    if not edges:
        return 0,0
    fragile = set.intersection(*edges)
    direct = {k for k in range(len(points))
              if not any(violation(points[i],points[j]) for i,j in pairs if i != k and j != k)}
    assert fragile == direct
    return 1, int(not fragile)


def summarize(links):
    c = Counter(groups=1, links=len(links), marks=sum(map(len,links)))
    for a in links:
        bad, robust = test(a)
        c.update(internal=bad, internal_robust=robust)
    c['internal_groups'] = int(c['internal'] > 0)
    for a,b in combinations(links,2):
        bad,robust = test(a,b)
        c.update(contrasts=1, conflict=bad, robust=robust, fragile=bad-robust)
    c['groups_conflict'] = int(c['conflict'] > 0)
    c['groups_robust'] = int(c['robust'] > 0)
    c['clean_robust'] = c['robust'] if not c['internal'] else 0
    c['clean_robust_groups'] = int(c['clean_robust'] > 0)
    return c


def save(name,rows):
    with Path(__file__).with_suffix(name).open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


groups,audit = reconstruct(Path(sys.argv[1]))
assert len(audit)==5 and MARCH in audit
output = []
for minimum in (1,3):
    bydate = {day:Counter({k:0 for k in summarize([])}) for day in audit}
    for (day,key), links in groups.items():
        selected = [a for a in links if len(a) >= minimum]
        if len(selected)>=2:
            bydate[day].update(summarize(selected))
    for day in sorted(audit)+['all','without_Mar31']:
        combined = Counter({k:0 for k in summarize([])})
        for d,c in bydate.items():
            if day in (d,'all') or (day=='without_Mar31' and d!=MARCH):
                combined.update(c)
        output.append(dict(minimum=minimum,date=day,**combined))
save('.csv', output)
save('.support.csv', [dict(date=day,**audit[day]) for day in sorted(audit)])
