"""Cross-date retrospective specificity calculation. Never a prospective outcome."""
from collections import defaultdict, Counter
from datetime import datetime
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/"inputs"


def read(name):
    with (DATA/name).open(newline="") as src:
        return list(csv.DictReader(src))


def date(key):
    return datetime.strptime(key[2:4]+key[5:8],"%y%j").date()


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==sha
    event=json.loads((ROOT/"pressure.json").read_text())["event"]["C_wide"]
    dmin,dmax=map(lambda x:F(str(x)),event["until_end"])
    length=event["end"]-event["start"]
    gap0=event["next_start"]-event["end"]
    assert length==3614 and gap0==661
    assert (dmin,dmax)==(F("29.5865"),F("51.5865"))
    wear={r["tag"]:(int(r["on_whale_s"]),int(r["off_whale_s"])) for r in read("deployments.csv")}
    dates=sorted(set(map(date,wear)))
    block={}
    prev=None
    for d in dates:
        block[d]=block[prev] if prev and (d-prev).days<=3 else str(d)
        prev=d
    skip={"sw15_078c","sw15_091a","sw16_115a"}
    excursions=defaultdict(list)
    for r in read("dives.csv"):
        key=r["tag"]
        excursions[key].append((int(r["start_s"]),int(r["end_s"]),int(r["max_depth_m"])))
    output=[]
    removed=Counter()
    for tag in sorted(wear):
        label=block[date(tag)]
        on,off=wear[tag]
        seq=sorted(excursions[tag])
        for i,(start,end,maximum) in enumerate(seq):
            if maximum<200: continue
            if label==block[date("sw15_090c")]:
                removed["index_block"]+=1
                continue
            if tag in skip:
                removed["caution"]+=1
                continue
            if start<=max(on,3) or end>=off or end-start<52 or off-end<1080:
                removed["coverage"]+=1
                continue
            assert on<start<end<off and maximum!=200
            other=seq[i+1:]
            assert all(x[2]!=200 for x in other)
            deep=next((x for x in other if x[2]>=200),None)
            gap=deep[0]-end if deep else None
            if deep:
                assert gap>=0
                definite=360<=gap+dmin and gap+dmax<=1080
                possible=gap+dmax>=360 and gap+dmin<=1080
            else:
                definite=False
                possible=any(e==off and s-end+dmax>=360 and s-end+dmin<=1080 for s,e,v in other)
            output.append(dict(block=label,tag=tag,start=start,length=end-start,gap=gap,
                               robust=int(definite),possible=int(possible)))
    by=defaultdict(list)
    for row in output:
        by[row["block"]].append(row)
    fractions=[]
    matches=[]
    for label,items in sorted(by.items()):
        rate=F(sum(x["robust"] for x in items),len(items))
        fractions.append(rate)
        pick=min(items,key=lambda r:(abs(r["length"]-length),r["tag"],r["start"]))
        matches.append(pick)
        print(label,"hits",sum(x["robust"] for x in items),"/",len(items),
              "nearest duration",pick["length"],"gap",pick["gap"],"hit",pick["robust"])
    scores=[mean(fractions[:i]+fractions[i+1:]) for i in range(len(fractions))]
    gaps=sorted(x["gap"] for x in output if x["gap"] is not None)
    summary=dict(dates=len(dates),all_blocks=len(set(block.values())),contributing=len(by),
                 removed=dict(removed),episodes=len(output),hits=sum(x["robust"] for x in output),
                 possible=sum(x["possible"] for x in output),censored=len(output)-len(gaps),
                 mean=str(mean(fractions)),drop=[str(min(scores)),str(max(scores))],
                 matched_hits=sum(x["robust"] for x in matches),
                 matched_lengths=[min(x["length"] for x in matches),max(x["length"] for x in matches)],
                 gap_order=[sum(g<gap0 for g in gaps),gaps.count(gap0),sum(g>gap0 for g in gaps)],
                 common=len(by)>=6 and min(scores)>F(1,2) and mean(fractions)>F(1,2))
    print(summary)
    print("rates",float(mean(fractions)),float(min(scores)),float(max(scores)))
    (ROOT/"recovery.json").write_text(json.dumps(dict(summary=summary,records=output),indent=2)+"\n")


if __name__=="__main__":
    main()
