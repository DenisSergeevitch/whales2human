"""Allow independently perturbed issue times. Each interval has length 10 s."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from windows import streams, inventory, PAIR, ensure


def forward(cues, starts, h, both):
    # Earliest feasible start in each remaining range. An interval is (s,s+10].
    ensure(0 <= h <= 1, "Shift outside stress range")
    last = None
    count = 0
    for t in cues:
        lo, hi = t+1-(h if both else 0), t+1+h
        if last is not None:
            lo = max(lo,last)
        if lo>hi:
            continue
        j=bisect_right(starts,lo)
        if j==len(starts):
            break
        s=max(lo,starts[j]-10)
        if s<=hi:
            last=s+10
            count+=1
    return count


def reverse(cues, starts, h, both):
    # Separately intersect all allowed ranges and pack from the right.
    # (x,-1) means just below x, so touching open endpoints stay distinct.
    possible=[]
    for t in cues:
        a,b=t+1-(h if both else 0),t+1+h
        for j in range(bisect_right(starts,a),bisect_right(starts,b+10)):
            end=min((b,0),(starts[j],-1))
            begin=max(a,starts[j]-10)
            if end >= (begin,0):
                possible.append((end,begin))
    limit=None
    count=0
    # Disjoint sets on the line: choose latest possible start, then shrink
    # the remaining line by ten seconds. Every position belongs to the union.
    for end,begin in sorted(possible,reverse=True):
        chosen=end if limit is None else min(end,limit)
        if chosen >= (begin,0):
            limit=chosen[0]-10,chosen[1]
            count+=1
    return count


def source(rows,mode):
    groups=[]
    for (day,*_),g in sorted(streams(rows,mode).items()):
        cues,starts=inventory(g,mode)
        groups.append((day,[t[0] for t in cues],starts))
    return groups


def census(groups,ms,both=True):
    days=Counter()
    for day,cues,starts in groups:
        n=forward(cues,starts,F(ms,1000),both)
        ensure(n==reverse(cues,starts,F(ms,1000),both), "Right vs left endpoints")
        days[day]+=n
    blocks=days.copy()
    blocks["+".join(PAIR)]=sum(blocks.pop(d,0) for d in PAIR)
    biggest=min(blocks,key=lambda z:(-blocks[z],z))
    return {"by_date":dict(days),"n":sum(days.values()),"largest":biggest,
            "without":sum(days.values())-blocks[biggest]}


def run(rows,totals,goal=614):
    grid=[0,20,100,250,500,1000]
    results={}
    for mode in ("primary","donor","near","wide","pooled","unlabelled"):
        g=source(rows,mode)
        for both,label in ((True,"either"),(False,"late")):
            records={str(ms):census(g,ms,both) for ms in grid}
            ensure(records["0"]["n"]==totals[mode]["total"]["oracle"],"Clock mismatch")
            key=mode+"_"+label
            results[key]={"grid":records}
            if mode in ("wide","pooled") and records["0"]["n"]<goal<=records["1000"]["n"]:
                low,high=0,1000
                while high-low>1:
                    mid=(low+high)//2
                    if census(g,mid,both)["n"]>=goal:
                        high=mid
                    else:
                        low=mid
                results[key]["first_ms"]=high
                results[key]["adjacent"]=[census(g,j,both)["n"] for j in (low,high)]
    return results
