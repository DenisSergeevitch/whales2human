"""Post-hoc sensitivity to persistent slowdowns and shared recording years.

An analyst can review these checks independently of the primary decision.
Circularly shifting gaps is a retrospective null, not an available forecast.
The yearly check holds every date of a year out of hazard fitting together.
"""
import argparse
import importlib.util
import itertools
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import mean

spec = importlib.util.spec_from_file_location("warn_check",Path(__file__).with_name("advance_warning_check.py"))
other=importlib.util.module_from_spec(spec)
spec.loader.exec_module(other)


def rotates_advance(b):
    if b[0] or not any(b):
        return F(len(b) in (2,3)) if b[0] else F(0)
    suffix=b[1:]
    # Cyclic cuts keep the neighboring labels, except for the wrap/new seam.
    # In a circular sequence the first positive offset from each start is
    # zero at a long gap and increases by one backwards through short gaps.
    hits=0; n=len(suffix); j=suffix.index(True)
    wait=0
    for t in range(n):
        pos=(j-t)%n
        wait=0 if suffix[pos] else wait+1
        hits+=((n-1-wait) in (1,2))
    return F(hits,n)


def rotation_selfcheck():
    for n in range(1,11):
        for bits in itertools.product((False,True),repeat=n):
            if bits[0] or not any(bits):
                expected=F(1) if bits[0] and n-1 in (1,2) else F(0)
            else:
                z=bits[1:]
                expected=mean(F(len(z)-(z[i:]+z[:i]).index(True)-1 in (1,2)) for i in range(len(z)))
            if rotates_advance(bits)!=expected: raise AssertionError((bits,expected,rotates_advance(bits)))


def sensitivity(groups):
    byyear=defaultdict(list)
    dat={}
    for d, codas in sorted(groups.items()):
        y=d[:4]
        train=[b for day,cs in groups.items() if day[:4]!=y for b in cs]
        if not train: raise ValueError("need two or more eligible recording years")
        m=max(map(len,codas))
        # Unseen position has zero hazard, as in the main analysis.
        risks=[sum(i<len(b) and not any(b[:i]) for b in train) for i in range(m)]
        starts=[sum(i<len(b) and not any(b[:i]) and b[i] for b in train) for i in range(m)]
        survival=F(1); probabilities=[]
        for i,(r,a) in enumerate(zip(risks,starts)):
            p=F(a,r) if r else F(0)
            probabilities.append(survival*p);survival*=1-p
        w=mean(F(any(b) and len(b)-1-b.index(True) in (1,2)) for b in codas)
        rot=mean(rotates_advance(b) for b in codas)
        yearcount=mean(sum((p for i,p in enumerate(probabilities[:len(b)]) if len(b)-1-i in (1,2)),F(0)) for b in codas)
        byyear[y].append((w,yearcount,rot));dat[d]=(w,yearcount,rot)
    def summary(v):
        return dict(zip(("W01","held_year_count","rotated_after_nine"),map(lambda x:float(mean(x)), zip(*v))))
    means=[tuple(mean(a) for a in zip(*v)) for v in byyear.values()]
    return {"years":len(byyear),"dates":len(dat),"date_weight":summary(dat.values()),
            "year_then_date_weight":summary(means),
            "by_year":{y:{"dates":len(v),**summary(v)} for y,v in sorted(byyear.items())}}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",choices=sorted(other.H));p.add_argument("data",type=Path)
    a=p.parse_args();rotation_selfcheck()
    print(json.dumps(sensitivity(other.raw(a.source,a.data)),sort_keys=True,indent=2))
