"""T-1122. Independent rank replay with exact medians and pair weights."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from datetime import date
from statistics import median
from itertools import combinations,product
import csv
import sys


p = Path(sys.argv[1])
screen = '--no-screen' not in sys.argv[2:]
if sha256(p.read_bytes()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
    raise ValueError(p)
units = defaultdict(set)
books = defaultdict(lambda:defaultdict(list))
seen = defaultdict(list)
with p.open(encoding='utf-8-sig') as f:
    handle = csv.reader(f)
    next(handle)
    for r in handle:
        if int(r[0])>4930:
            break
        d = date(*reversed(list(map(int,r[1].replace('-','/').split('/')))))
        if not 2005<=d.year<=2012 or not all(r[13:16]) or r[13].endswith('NOISE'):
            continue
        gaps = [Fraction(v) for v in r[4:3+int(r[2])]]
        prior = seen[d,len(gaps)]
        if min(gaps)<=0:
            continue
        if screen and any(all(abs(a-b)*500<1 for a,b in zip(gaps,z)) for z in prior):
            continue
        prior.append(gaps)
        units[r[14]].add(r[15])
        books[r[15],r[13],d.year<2010][d].append(sum(gaps))
if not screen:
    print('unfiltered rows',sum(len(rows) for days in books.values() for rows in days.values()))
for panel in ('main','first'):
    votes = defaultdict(dict)
    for (u,t,early),days in books.items():
        if len(days)>=2:
            votes[u,early][t] = median([part[0] if panel=='first' else median(part) for part in days.values()])
    counts = defaultdict(list)
    types = set()
    for names in units.values():
        for u,v in combinations(sorted(names),2):
            def order(early):
                a,b = votes[u,early],votes[v,early]
                return {t:1 if a[t]<b[t] else 0 if a[t]>b[t] else .5 for t in a.keys()&b.keys()}
            source,target = order(True),order(False)
            for a,b in product(source,target):
                other = source.keys()-{a,b}
                if a==b or not other:
                    continue
                types.add(b)
                total = sum(source[t] for t in other)
                control = 1 if 2*total>len(other) else (0 if 2*total<len(other) else .5)
                counts[u,v].append([.5 if target[b]==.5 else x if target[b] else 1-x
                                    for x in (source[a],.5,control)])
    vals = [sum(row[j]/len(rows)/len(counts) for rows in counts.values() for row in rows) for j in range(3)]
    print(panel,'comparisons',sum(map(len,counts.values())),'pairs',len(counts),
          'units',len({u for pair in counts for u in pair}),'targets',len(types),
          'means',*(f'{v:.9f}' for v in vals))
