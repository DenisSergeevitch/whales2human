"""Exact ordered matchings within linked April rows, then path feasibility."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys

getcontext().prec = 60
EPS = D('.001')
TAGS = ('sw091a','sw091b')
TARGET = (2678,2748)
TRI = (TARGET,(2681,2751),(2682,2752))


def read(path,digest):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest()==digest
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


data = dict(enumerate(read(sys.argv[1],'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read(sys.argv[2],'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
times = {}
streams = defaultdict(list)
for i,r in data.items():
    if r['Tag'] not in TAGS:
        continue
    assert r['Date']=='01-04-2015'
    seq = [D(r['TsTo'])]
    for k in range(1,int(r['nClicks'])):
        g = D(r.get(f'ICI{k}') or 0)
        if not g.is_finite() or g<=0:
            break
        seq.append(seq[-1]+g)
    times[i] = seq
    streams[r['Tag']].extend((t,i,k) for k,t in enumerate(seq))
bad = set()
for seq in streams.values():
    seq.sort()
    for pos,(t,i,k) in enumerate(seq):
        j = pos+1
        while j<len(seq) and seq[j][0]-t<=EPS:
            _,h,l = seq[j]
            if h!=i:
                bad.update(((i,k),(h,l)))
            j+=1

links = []
for r in pairs:
    if r['table']=='S19A' and {r['tag'],r['other_tag']}==set(TAGS):
        ids = int(r['line']),int(r['other_line'])
        links.append(ids if r['tag']==TAGS[0] else ids[::-1])
used = Counter(i for link in links for i in link)
keys = [('sw091a','sw091a003_15145','13'),('sw091b','sw091b002_13142','9')]


def candidates(link):
    a,b = link
    return {(i,j):y-x for i,x in enumerate(times[a]) for j,y in enumerate(times[b])}


def allowed(link,p):
    return all((i,k) not in bad for i,k in zip(link,p))


base = {}
for link in sorted(links):
    if any(used[i]!=1 for i in link):
        continue
    if [(data[i]['Tag'],data[i]['REC'],data[i]['Bout']) for i in link]!=keys:
        continue
    lag = candidates(link)
    close = [p for p,v in lag.items() if abs(v-lag[0,0])<=EPS]
    left,right = map(Counter,zip(*close))
    keep = tuple((i,j) for i,j in close if left[i]==right[j]==1 and allowed(link,(i,j)))
    if keep:
        base[link] = keep
assert len(base)==23 and sum(map(len,base.values()))==93


def best(link,strict):
    lag = candidates(link)
    usable = {p:v for p,v in lag.items() if allowed(link,p)}
    seeds = set((usable if strict else lag).values())
    n,m = map(lambda i:len(times[i]),link)
    maxima = {}
    for shift in seeds:
        edges = {p for p,v in usable.items() if abs(v-shift)<=EPS}

        @lru_cache(None)
        def chains(i,j):
            options = {()}
            for u,v in edges:
                if u>=i and v>=j:
                    options.update(((u,v),)+tail for tail in chains(u+1,v+1))
            length = max(map(len,options))
            return {p for p in options if len(p)==length}

        found = chains(0,0)
        # Independent prefix length dynamic program.
        d = [[0]*(m+1) for _ in range(n+1)]
        for i,j in product(range(n),range(m)):
            d[i+1][j+1] = max(d[i+1][j],d[i][j+1],d[i][j]+int((i,j) in edges))
        assert all(len(seq)==d[n][m] for seq in found)
        maxima[shift] = d[n][m],found
    length = max(v[0] for v in maxima.values())
    top = [seq for k,seq in maxima.values() if k==length]
    return len(seeds),len(top),sorted(set.union(*top))


def fmt(seq):
    return ' '.join(f'{i+1}:{j+1}' for i,j in seq)


audit = []
alternatives = {}
for mode in ('all','unmasked'):
    alternatives[mode] = {}
    for link,original in base.items():
        seeds,num,options = best(link,mode=='unmasked')
        alternatives[mode][link] = options
        changed = options!=[original]
        audit.append(dict(seeds=mode,line_a=link[0],line_b=link[1],translations=seeds,
                          top_translations=num,baseline=len(original),maximum=len(options[0]),
                          ties=len(options),baseline_optimal=int(original in options),
                          changed=int(changed),before=fmt(original) if changed else '',
                          after=' | '.join(map(fmt,options)) if changed else ''))


def write(suffix,rows):
    path = Path(__file__).with_name('id-masterpeak-pathshift'+suffix+'.csv')
    with path.open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


write('-links',audit)


def feasible(picks):
    points = {}
    for (a,b),seq in picks.items():
        points[a,b] = [((times[a][i]+times[b][j])/2,times[b][j]-times[a][i])
                       for i,j in seq]

    def conflict(u,v):
        return any(abs(y-z)>D('.006')*abs(t-s)+D('.002')
                   for (t,y),(s,z) in product(points[u],points[v]))

    internal = any(conflict(u,u) for u in picks)
    edges = [(u,v) for u,v in combinations(picks,2) if conflict(u,v)]
    triangle = all(conflict(u,v) for u,v in combinations(TRI,2))
    adj = defaultdict(set)
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    colors = {}
    two = not internal
    for start in picks:
        if start in colors:
            continue
        colors[start] = 0
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in colors:
                    colors[v] = 1-colors[u]
                    stack.append(v)
                elif colors[v]==colors[u]:
                    two = False

    # Independent exhaustive enumeration over non-isolated vertices.
    vertices = sorted(adj)
    index = {u:i for i,u in enumerate(vertices)}
    def complete(bits):
        if any(bits[index[u]]==bits[index[v]] for u,v in edges
               if max(index[u],index[v])<len(bits)):
            return False
        return len(bits)==len(vertices) or any(complete(bits+(b,)) for b in (0,1))
    possible = not internal and complete(())
    assert possible==two
    return len(edges),int(internal),int(not internal and not edges),int(two),int(triangle)


out = []
for mode,options in alternatives.items():
    for panel,links in [('triangle',TRI),('group',tuple(base))]:
        for rule in ('first','target','all'):
            choices = [options[u] if rule=='all' or (rule=='target' and u==TARGET)
                       else [base[u]] for u in links]
            results = [feasible(dict(zip(links,seq))) for seq in product(*choices)]
            edges,internal,one,two,triangle = zip(*results)
            out.append(dict(seeds=mode,panel=panel,rule=rule,links=len(links),
                            matched=sum(len(a[0]) for a in choices),variants=len(results),
                            min_edges=min(edges),max_edges=max(edges),internal=sum(internal),
                            one=sum(one),two=sum(two),triangle=sum(triangle)))
write('',out)
