"""Frozen overlap and balance check before examining pulse spacing outcomes."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motion
import roster
import score


def valid(pair, samples):
    a, b = pair
    return (a.line in samples and b.line in samples and
            samples[a.line][2] == samples[b.line][2])


def loss(left, right, samples):
    a, b = left
    c, d = right
    if len({a.line, b.line, c.line, d.line}) < 4 or (a.n,b.n) != (c.n,d.n):
        return None
    if samples[a.line][2] != samples[c.line][2]:
        return None
    x, y = b.time-a.time, d.time-c.time
    if min(x,y) <= 0 or max(x,y) > 1.25*min(x,y) or abs(x-y) > 1:
        return None
    cost = abs(x-y)
    for u,v in zip(left,right):
        z,p,_ = samples[u.line]
        w,q,_ = samples[v.line]
        if abs(z-w) > 5 or abs(p-q) > 10:
            return None
        cost += abs(z-w)/5 + abs(p-q)/10
    return cost


def assignment(panel, samples):
    adjacent, controls = defaultdict(list), defaultdict(list)
    for date,tag,m,a,b,_,_ in score.eligible(panel, set()):
        if valid((a,b),samples):
            adjacent[date,tag,m].append((a,b))
    for (date, tag),(rows, edges) in panel.items():
        edges = set(edges)
        for i,a in enumerate(rows):
            m = int(a.time//60)
            for j in range(i+1,len(rows)):
                b = rows[j]
                if (j-1,j) not in edges or b.time//60 != m:
                    break
                if j>i+1 and valid((a,b),samples):
                    controls[date,tag,m].append((a,b))

    support = Counter()
    matches = []
    for key, left in sorted(adjacent.items()):
        right = controls[key]
        n, k = len(left), len(right)
        dummy = 10*(n+1)
        costs = np.full((n,k+n), float(dummy))
        for i,pair in enumerate(left):
            for j,other in enumerate(right):
                cost = loss(pair, other, samples)
                costs[i,j] = 2*dummy if cost is None else cost
        feasible = costs[:,:k] < dummy
        support.update(sampled=n, possible=int(feasible.any(axis=1).sum()),
                       combinations=int(feasible.sum()))
        r,c = linear_sum_assignment(costs)
        for i,j in zip(r,c):
            if j < k:
                assert feasible[i,j]
                matches.append((key,left[i],right[j]))
    print("sampled possible combinations", *(support[k] for k in ("sampled","possible","combinations")))
    return matches


def balance(matches, samples, counts):
    def features(pair):
        a,b = pair
        z,p,_ = samples[a.line]
        w,q,_ = samples[b.line]
        return b.time-a.time, abs(z-w), abs(p-q), counts[a.line], counts[b.line]
    x = np.array([[features(a),features(b)] for _,a,b in matches])
    print("variable adjacent control signed_standardized_difference")
    ok = True
    for name, (a,b) in zip(("elapsed_s","depth_m","pitch_deg","valid_first","valid_second"),x.T):
        den = np.sqrt((a.var()+b.var())/2)
        diff = a.mean()-b.mean()
        smd = diff/den if den else (np.inf if diff else 0)
        print(name, "%.6f %.6f %.6f" % (a.mean(), b.mean(), smd))
        ok &= abs(smd) <= .1
    return ok


def main(raw, dates, folder):
    panel = roster.build(raw,dates)
    samples = motion.samples(panel,Path(folder))
    counts = {i:sum(2 <= roster.number(row[f"IPI{k}"]) <= 9
                    for k in range(1,min(40,int(float(row["nClicks"])))+1))
              for i,row in enumerate(roster.read(raw,roster.S19A),2)}
    matches = assignment(panel,samples)
    by_day = Counter(key[0] for key,_,_ in matches)
    print("matches dates", len(matches),len(by_day))
    for d,n in sorted(by_day.items()):
        print(d,n)
    balanced = bool(matches) and balance(matches,samples,counts)
    print("passes count, dates, balance", len(matches)>=100,len(by_day)>=5,bool(balanced))
    if len(matches)<100 or len(by_day)<5 or not balanced:
        print("Stop before matched outcomes")
        return
    raise RuntimeError("Gate passed. Proceed to the planned outcome comparison.")


if __name__ == "__main__":
    main(*sys.argv[1:])
