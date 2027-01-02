"""T-4557. Independent segmentation and exact aggregate scores, no source records."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import csv
import hashlib
import sys


def read(source, register):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest()==(
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    assert hashlib.sha256(Path(register).read_bytes().replace(b"\r\n", b"\n")).hexdigest()==(
        "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21")
    tags = defaultdict(list)
    with open(source,encoding="utf-8-sig",newline="") as handle:
        for row in csv.DictReader(handle):
            role = Decimal(row["Focal"]) if row["Focal"] else -1
            tags[row["Tag"]].append((Decimal(row["TsTo"]),row["REC"],int(role) if role in (0,1) else -1))
    roster = {}
    with open(register,encoding="utf-8-sig",newline="") as handle:
        for entry in csv.DictReader(handle):
            names = [v.split(":")[1] for v in entry["views"].split() if v.startswith("S19A:")]
            if not names:
                continue
            chosen, = (t for t in tags if t.endswith(names[0]))
            day = date.fromisoformat(entry["date"])
            assert day not in roster
            roster[day] = sorted(tags[chosen])
    assert len(roster)==14
    cut, = (d for d,rows in roster.items() if sum(y==1 for t,r,y in rows)==50 and
            [sum(y==b and t>=30625 for t,r,y in rows) for b in (0,1)]==[34,25])
    return roster,cut


def split(rows,cut=False):
    """A connected chain can be partitioned only at its gaps >10 and <=20."""
    counts = Counter(t for t,_,_ in rows)
    chains, current = [], []
    for t,r,y in rows:
        bad = counts[t]!=1 or y<0 or (cut and t>=30625)
        if current and (bad or r!=current[-1][1] or t-current[-1][0]>20):
            chains.append(current)
            current = []
        if not bad:
            current.append((t,r,y))
    if current:
        chains.append(current)
    return chains


def stats(chains):
    n = sum(map(len,chains))
    breaks = len(chains)
    changes, score = 0,F(0)
    for chain in chains:
        start = 0
        for j in range(1,len(chain)+1):
            if j<len(chain) and chain[j][0]-chain[j-1][0]<=10:
                changes += int(chain[j][2]!=chain[j-1][2])
                continue
            if j<len(chain):
                breaks += 1
            a = sum(y for _,_,y in chain[start:j])
            score -= F(2*a*(j-start-a),j-start)
            start = j
    return n,breaks,changes,changes+score


def aggregate(curves,cap):
    """Minimum for each exact budget, combining disconnected pieces."""
    out = [0]
    for block in curves:
        nxt = [None]*min(cap+1,len(out)+len(block)-1)
        for i,v in enumerate(block[:cap+1]):
            if v is None:
                continue
            for j,w in enumerate(out[:len(nxt)-i]):
                if w is not None and (nxt[i+j] is None or v+w<nxt[i+j]):
                    nxt[i+j] = v+w
        out = nxt
    return out


def envelope(cost,cap):
    best = cost[0]
    out = []
    for k in range(cap+1):
        if k<len(cost) and cost[k] is not None:
            best = min(best,cost[k])
        out.append(best)
    return out


def segment(rows,mode,spacing,unit):
    # Every bridge is forced here. Eligible short gaps are optional.
    n,ones = len(rows),sum(y for _,_,y in rows)
    changed = 0
    required, free = Counter(), Counter()
    for (t,_,u),(s,_,v) in zip(rows,rows[1:]):
        changed += (u!=v)
        if s-t>10:
            required[u+v] += 1
        elif s-t>=2*spacing and mode!="bridge":
            free[u+v] += 1
    n += required.total()
    ones += required[2]
    result = [None]*required.total()
    for k in range(free.total()+1):
        size = n+k
        low = ones+max(0,k-free[0]-free[1])
        high = ones+required[1]+min(k,free[1]+free[2])
        a = min(high,max(low,size//2))
        assert unit%size==0
        result.append(unit*changed - 2*a*(size-a)*(unit//size))
    return result


def chain_curve(chain,mode,spacing,unit):
    starts = [0]+[i for i in range(1,len(chain)) if chain[i][0]-chain[i-1][0]>10]+[len(chain)]
    dp = [[0]]
    for j in range(1,len(starts)):
        end = starts[j]
        best = [None]*end
        for i in range(j-1 if mode=="fixed" else 0,j):
            c = segment(chain[starts[i]:end],mode,spacing,unit)
            val = aggregate((dp[i],c),end-1)
            for pos,v in enumerate(val):
                if v is not None and (best[pos] is None or v<best[pos]):
                    best[pos] = v
        while best[-1] is None:
            best.pop()
        dp.append(best)
    return dp[-1]


def brute(chain,mode,spacing,unit):
    options = []
    for (t,_,a),(s,_,b) in zip(chain,chain[1:]):
        short = 2*spacing<=s-t<=10 and mode!="bridge"
        long = 10<s-t<=20 and mode!="fixed"
        options.append((-1,0,1) if short or long else (-1,))
    costs = [None]*len(chain)
    for edits in product(*options):
        revised = [chain[0]]
        for bit,item in zip(edits,chain[1:]):
            if bit>=0:
                revised.append((F(revised[-1][0]+item[0],2),"",bit))
            revised.append(item)
        v = unit*stats([revised])[3]
        assert v.denominator==1
        j = len(revised)-len(chain)
        costs[j] = int(v) if costs[j] is None else min(costs[j],int(v))
    while costs[-1] is None:
        costs.pop()
    return costs


def one_bridge(chains):
    """Directly rescore every eligible one-bridge placement."""
    outcomes = []
    for chain in chains:
        _,_,changes,total = stats([chain])
        for j in range(1,len(chain)):
            t,r,_ = chain[j-1]
            s,_,_ = chain[j]
            if 10 < s-t <= 20:
                for bit in (0,1):
                    code = chain[:j]+[((s+t)/2,r,bit)]+chain[j:]
                    _,_,new,score = stats([code])
                    gain = total-score
                    outcomes.append((gain,new-changes,gain+new-changes))
    return max(outcomes)


def tests():
    n = 0
    unit = lcm(*range(1,10))
    for gaps in ((10,20,10,20),(1,11,11,1),(20,20,10,2),(11,10,1,12)):
        for bits in product((0,1),repeat=5):
            chain = [(sum(gaps[:j]),"",bit) for j,bit in enumerate(bits)]
            for mode in ("bridge","fixed","rejoin"):
                for spacing in (0,1):
                    assert chain_curve(chain,mode,spacing,unit)==brute(chain,mode,spacing,unit)
                    n += 1
    print("brute force chains",n)


def main(source,register):
    tests()
    roster,cut = read(source,register)
    assert stats([c for rows in roster.values() for c in split(rows)])[:3]==(2888,221,1278)
    groups = [split(rows,day==cut) for day,rows in sorted(roster.items())]
    counts = [sum(map(len,g)) for g in groups]
    assert sum(counts)==2829 and sum(counts)-max(counts)==1563
    largest = counts.index(max(counts))
    days = list(range(len(groups)))
    reduced = [i for i in days if i!=largest]
    stable = [i for i,d in enumerate(sorted(roster))
              if d.year!=2015 or d.timetuple().tm_yday not in (78,91)]
    assert len(stable)==12
    cap = sum(counts)//5
    unit = lcm(*range(1,2*max(len(c) for g in groups for c in g)))
    for spacing in (0,1):
        print("spacing",spacing)
        for mode in ("fixed","rejoin","bridge"):
            curves = [aggregate([chain_curve(c,mode,spacing,unit) for c in g],cap)
                      for g in groups]
            for label,selected in (("full",days),("drop largest",reduced),("clock screen",stable)):
                chains = [c for i in selected for c in groups[i]]
                n,b,h,total = stats(chains)
                limit = n//5
                score = envelope(aggregate((curves[i] for i in selected),limit),limit)
                assert score[0]==unit*total
                if mode=="bridge" and spacing==0:
                    gain,additional,shuffle = one_bridge(chains)
                    assert unit*gain==score[0]-score[1]
                    print(label, "best gain, change increase, permutation increase",
                          gain, additional, shuffle)
                k = next((i for i,x in enumerate(score) if x<=0),None)
                print(label,mode,"N / bridges / original changes",n,b-len(chains),h,
                      "threshold",k,"budget and H",*(f"{j}:{score[j]/unit:.9f}"
                      for j in (0,1,n//20,n//10,*((k-1,k) if k else ()),limit)))
            if spacing==0:
                thresholds = []
                for omit in days:
                    limit = (sum(counts)-counts[omit])//5
                    av = envelope(aggregate((curves[i] for i in days if i!=omit),limit),limit)
                    thresholds.append(next((j for j,v in enumerate(av) if v<=0),None))
                finite = [v for v in thresholds if v is not None]
                print("leave one out",mode, "identified",len(finite),
                      "range", (min(finite),max(finite)) if finite else None)


if __name__=="__main__":
    main(*sys.argv[1:])
