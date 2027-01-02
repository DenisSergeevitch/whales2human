import csv
from collections import defaultdict
from itertools import combinations, product
from statistics import mean

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("coda-answer/scored/score-courses.csv",
    "bb5d78dc9bd22a8f4dc6f504a54ec2974806aa225431df607ca7c44ee0d8b9d7")

records = defaultdict(lambda:defaultdict(list))
for r in csv.DictReader(rows):
    if r["window"] == "coda":
        records[r["recorder"],r["recording"]][r["first"]].append(
            tuple(float(r[k]) for k in ("bearing","moment","score")))
print("listed, selected rows, distinct coda keys, recordings", len(rows)-1,
      sum(len(g) for d in records.values() for g in d.values()),
      sum(map(len, records.values())),len(records))


def far(a,b):
    return abs((a[0]-b[0]+180)%360-180) >= 15


def diffs(pairs,gap=0):
    return [abs(a[2]-b[2]) for a,b in pairs if far(a,b) and abs(a[1]-b[1])>=gap]


for gap in [142,0]:
    dates = defaultdict(list)
    multi = aligned = scored = within = control = 0
    examples = []
    for (_,rec), d in records.items():
        roll = []
        for first,g in d.items():
            if len(g)<2:
                continue
            multi += 1
            same = diffs(combinations(g,2))
            if not same:
                continue
            aligned += 1
            other = [v for k,h in d.items() if k!=first and len(h)>1 for v in h]
            cross = diffs(product(g,other),gap)
            if not cross:
                continue
            # Ordered join, filtering on bearing without modular arithmetic.
            z = [[],[]]
            for a in g:
                for key,h in d.items():
                    if len(h)<2:
                        continue
                    for b in h:
                        if not 15 <= abs(a[0]-b[0]) <= 345:
                            continue
                        if first!=key and abs(a[1]-b[1])<gap:
                            continue
                        z[int(first!=key)].append(abs(a[2]-b[2]))
            assert sorted(z[0])==sorted(same*2) and sorted(z[1])==sorted(cross)
            scored += 1
            within += len(same)
            control += len(cross)
            roll.append((mean(same),mean(cross)))
        if roll:
            vals = tuple(map(mean,zip(*roll)))
            dates[rec[:8]].append(vals)
            examples.append((vals[1]-vals[0],rec))
    print("gap",gap,"multi, separated, eligible, same pairs, directed controls",
          multi,aligned,scored,within,control)
    totals = []
    for day,vals in sorted(dates.items()):
        x,y=map(mean,zip(*vals))
        print(day,len(vals),round(x,5),round(y,5),round(y-x,5))
        totals.append((x,y))
    if totals:
        x,y=map(mean,zip(*totals))
        print("days, same, other, gain",len(totals),round(x,5),round(y,5),round(y-x,5))
        print("min recording",min(examples))
    if len(totals)>1:
        loo = [mean(b-a for j,(a,b) in enumerate(totals) if j!=i)
               for i in range(len(totals))]
        print("omit date",round(min(loo),5),round(max(loo),5))
