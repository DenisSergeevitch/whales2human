"""Fixed gallery contrasts and conservative same-channel cut exclusion."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean


def source(name):
    return (Path(__file__).parent/name).read_bytes()


def table(name,digest):
    raw = source('who-clicks/'+name+'.csv.gz')
    assert sha256(raw).hexdigest()==digest
    return csv.DictReader(gzip.decompress(raw).decode().splitlines())


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-paired-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


v = dict(enumerate(table('voices','eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'),2))
def key(r):
    return int(r['time']),r['site'],Decimal(r['way'])


freq = Counter(map(key,v.values()))
times = defaultdict(dict)
for suffix,digest in [('A','bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1'),
                      ('B','821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33')]:
    for r in table('decisive-'+suffix,digest):
        t,site,bearing = key(r)
        if freq[key(r)]!=1:
            continue
        channel = r['hydrophone']
        assert channel not in times[key(r)]
        times[key(r)][channel] = sorted((t-30)*10000+int(Decimal(x)*10) for x in r['clicks'].split())


def complete(i):
    r = v[i]
    peaks = times[key(r)]
    return (freq[key(r)]==1 and len(peaks)==int(r['channels']) and
            len(peaks.get(r['site']+'1',[]))==int(r['clicks']) and all(peaks.values()))


def conflict(i,j):
    if i==j:
        return True
    if int(v[i]['time'])//600!=int(v[j]['time'])//600:
        return False
    a,b = times[key(v[i])],times[key(v[j])]
    for k in a.keys() & b.keys():
        p = 0
        for x in a[k]:
            while p<len(b[k]) and b[k][p]<x-161:
                p += 1
            if p<len(b[k]) and b[k][p]<=x+161:
                return True
    return False


cases = defaultdict(list)
for r in csv.DictReader(source('id-bandcopy-next-choices.csv').decode().splitlines()):
    if r['status']!='unresolved':
        cases[r['site'],int(r['minute'])].append(r)
galleries = []
members = {}
for (site,t),x in sorted(cases.items()):
    present = [r for r in x if r['status']=='present']
    outside = [r for r in x if r['status'].startswith('outside')]
    if not present or not outside:
        continue
    refs = [int(x[0][k]) for k in ('first','second')]
    queries = [int(r['query']) for r in x]
    assert all(int(v[i]['time'])==t for i in refs)
    assert all(int(v[i]['time'])==t+60 for i in queries)
    assert t//600==(t+60)//600
    assert len({(r['first'],r['second']) for r in x})==1
    ids = refs+queries
    members[site,t] = ids
    missing = sum(not complete(i) for i in ids)
    if missing:
        screen = 'incomplete'
    elif any(conflict(i,j) for i,j in product(refs,queries)):
        screen = 'reference_query'
    elif any(conflict(i,j) for i,j in combinations(ids,2)):
        screen = 'internal'
    else:
        screen = 'pass'
    hits = 0
    for r in present:
        if r['action'] not in ('hold','tie'):
            d = abs(Decimal(v[int(r['action'])]['way'])-Decimal(v[int(r['query'])]['way']))
            hits += min(d,360-d)<=2
    galleries.append(dict(evening=x[0]['evening'],site=site,minute=t,screen=screen,
                          missing_refs=sum(not complete(i) for i in refs),
                          missing_queries=sum(not complete(i) for i in queries),
                          present=len(present),accepted=sum(r['action']!='hold' for r in present),
                          hits=hits,outside=len(outside),false=sum(r['action']!='hold' for r in outside)))
assert len(galleries)==34
eligible = [r for r in galleries if r['screen']=='pass']
for a,b in combinations(eligible,2):
    if any(conflict(i,j) for i,j in product(members[a['site'],a['minute']],members[b['site'],b['minute']])):
        a['screen'] = b['screen'] = 'cross_gallery'


def score(r):
    p,h,f = Fraction(r['accepted'],r['present']),Fraction(r['hits'],r['present']),Fraction(r['false'],r['outside'])
    return p,h,f,p-f


def summary(panel,x,mode,day):
    nights = sorted({r['evening'] for r in x})
    def balanced(i):
        return float(mean(mean(score(r)[i] for r in x if r['evening']==d) for d in nights))
    return dict(panel=panel,mode=mode,evening=day,nights=len(nights),galleries=len(x),
                blocks=len({r['minute'] for r in x}),files=len({r['minute']//600 for r in x}),
                **{k:sum(r[k] for r in x) for k in ('present','accepted','hits','outside','false')},
                **{k:balanced(i) for i,k in enumerate(('accept_rate','recovery','outside_rate','gap'))})


totals = []
for panel in ('all','pass'):
    x = [r for r in galleries if panel=='all' or r['screen']=='pass']
    if not x:
        continue
    totals.append(summary(panel,x,'all',''))
    for d in sorted({r['evening'] for r in x}):
        for mode in ('evening','omit'):
            sub = [r for r in x if (r['evening']==d)==(mode=='evening')]
            if sub:
                totals.append(summary(panel,sub,mode,d))
print(Counter(r['screen'] for r in galleries))
write('galleries',galleries)
write('results',totals)

# Post-score checks of declared channels and the two-pointer overlap test.
delays = dict(enumerate(table('delays','c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5'),2))
within = Counter()
gaps = []
for r in galleries:
    if r['screen']=='incomplete':
        continue
    ids = members[r['site'],r['minute']]
    for i in ids:
        channels = {h for h in ('A1','A2','A3','C','B1','B2','B3') if delays[i][h]}
        assert set(times[key(v[i])])==channels
    for i,j in combinations(ids,2):
        a,b = times[key(v[i])],times[key(v[j])]
        d = min((abs(x-y) for k in a.keys() & b.keys() for x in a[k] for y in b[k]),default=float('inf'))
        assert (d<=161)==conflict(i,j)
        if i in ids[:2] and j in ids[2:]:
            gaps.append(d)
        elif d<=161:
            within['references' if j in ids[:2] else 'queries'] += 1
print('minimum reference-query gap (ms)',min(gaps)/10,'within conflicts',within)
