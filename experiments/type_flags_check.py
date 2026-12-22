"""Rebuild T-840 from raw columns, index draws, squared distances and exact means."""
from collections import defaultdict
from csv import reader
from fractions import Fraction as F
from hashlib import sha256
from math import log
from pathlib import Path
from random import Random
from statistics import mean
import sys


def classify(candidates, labels, gaps):
    means = {}
    for t in labels:
        group = [gaps[i] for i in candidates[t]]
        n = len(group)
        means[t] = [(v[(n-1)//2]+v[n//2])/2 for v in map(sorted, zip(*group))]

    def predict(i):
        rank = sorted((sum((u-v)**2 for u,v in zip(gaps[i],m)), t)
                      for t,m in means.items())
        return int(rank[0][1] == truth[i]), int(rank[1][0] >= 4*rank[0][0])
    return predict


def aggregate(rows):
    for size in [4,3,1]:
        cells = defaultdict(list)
        for key,v in rows:
            cells[key[:size]].append(v)
        rows = [(key, mean(vals)) for key,vals in cells.items()]
    return float(mean(v for key,v in rows))


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
file, truth, quality, high, gaps = {}, {}, {}, {}, {}
with path.open() as f:
    data = reader(f)
    next(data)
    for row in data:
        if row[4] != "4" or min(map(float, row[6:9])) <= 0:
            continue
        i = int(row[2])
        file[i] = (int(row[15]), row[3], tuple(map(int, row[16:18])), row[1])
        truth[i] = int(row[22])
        quality[i] = row[23] == "clean"
        high[i] = F(row[24]) >= F(9,10)
        gaps[i] = tuple(map(log, map(float, row[6:9])))

with Path(sys.argv[2]).open() as f:
    next(f)
    check = {int(i): tuple(map(int, line)) for i,*line in reader(f, delimiter="\t")}

kept, filter_scores, losses = {}, [], []
for year, area in sorted({k[:2] for k in file.values()}):
    all_calls, clean_calls = defaultdict(list), defaultdict(list)
    for i,(yr,region,day,source) in file.items():
        if yr == year or area == region:
            continue
        all_calls[truth[i]].append(i)
        if quality[i]:
            clean_calls[truth[i]].append(i)
    labels = {t for t, r in clean_calls.items() if len(r)>=5}
    if len(labels) < 2:
        continue
    test = [i for i,k in file.items() if k[:2]==(year,area) and truth[i] in labels]
    strata = defaultdict(list)
    for t in labels:
        for i in all_calls[t]:
            strata[file[i],t].append(i)
    hits = dict.fromkeys(test,0)
    groups = [(key[1],sorted(seq),sum(not quality[i] for i in seq))
              for key,seq in sorted(strata.items())]
    for j in range(199):
        rng = Random(f"840-{year}-{area}-{j}")
        training = defaultdict(list)
        for t,seq,drop in groups:
            omit = set(rng.sample(range(len(seq)),drop))
            training[t].extend(i for k,i in enumerate(seq) if k not in omit)
        predict = classify(training, labels, gaps)
        for i in test:
            hits[i] += predict(i)[0]
    full = classify(all_calls, labels, gaps)
    restricted = classify(clean_calls, labels, gaps)
    for i in test:
        h,m = restricted(i)
        assert (h,m,full(i)[0],hits[i]) == check.pop(i)
        kept[i] = h,m
        if not h:
            losses.append((hits[i],i))
        filter_scores.append((file[i], h-F(hits[i],199)))
assert not check
print("verified rows and random classifications", len(kept), len(kept)*199)
print("filter", aggregate(filter_scores))
for boundary in (False,True):
    groups = defaultdict(lambda:[[],[]])
    for i,(h,m) in kept.items():
        groups[file[i],truth[i],quality[i],m if boundary else None][high[i]].append(i)
    pairs, misses = [], []
    counts = [0,0]
    for (source,t,q,z),(a,b) in groups.items():
        if a and b:
            counts[0] += len(a)
            counts[1] += len(b)
            def rate(ids):
                return F(sum(kept[i][0] for i in ids),len(ids))
            pairs.append((source,rate(b)-rate(a)))
            if rate(b) < rate(a):
                misses.append((next(i for i in a if kept[i][0]),next(i for i in b if not kept[i][0])))
    print("confidence, margin split",boundary,len(pairs),counts,aggregate(pairs),
          "negative cells",len(misses),"first low hit/high miss",misses[:1])
print("largest control count and ID among clean misses", max(losses))
mixed = defaultdict(set)
for i in file:
    mixed[file[i],truth[i]].add(quality[i])
print("all occupied file/type cells, mixed, flagged only",
      len(mixed),sum(len(k)==2 for k in mixed.values()),sum(k=={False} for k in mixed.values()))
