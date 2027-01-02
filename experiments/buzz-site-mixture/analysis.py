from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("first-buzz/output.txt",
    "f60288ac1c08e764c7c12b2266286f5a5e23a9e0bd94d93a93285696553905b5")

scores = defaultdict(list)
counts = defaultdict(list)
after = False
for line in rows:
    if "first-buzz/sonar.py" in line:
        after = True
    if after and line.startswith(("[primary ","[rule 4 ")) and "points" in line:
        parts = line.split("]]")[-1].split()
        if parts[0] in ("listed","sonar") and parts[1]!="tags":
            group = "-".join(parts[:2])
            scores[group].append(F(parts[-1]))
            counts[group].append(int(parts[parts.index("points")+1]))
assert len(scores)==4 and all(len(v)==2 for v in scores.values())
print("group, points, two gains")
for k,v in scores.items():
    print(k,*counts[k],*map(float,v))
print("observed weights",*[float(sum(counts[g][i]*scores[g][i] for g in scores)/
      sum(counts[g][i] for g in scores)) for i in (0,1)])
print("equal weights",*[float(sum(s[i] for s in scores.values())/len(scores))
      for i in (0,1)])


def solve(groups):
    candidates = [(min(scores[g]),g,g,F(1)) for g in groups]
    slopes = {g:scores[g][0]-scores[g][1] for g in groups}
    dual = {F(0),F(1)}
    for i,j in combinations(groups,2):
        den = slopes[i]-slopes[j]
        if not den:
            continue
        w = -slopes[j]/den
        if 0<=w<=1:
            candidates.append((scores[i][0]*w+scores[j][0]*(1-w),i,j,w))
        t = (scores[j][1]-scores[i][1])/den
        if 0<=t<=1:
            dual.add(t)
    value,i,j,w = max(candidates)
    bound,t = min((max(scores[g][1]+t*slopes[g] for g in groups),t) for t in dual)
    assert bound==value
    return (float(value),i,str(w),j,str(1-w),"dual",str(t),
            "optimistic",float(value+F(5,10**6)))


for omit in [None,*scores]:
    print("omit",omit,*solve([g for g in scores if g!=omit]))
