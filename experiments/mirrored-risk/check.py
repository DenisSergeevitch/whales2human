"""Separate reconstruction using Decimal and frequency tables, without score.py."""
from bisect import bisect_left as left, bisect_right as right
from collections import defaultdict
import csv
from decimal import Decimal as D, getcontext
import hashlib
from itertools import groupby
from math import exp
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq, root

getcontext().prec = 50
path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
    raise ValueError("unexpected table")

# All day numbers are unique across years within this one file.
tags = defaultdict(list)
peer = defaultdict(list)
bad = set()
with path.open() as f:
    for line, a in enumerate(csv.DictReader(f), 2):
        tag = a["Tag"]
        role = a["Focal"]
        n = int(a["nClicks"])
        delta = []
        for k in range(1, min(n, 41)):
            gap = D(a[f"ICI{k}"] or "0")
            if gap <= 0:
                break
            delta.append(gap)
        day = int(tag[2:5])
        pool = peer[day, n, len(delta)]
        for other, z, old, times in pool:
            if other != tag and "1.0" in (z, role):
                if max((abs(x-y) for x,y in zip(delta,times)), default=0) <= D(".002"):
                    bad.update([old, line])
        pool.append((tag,role,line,delta))
        if role:
            tags[tag].append((line,D(a["TsTo"]),sum(delta),role=="1.0",
                              len(delta)+1==n<=40))


def frequency(table, flip):
    # Each returned tuple counts the four possible exposure patterns.
    begin, finish, valid, who = {}, {}, {}, {}
    for i, start, duration, focal, known in table:
        begin[i] = D(86400)-start if flip else start
        finish[i] = begin[i]+duration
        valid[i], who[i] = known, focal
    ids = sorted(begin, key=lambda i:(begin[i],i))
    run = []
    for i in ids:
        if not run or begin[i]-run[-1][0] > 30:
            run.append([finish[i],[]])
        run[-1][0] = max(run[-1][0],finish[i])
        if who[i]:
            run[-1][1].append(i)
    other = [begin[i] for i in ids if not who[i]]
    lost = [finish[i] for i in ids if not who[i] and not valid[i]]
    excluded = bad.intersection(ids)
    edges = sorted(lost + [begin[i] for i in excluded])
    times = []
    for boundary, order in run:
        for i, j in zip(order, order[1:]+[None]):
            t = finish[i]
            if not valid[i] or any(t-7<=m<=t for m in lost):
                continue
            if any(begin[k]<=t<=finish[k]+60 for k in excluded):
                continue
            last = min(boundary,t+60)
            k = right(edges,t)
            if k < len(edges):
                last = min(last,edges[k])
            if j and begin[j]<=last:
                last = begin[j]
            if last>t:
                event = j if j and j not in bad and begin[j]==last else 0
                times.append((last-t,t,event))

    def cell(t):
        # Frequency index = first indicator + 2 times second indicator.
        u = left(other,t)>right(other,t-1)
        v = left(other,t+1)>right(other,t)
        return u+2*v

    output = {}
    eligible = []
    for age, rows in groupby(sorted(times, reverse=True), key=lambda x:x[0]):
        block = list(rows)
        eligible.extend(t for _,t,_ in block)
        cases = [(j,t) for _,t,j in block if j]
        if not cases:
            continue
        count = [0]*4
        for t in eligible:
            count[cell(t+age)] += 1
        for j, t in cases:
            output[j] = [cell(t+age), *count]
    return output


pairs = []
for tag, table in sorted(tags.items()):
    actual = frequency(table,False)
    mirror = frequency(table,True)
    for j in sorted(actual.keys() & mirror.keys()):
        assert actual[j][0] == [0,2,1,3][mirror[j][0]]
        pairs.append((int(tag[2:5]),actual[j],mirror[j]))
labels, u, v = zip(*pairs)
labels, u, v = map(np.array, (labels,u,v))
coordinates = np.array([[0,0],[1,0],[0,1],[1,1]])


def derivative(matrix, weight):
    targets = coordinates[matrix[:,0]].sum(axis=0)
    n = matrix[:,1:]
    def evaluate(beta):
        weights = n * np.exp(coordinates @ beta)
        weighted = weights / weights.sum(axis=1,keepdims=True)
        return weight * (targets - weighted.sum(axis=0) @ coordinates) - beta
    return evaluate


def solve(matrix,weight=1.):
    eq = derivative(matrix,weight)
    solution = root(eq,[0,0],tol=1.e-11)
    if max(abs(eq(solution.x))) >= 1.e-8:
        raise ValueError("residual too large")
    a,b = solution.x
    return a-b


joint = np.vstack((u,v))
score = derivative(joint,.5)
value = brentq(lambda x:sum(score([x,x])), -10,10)
x,y = score([value,value])
print(len(pairs),len(set(labels)))
for group in (u,v):
    print("observed",*coordinates[group[:,0]].sum(axis=0),
          "equal weights", *("%.3f" % x for x in -derivative(group,1)([0,0])
                            + coordinates[group[:,0]].sum(axis=0)))
print(f"constrained {value:.6f}, score difference {x-y:.6f}")
print("omitted day n pooled forward reverse odd even")
# The plan also excludes both dates with clock gaps together.
for k in [0]+sorted(set(labels))+["78+91"]:
    keep = ~np.isin(labels, [78, 91]) if k == "78+91" else labels != k
    f, r = u[keep],v[keep]
    a,b = solve(f), solve(r)
    print(k,len(f),*(f"{exp(d):.6f}" for d in
          (solve(np.vstack((f,r)),.5),a,b,(a-b)/2,(a+b)/2)))
