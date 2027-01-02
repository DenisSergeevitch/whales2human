"""Balanced order tests on the #3335 timing graph. Only aggregate outputs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import sys

getcontext().prec = 60
root = Path(sys.argv[1])


def read(path,digest):
    raw = (root/path).read_bytes()
    assert sha256(raw).hexdigest()==digest
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def stamps(r):
    times = [D(r['TsTo'])*1000]
    assert times[0].is_finite()
    for j in range(1,int(D(r['nClicks']))):
        value = D(r.get('ICI'+str(j)) or 'NaN')
        if not value.is_finite() or value<=0:
            break
        times.append(times[-1]+value*1000)
    return times


def balanced(n,edges):
    adj = [set() for _ in range(n)]
    for i,j in edges:
        adj[i].add(j)
        adj[j].add(i)
    colors = {}
    counts = Counter({0:1})
    possible = True
    for v in range(n):
        if v in colors:
            continue
        colors[v] = 0
        stack = [v]
        sides = [0,0]
        while stack:
            i = stack.pop()
            sides[colors[i]] += 1
            for j in adj[i]:
                if j not in colors:
                    colors[j] = 1-colors[i]
                    stack.append(j)
                elif colors[j]==colors[i]:
                    possible = False
        ways = Counter()
        for k,w in counts.items():
            for a in sides:
                ways[k+a] += w
        counts = ways
    h = (n+1)//2
    valid = counts[h] if possible else 0
    total = comb(n,h)
    expected = Fraction(len(edges)*(comb(h,2)+comb(n-h,2)),comb(n,2))
    if n<=14:
        trials = []
        for v in combinations(range(n),h):
            a = set(v)
            trials.append(sum((i in a)==(j in a) for i,j in edges))
        assert valid==trials.count(0) and sum(trials)==expected*total
    # Independent check: enumerate colors only at edge endpoints, then fill isolates.
    vertices = sorted(set(i for pair in edges for i in pair))
    assert len(vertices)<=22
    check = 0
    for size in range(min(h,len(vertices))+1):
        for chosen in combinations(vertices,size):
            a = set(chosen)
            if all((i in a)!=(j in a) for i,j in edges):
                check += comb(n-len(vertices),h-size)
    assert valid==check
    return Fraction(valid,total),expected,possible


def conflict(a,b):
    return any(abs(y-z)>D('.006')*abs(t-u)+2 for t,y in a for u,z in b)


def graph(series):
    n = len(series)
    edges = [(i,j) for i,j in combinations(range(n),2) if conflict(series[i],series[j])]
    invalid = sum(conflict(v,v) for v in series)
    if invalid:
        return 'self',Counter(groups=1,links=n,self_links=invalid)
    p,e,possible = balanced(n,edges)
    kind = ('empty' if not edges else 'impossible' if not p else
            'certain' if p==1 else 'informative')
    a = sum(i%2==j%2 for i,j in edges)
    b = sum((i//2)%2==(j//2)%2 for i,j in edges)
    assert (a!=0 or p>0) and (p!=1 or a==0)
    return kind,Counter(groups=1,links=n,edges=len(edges),pairs=comb(n,2),
                        nonbipartite=int(not possible),adjacent=n-1,two_back=n-2,
                        adjacent_bad=sum(j-i==1 for i,j in edges),
                        two_back_bad=sum(j-i==2 for i,j in edges),
                        abab_conflicts=a,aabb_conflicts=b,expected_conflicts=e,
                        abab_fit=int(not a),aabb_fit=int(not b),one_fit=int(not edges),
                        expected_fit=p)


rows = dict(enumerate(read('S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read('coda-pairs-62225543.csv','61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
times = {i:stamps(r) for i,r in rows.items()}
clock = defaultdict(list)
for i,r in rows.items():
    clock[r['Tag']].extend((t,i) for t in times[i])
for events in clock.values():
    events.sort()


def clear(i,t):
    e = clock[rows[i]['Tag']]
    l,h = bisect_left(e,(t-1,0)),bisect_right(e,(t+1,maxline))
    return all(k==i for _,k in e[l:h])


def match(i,j):
    a,b = times[i],times[j]
    candidates = [(u,v) for u in a for v in b if abs((u-a[0])-(v-b[0]))<=1]
    aa,bb = Counter(u for u,v in candidates),Counter(v for u,v in candidates)
    return [((u+v)/2,v-u) for u,v in candidates
            if aa[u]==bb[v]==1 and clear(i,u) and clear(j,v)]


maxline = max(rows)
links = defaultdict(list)
for pair in pairs:
    if pair['table']!='S19A':
        continue
    a,b = sorted([(pair['tag'],int(pair['line'])),(pair['other_tag'],int(pair['other_line']))])
    assert a[0]<b[0] and rows[a[1]]['Tag']==a[0] and rows[b[1]]['Tag']==b[0]
    links[a[0],b[0]].append((a[1],b[1]))


def day(i):
    return rows[i]['Date'].replace('מרץ','03').replace('מאי','05')


def views(date):
    yield date
    yield 'all'
    if date!='31-03-2015':
        yield 'omit_March31'


def key(i):
    return tuple(rows[i][f] for f in ('Tag','REC','Bout'))


coverage = defaultdict(Counter)
results = defaultdict(Counter)
groups = defaultdict(list)
for tagpair,items in links.items():
    used = Counter(i for v in items for i in v)
    assert all(all(key(i)) for i in used)
    for i,count in used.items():
        for panel in views(day(i)):
            coverage[panel].update(endpoints=1,repeated_endpoints=int(count>1))
    for i,j in items:
        date = day(i)
        assert date==day(j)
        unique = used[i]==used[j]==1
        marks = match(i,j) if unique else []
        if unique:
            groups[date,key(i),key(j)]
        if marks:
            groups[date,key(i),key(j)].append(((times[i][0]+times[j][0])/2,i,j,marks))
        for panel in views(date):
            coverage[panel].update(raw=1,unique=int(unique),retained=int(bool(marks)),
                                   short=int(0<len(marks)<3),matches=len(marks))
for (date,_,_),values in groups.items():
    for panel in views(date):
        coverage[panel].update(groups=1,zero=int(not values),single=int(len(values)==1),
                               eligible=int(len(values)>=2))
    if len(values)<2:
        continue
    kind,c = graph([v[-1] for v in sorted(values)])
    for anchor,expected in [(2092,(34,156,1)),(2173,(42,226,4))]:
        if any(v[1]==anchor for v in values):
            assert (len(values),sum(len(v[-1]) for v in values),c['edges'])==expected
    for panel in views(date):
        coverage[panel].update(tested_links=len(values),tested_marks=sum(len(v[-1]) for v in values))
        results[panel,kind].update(c)
        if kind!='self':
            results[panel,'all_valid'].update(c)


def save(suffix,fields,table):
    cols = list(dict.fromkeys(k for row in table.values() for k in row))
    with Path(__file__).with_name('id-bandcopy-pathorder'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(fields+cols)
        for key,row in sorted(table.items()):
            writer.writerow([*key,*[row.get(k,'') for k in cols]])


assert '31-03-2015' in coverage
for panel,row in coverage.items():
    assert row['eligible']==sum(results[panel,k]['groups'] for k in ('self','all_valid'))
    assert row['tested_links']+row['single']==row['retained']
    for k in ('empty','certain','impossible','informative','self'):
        results[panel,k].setdefault('groups',0)
    results[panel,'self'].setdefault('self_links',0)
    for kind in ('all_valid','informative'):
        a = results[panel,kind]
        if a['groups']:
            a['expected_fit_decimal'] = round(float(a['expected_fit']),6)
save('-support',['date'],{(k,):r for k,r in coverage.items()})
save('',['date','category'],results)
