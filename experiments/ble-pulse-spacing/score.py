"""Aggregate chosen intervals in integer hundredths of a millisecond."""
import runpy
import sys
from decimal import Decimal
from pathlib import Path

# Order from the pinned shortlist, use UTC dates only for omissions.
DATES={"1030":[1,2,3,4],"1031":[5,6],"1101":[7],"1102":[8,9,10,11,12,13],
       "1105":[14,15,16],"1106":[17]}
ALL=set(range(1,18))
CONFIGS=[(1,2),(2,2),(1,1.5)]

def report(rows):
    verify=runpy.run_path(str(Path(__file__).with_name("verify.py")))
    raw=verify["read"](sys.argv[3])
    estimates={(i,c,k,s,b):(q,round(100*t)) for i,c,k,s,b,n,t,q in rows if t!=""}
    counts={}
    def choose(i,c,k,sw):
        options=[]
        for block in (0,1):
            a=estimates.get((i,c,k,"A",block))
            b=estimates.get((i,c,3-k if sw else k,"B",1-block))
            if a and b:
                options.append((min(a[0],b[0]),-block,a[1],b[1]))
        return max(options,default=(0,0,None,None))
    print("primary per row: ID | link1 and link2 minimum quality, A block, A ms, B ms, match")
    for c,q in CONFIGS:
        for sw in (False,True):
            for i in sorted(ALL):
                pairs=[choose(i,c,k,sw) for k in (1,2)]
                coverage=[u>=q for u,_,_,_ in pairs]
                ok=[u>=q and abs(a-b)<=15 for u,_,a,b in pairs]
                available=all(p[2] is not None for p in pairs)
                passes=False
                if all(ok):
                    da,db=[pairs[0][k]-pairs[1][k] for k in (2,3)]
                    passes=da*db>0 and abs(da)>30 and abs(db)>30
                summary=(available,all(coverage),sum(coverage),*ok,sum(ok),all(ok),passes)
                ref=verify["assignment"](raw,i,c,Decimal(str(q)),sw)
                if summary!=tuple(ref.values()):
                    raise ValueError("aggregation mismatch")
                counts[c,q,sw,i]=summary
                if c==1 and q==2 and not sw:
                    print(i,*[f"| {p[0]:.3f} {abs(p[1])} {p[2]/100:.2f} {p[3]/100:.2f} {int(o)}"
                               if p[2] is not None else "| unavailable" for p,o in zip(pairs,ok)])
    print("independent assignment checks",len(counts))
    print("subset n channel q swapped | four four_q usable hit1 hit2 hits both qualified")
    groups={"all":ALL,"unshared":ALL-{3,4,5,8},"row8":{8}}
    groups.update({"omit"+day:ALL-set(ids) for day,ids in DATES.items()})
    for title,ids in groups.items():
        for c,q in CONFIGS:
            for sw in (False,True):
                scores=[counts[c,q,sw,i] for i in ids]
                print(title,len(ids),c,q,int(sw),"|",*map(sum,zip(*scores)))
    def passed(c,sw):
        return {i for i in ALL if counts[c,2,sw,i][-1]}
    repeated=(passed(1,False)-passed(1,True))&(passed(2,False)-passed(2,True))
    print("repeat only",sorted(repeated),"swapped only",sorted(passed(1,True)-passed(1,False)))
    if not any(counts[1,2,False,i][1] for i in ALL):
        print("insufficient quality-qualified coverage")
    else:
        print("prediction",bool(repeated) and not (passed(1,True)-passed(1,False)))
