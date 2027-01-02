"""Independent group construction, integer-time windows and exact counts."""
from datetime import date,timedelta
from pathlib import Path
from fractions import Fraction
from collections import Counter
import csv
import hashlib
import json

root=Path(__file__).resolve().parent
src=root.parent/"inputs"


def read(name):
    with (src/name).open(newline="") as stream:
        return list(csv.reader(stream))[1:]


def day(tag):
    return date(int("20"+tag[2:4]),1,1)+timedelta(days=int(tag[5:8])-1)


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (root/"inputs.sha256").read_text().splitlines():
        digest,name=line.split()
        if name in ("dives.csv","deployments.csv"):
            with (src/name).open("rb") as f: assert hashlib.file_digest(f,"sha256").hexdigest()==digest
    wear={r[0]:(int(r[1]),int(r[2])) for r in read("deployments.csv")}
    comp={k:day(k) for k in wear}
    for _ in range(len(wear)):
        for t in wear:
            comp[t]=min(comp[s] for s in wear if abs((day(s)-day(t)).days)<=3)
    dives=[(s,int(i),int(j),int(h)) for s,i,j,h in read("dives.csv")]
    # Local time minus possible photo offsets in tenth-milliseconds.
    lower=min(213441275-4800*10000,198944135-3352*10000)
    upper=max(213441275-4780*10000,198944135-3330*10000)
    early=16594*10000-upper
    late=16594*10000-lower
    assert (early,late)==(295865,515865)
    # Minimum and maximum whole-second gap fitting the full lag range.
    minlength=-((early-3600000)//10000)
    maxlength=(10800000-late)//10000
    assert (minlength,maxlength)==(331,1028)
    counts=Counter()
    records={}
    for tag,i,j,h in dives:
        if h<200: continue
        if comp[tag]==date(2015,3,31): counts["index_block"]+=1
        elif tag in ("sw15_078c","sw15_091a","sw16_115a"): counts["caution"]+=1
        elif i<4 or i<=wear[tag][0] or j+1080>wear[tag][1] or i+52>j: counts["coverage"]+=1
        else:
            assert h!=200
            following=[(u-j,v,d) for t,u,v,d in dives if tag==t and u>=j]
            nxt=min((u for u,v,d in following if d>=200),default=None)
            hit=int(nxt is not None and minlength<=nxt<=maxlength)
            possible=[nxt] if nxt is not None else [x for x,v,d in following if v==wear[tag][1]]
            maybe=int(any(10000*x+early<=10800000 and 10000*x+late>=3600000 for x in possible))
            assert (tag,i) not in records
            records[tag,i]=dict(block=comp[tag].isoformat(),tag=tag,start=i,length=j-i,
                                gap=nxt,robust=hit,possible=maybe)
    output=json.loads((root/"recovery.json").read_text())
    assert len(records)==len(output["records"])
    for row in output["records"]:
        assert records[row["tag"],row["start"]]==row
    blocks=sorted({comp[t] for t,i in records})
    scores=[]
    chosen=[]
    for group in blocks:
        keys=[key for key in records if comp[key[0]]==group]
        scores.append(Fraction(sum(records[k]["robust"] for k in keys),len(keys)))
        err,key=min((abs(records[k]["length"]-3614),k) for k in keys)
        chosen.append(records[key])
    avg=sum(scores)/len(blocks)
    tail=sorted((sum(scores)-item)/(len(scores)-1) for item in scores)
    order=Counter()
    for x in records.values():
        u=x["gap"]
        if u is not None: order[(u>661)-(u<661)]+=1
    answer=dict(dates=len(set(map(day,wear))),all_blocks=len(set(comp.values())),contributing=len(blocks),
                removed=dict(counts),episodes=len(records),hits=sum(x["robust"] for x in records.values()),
                possible=sum(x["possible"] for x in records.values()),
                censored=sum(x["gap"] is None for x in records.values()),mean=str(avg),
                drop=[str(tail[0]),str(tail[-1])],matched_hits=sum(x["robust"] for x in chosen),
                matched_lengths=[min(x["length"] for x in chosen),max(x["length"] for x in chosen)],
                gap_order=[order[i] for i in [-1,0,1]],
                common=len(blocks)>=6 and all(2*x>1 for x in tail+[avg]))
    assert answer==output["summary"]
    print("All",len(records),"reference windows and",len(blocks),"groups verified.")
    print("Robust gap interval",minlength,maxlength,"s. Equal-block fraction",avg)
    print("Duration-matched hits",answer["matched_hits"],"of",len(chosen))


if __name__=="__main__":
    main()
