"""Directly enumerate duration assignments and changes of weekly representative."""
from collections import defaultdict, Counter
from datetime import date
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path

here = Path(__file__).resolve().parent
pins = {line.split()[1]:line.split()[0] for line in (here/"inputs.sha256").read_text().splitlines()}


def lines(season,label):
    key = f"experiments/slow-listeners/{season}-{label}.csv"
    data = (here.parents[1]/key).read_bytes().replace(b"\r\n",b"\n")
    if sha256(data).hexdigest()!=pins[key]:
        raise ValueError(key)
    return [s.split(",") for s in data.decode().splitlines()[1:]]


weeks = defaultdict(list)
for season in (2022,2023,2024):
    recordings = {r[0]:100*int(r[1]) for r in lines(season,"recordings")}
    by_file = defaultdict(list)
    for name,start,end,_,_,_,angle,*_ in lines(season,"bouts"):
        by_file[name].append((int(start.replace(".","")),int(end.replace(".","")),
                              int(angle.replace(".",""))))
    for name,group in by_file.items():
        if len(group)!=2:
            continue
        (a,b,u),(c,d,v) = sorted(group)
        if not (150 < (u-v)%3600 < 3450 and a>=1000 and c-a>800):
            continue
        x,y = b-a,d-c
        if max(d,c+x)+1000>recordings[name]:
            continue
        actual,swap = abs(c-b),abs(c-a-y)
        if actual==swap:
            continue
        stamp = name.split(".")[1]
        day = date(int(stamp[:4]),int(stamp[4:6]),int(stamp[6:8]))
        monday = date.fromordinal(day.toordinal()-day.weekday())
        weeks[monday].append((stamp,name,season,c-a,x,y,actual,swap))


@lru_cache(None)
def options(n,short,prefer):
    # Index the short-preferred files first. Enumerate every set of short-first files.
    ways = Counter()
    for chosen in combinations(range(n),short):
        k = sum(i<prefer for i in chosen)
        ways[n-short-prefer+2*k,k] += 1
    return ways


def result(rows,detail=False):
    cells = []
    observed = 0
    for s in (2022,2023,2024):
        subset = [r for r in rows if r[2]==s]
        short = sum(r[4]<r[5] for r in subset)
        prefer = sum(abs(r[3]-min(r[4:6]))<abs(r[3]-max(r[4:6])) for r in subset)
        observed += sum(r[6]<r[7] for r in subset)
        cells.append(options(len(subset),short,prefer))
    means = [F(sum(h*m for (h,k),m in c.items()),sum(c.values())) for c in cells]
    histogram = Counter()
    states = []
    for assignment in product(*(c.items() for c in cells)):
        hits = [key[0] for key,count in assignment]
        count = prod(v for key,v in assignment)
        histogram[sum(hits)] += count
        guard = all(sum(hits)-h>sum(means)-m for h,m in zip(hits,means))
        states.append((sum(hits),sum(key[1] for key,v in assignment),count,guard))
    tails = {h:F(sum(m for g,m in histogram.items() if g>=h),sum(histogram.values()))
             for h in histogram}
    if detail:
        print("assignments, expected",sum(histogram.values()),sum(means))
        for odds in (1,4):
            passing = sum(m*odds**k for h,k,m,ok in states if ok and tails[h]<=F(1,20))
            print("pass rate",odds,passing/sum(m*odds**k for h,k,m,ok in states))
    actual = [sum(r[6]<r[7] for r in rows if r[2]==s) for s in (2022,2023,2024)]
    guard = all(observed-h>sum(means)-m for h,m in zip(actual,means))
    return observed,tails[observed],guard and tails[observed]<=F(1,20)


groups = [sorted(weeks[m]) for m in sorted(weeks)]
fixed = [group[0] for group in groups]
published = (here/"cases.csv").read_text().splitlines()[1:]
assert len(fixed)==len(published)
for line,monday,row in zip(published,sorted(weeks),fixed):
    name,week,*numbers = line.split(",")
    assert name==row[1] and week==str(monday)
    assert [F(s)*100 for s in numbers]==list(row[3:])
print("primary",result(fixed,True))
print("vs longer first",Counter(int(a<b)-int(abs(g-max(x,y))<abs(g-min(x,y)))
      for _,_,_,g,x,y,a,b in fixed))
print("overlap actual, swap",Counter((x>g,y>g) for _,_,_,g,x,y,a,b in fixed))
if prod(map(len,groups))>10000:
    raise ValueError("Check input versions")
results = [result(choice) for choice in product(*groups)]
print("choices, passes",len(results),sum(r[2] for r in results))
for col in (0,1):
    values = [r[col] for r in results]
    print("range",min(values),max(values))
