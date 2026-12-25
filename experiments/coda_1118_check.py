"""T-1118. Independent exact mean via hypergeometric counts for the first type."""
import csv
import datetime
import hashlib
import itertools
import math
import statistics
import sys
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest()!='67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71':
    raise ValueError('Wrong source')
with source.open() as f:
    lines = csv.reader(f)
    next(lines)
    data = []
    for r in lines:
        if r[4]=='4' and r[26] not in ('NA','') and min(map(float,r[6:9]))>0:
            d = datetime.datetime.strptime(r[18],'%m/%d/%Y').date()
            data.append((d,r[3],r[26],r[0],r[1],int(r[22])))

scores = [defaultdict(list),defaultdict(list)]
for (d,place,dialect,group),items in itertools.groupby(sorted(data),key=lambda t:t[:4]):
    files = defaultdict(Counter)
    for *_,rec,t in items:
        files[rec][t]+=1
    if len(files)<2:
        continue
    earlier = defaultdict(list)
    for day,l,v,_,_,name in data:
        if day.year<d.year and l==place and v==dialect:
            earlier[day].append(name)
    library = set(itertools.chain.from_iterable(earlier.values()))
    rank = {t:sum(F(v.count(t),len(v)) for v in earlier.values()) for t in library}
    top = sorted(library,key=lambda t:(-rank[t],t))[:2]
    if len(top)<2 or any(sum(t in v for v in earlier.values())<2 for t in top):
        continue
    a,b = top
    pool = sum(files.values(),Counter())
    if not (pool[a] and pool[b]):
        continue
    N,A,B = pool.total(),pool[a],pool[b]
    for counts in files.values():
        m = counts.total()
        ways = sum(math.comb(A,j)*(math.comb(N-A,m-j)-math.comb(N-A-B,m-j))
                   for j in range(1,min(A,m)+1))
        result = int(a in counts and b in counts),F(ways,math.comb(N,m)),m
        scores[0][d].append(result)
        if 3<=m<=10:
            scores[1][d].append(result)

for label,results in zip(('main','matched'),scores):
    mu = [statistics.mean(statistics.mean(z[i] for z in day) for day in results.values())
          for i in (0,1)]
    print(label,'rows',sum(z[2] for day in results.values() for z in day),
          'files',sum(map(len,results.values())),'dates',len(results),'years',len({d.year for d in results}),
          'means',*(f'{float(x):.9f}' for x in mu))
