"""Maxima over all common horizons, conditional on the recorded start schedule."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from math import lcm

from windows import streams, inventory, PAIR, ensure


def first_possible(rows,mode):
    groups=[]
    for (day,*_),chunk in sorted(streams(rows,mode).items()):
        cues,starts=inventory(chunk,mode)
        pairs=[]
        for t,_,_ in cues:
            j=bisect_right(starts,t+1)
            if j<len(starts):
                pairs.append((t+1,starts[j]))
        if pairs:
            groups.append((day,pairs))
    return groups


def best(rows,mode,original):
    groups=first_possible(rows,mode)
    scale=lcm(*(x.denominator for day,pairs in groups for pair in pairs for x in pair))
    records=[(day,[(int(t*scale),int((s-t)*scale)) for t,s in pairs])for day,pairs in groups]
    points=sorted({d for _,r in records for _,d in r})
    # Between consecutive response lags eligibility is fixed, while
    # compatibility can only decrease. Every possible maximum occurs here.
    def packed(L):
        days=Counter()
        for day,group in records:
            free=None
            for t,d in group:
                if d<=L and (free is None or t>=free):
                    days[day]+=1
                    free=t+L
        return days

    def distinct(L=None):
        return sum(len({t+d for t,d in group if L is None or d<=L}) for _,group in records)

    used=0
    maximum=0
    first=0
    winners=Counter()
    for L in points:
        days=packed(L)
        m=sum(days.values())
        if m>maximum:
            maximum=m
            first=L
            winners=days
        used+=1
    horizons={}
    for t in (2,5,10,30):
        horizons[str(t)]=dict(packed=sum(packed(t*scale).values()),distinct=distinct(t*scale))
    ensure(horizons['10']['packed']==original['total']['oracle'], "10 s census")
    ensure(maximum<=distinct(), "Exceeded unique first targets")
    return dict(checked=used, max_packed=maximum, first_argmax_s=float(F(first,scale)),
                by_date=dict(winners), any_horizon_distinct=distinct(), fixed=horizons)
