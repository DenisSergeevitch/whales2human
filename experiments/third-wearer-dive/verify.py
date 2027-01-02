"""Second implementation. Join label intervals, then expand the independent dive table."""
from pathlib import Path
from fractions import Fraction as Q
import csv
import hashlib
import json

root=Path(__file__).resolve().parent


def read(name):
    with (root.parent/"inputs"/(name+".csv")).open(encoding="utf-8-sig",newline="") as src:
        it=csv.reader(src)
        next(it)
        return list(it)


def onsets(records):
    out=[]
    prev=None
    for start,end,state in sorted(records):
        if prev is not None:
            assert prev[1]==start
            if prev[2]!="descent" and state=="descent":
                out.append(start)
        prev=(start,end,state)
    return out


def controls(results,on,wear,chosen):
    pairs=[]
    for a in on["a"]:
        if a==chosen: continue
        if any(a-diff-120<wear[k][0] or a-near+120>=wear[k][1]
               for k,near,diff in [("a",0,0),("b",1438,1460),("c",4778,4802)]):
            pairs.append([a,"outside wear"])
            continue
        # Intersect the feasible intervals from the two extreme clock offsets.
        b=[s for s in on["b"] if a-1438-120<=s<=a-1460+120]
        c=[s for s in on["c"] if a-4778-120<=s<=a-4802+120]
        pairs.append([a,"unpaired" if not b else "eligible" if len(b)==1 else "multiple",b,c])
    assert results["controls"]==pairs
    return [r for r in pairs if r[1]=="eligible" and
            r[0]-1438+120<on["b"][-1]]


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (root/"inputs.sha256").read_text().splitlines():
        digest,name=line.split()
        with (root.parent/"inputs"/name).open("rb") as file:
            assert hashlib.file_digest(file,"sha256").hexdigest()==digest
    assert onsets([(1,3,"surface"),(3,5,"descent"),(5,6,"descent")])==[3]
    rows=read("S19A")
    a,b=Q(rows[2148][1]),Q(rows[2436][1])
    assert a==Q("21344.1275") and b==Q("19894.4135")
    assert len([r for r in read("coda-pairs") if r[:5]==["S19A","sw090a","2150","sw090b","2438"]])==1
    clocks={"A":(a-2,a+2),"B":(b-2,b+2),
            "C":(min(a-4796,b-3347),max(a-4784,b-3334)),
            "C_wide":(min(a-4800,b-3352),max(a-4780,b-3330))}
    wear={r[0][-1]:(int(r[1]),int(r[2])) for r in read("deployments") if r[0].startswith("sw15_090")}
    saved=json.loads((root/"results.json").read_text())
    labels=read("bouts")
    for method,idx in [("phase",3),("phase_b",5)]:
        sec={k:[(int(r[1]),int(r[2]),r[idx],r[7]) for r in labels if r[0]=="sw15_090"+k] for k in "abc"}
        starts={k:onsets([r[:3] for r in v]) for k,v in sec.items()}
        for name,(left,right) in clocks.items():
            k=name[0].lower()
            record=saved[method]["event"][name]
            assert sec[k][0][0]==wear[k][0] and sec[k][-1][1]==wear[k][1]
            assert wear[k][0]<=left-120 and right+120<wear[k][1]
            events=[r for r in sec[k] if r[0]<=right and r[1]>left]
            phases=sorted({r[2] for r in events})
            assert phases==record["phase"] and sorted({r[3] for r in events})==record["position"]
            assert list(map(float,[left,right]))==record["range"]
            prev=max(t for t in starts[k] if t<left)
            nxt=min(t for t in starts[k] if t>right)
            assert prev==record["previous"] and nxt==record["next"]
            if phases==["descent"] and right-prev<=120:
                assert record["status"]=="prior"
                assert all(r[2]=="descent" for r in sec[k] if r[0]<=right and r[1]>prev)
                assert [float(prev-right),float(prev-left)]==record["start_minus_mark"]
            else:
                assert "descent" not in phases and min(left-prev,nxt-right)>120
                assert record["status"]=="other" and record["start_minus_mark"] is None
        keep=controls(saved[method],starts,wear,saved[method]["event"]["A"]["previous"])
        print(method,"labels, clocks, onsets and controls verified. Quality-screened comparisons",keep)
    table=read("dives")
    case=json.loads((root/"pressure.json").read_text())
    starts={}
    for k,(lo,hi) in wear.items():
        ticks=bytearray(hi)
        for tag,i,j,m in table:
            if tag!="sw15_090"+k or float(m)<200: continue
            for t in range(int(i),int(j)):
                assert not ticks[t]
                ticks[t]=1
        starts[k]=[t for t in range(lo+1,hi) if ticks[t] and not ticks[t-1]]
        for name,(left,right) in clocks.items():
            if name[0].lower()!=k: continue
            rec=case["event"][name]
            assert all(ticks[t] for t in range(int(left),int(right)+1))
            i=int(left)
            while i>lo and ticks[i-1]: i-=1
            j=int(right)
            while j<hi and ticks[j]: j+=1
            n=ticks.index(1,j)
            assert [rec["start"],rec["end"],rec["next_start"]]==[i,j,n]
            assert rec["since_start"]==[float(left-i),float(right-i)]
            for field,y in [("until_end",j),("until_next",n)]:
                assert rec[field]==[float(y-right),float(y-left)]
            assert rec["nearby"]==[t for t in starts[k] if t>=left-120 and t<=right+120]
    usable=controls(case,starts,wear,case["event"]["A"]["start"])
    assert usable==case["exclude_final_B"]
    print("All pressure boundaries and controls verified. Quality-screened comparisons",usable)


if __name__=="__main__":
    main()
