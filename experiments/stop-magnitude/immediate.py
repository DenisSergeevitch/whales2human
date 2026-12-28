"""Retrospective check for loss inside the cue bin. See immediate-plan.md."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import MA, CODES, SECTORS, FAR, grid, extract, verify, summary

HEADER = "code recording k A B earlier drop control before prior next nextControl both bothControl wideA wideB wideControl order fade distance".split()


def concurrent(code,rec,t,s,n,counts,guard,levels):
    c,on,r=grid(t,s,n)
    for k,a in zip(*np.nonzero((r & (c==0))[:-1])):
        k,a=int(k),int(a)
        peers=SECTORS[r[k] & FAR[a]]
        if not len(peers):
            counts["no_B"]+=1
            continue
        b=int(peers[np.argmax(c[k-3:k,peers].sum(axis=0))])
        choices=[]
        for z in range(max(4,k-36),k-5):
            if not (r[z,a] and r[z,b] and on[z,a]) or abs(c[k-1,b]-c[z-1,b])>2:
                continue
            cost=sum(abs(c[k-j,v]-c[z-j,v]) for v in (a,b) for j in (1,2,3))
            choices.append((int(cost),-z))
        if not choices:
            counts["no_control"]+=1
            continue
        counts["matched"]+=1
        cost,negative=min(choices)
        z=-negative
        def wide(j,v):
            return sum(c[j,(v+x)%30] for x in (-1,0,1))
        def peak(j):
            return int(levels[(s==a)&(t>=5*j)&(t<5*j+5)].max())
        last_a=t[(s==a)&(t<5*k)].max()
        last_b=t[(s==b)&(t<5*k)].max()
        y,control=int(c[k,b]<2),int(c[z,b]<2)
        after,base=int(c[k+1,b]<2),int(c[z+1,b]<2)
        yield [code,rec,k,a,b,z,y,control,int(c[k-4,b]<2),int(c[z-4,b]<2),
               after,base,y*after,control*base,int(wide(k,a)==0),int(wide(k,b)<2),
               int(wide(z,b)<2),int(np.sign(last_b-last_a)),int(peak(k-2)-peak(k-1)>=30),cost]


def main(folder,out):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(folder)
    out.mkdir(exist_ok=True,parents=True)
    with (MA/"days.csv").open() as f:
        days={(r["recorder"],r["day"]) for r in csv.DictReader(f) if r["kind"]=="sperm"}
    data=defaultdict(list)
    report={}
    for code in CODES:
        _,variants=extract(folder,code,days,concurrent)
        report[code]={"screens":dict(variants["main"][0])}
        for label,(_,rows) in variants.items():
            data[label].extend(dict(zip(HEADER,r,strict=True)) for r in rows)
    for label,rows in data.items():
        report[label]=summary(rows,detail=label=="main")
        with (out/("immediate-"+label+".csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=HEADER,lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    ok=data["main"]
    for code in CODES:
        report[code]["result"]=summary([r for r in ok if r["code"]==code])
    for name in ("BLE","NEC"):
        report[name]=summary([r for r in ok if r["code"].startswith("BLE")==(name=="BLE")])
    for flag in (0,1):
        report["fade"+str(flag)]=summary([r for r in ok if r["fade"]==flag])
    report["next"]=summary(ok,"next","nextControl")
    report["both"]=summary(ok,"both","bothControl")
    report["wide"]=summary([r for r in ok if r["wideA"]],"wideB","wideControl")
    report["wide_same_sample"]=summary([r for r in ok if r["wideA"]])
    report["B_later"]=summary([r for r in ok if r["order"]==1])
    report["B_order_among_breaks"]={str(v):sum(r["order"]==v and r["drop"] for r in ok)
                                    for v in (-1,0,1)}
    (out/"immediate.json").write_bytes((json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
    for k,v in report.items():
        if k not in CODES:
            print(k,v)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
