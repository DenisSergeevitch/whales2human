"""Case scores, pairing, landmark and negative controls for skipped.py."""
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import median, mean
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import skipped as core


def matches(group, mode):
    candidates = []
    for case in group:
        if case["kind"]!="skip":
            continue
        for ctrl in group:
            if ctrl["kind"]!="on" or ctrl["rec"]!=case["rec"] or ctrl["nb"]==case["nb"]:
                continue
            if mode!="main" and (case["ar"],case["br"])!=(ctrl["ar"],ctrl["br"]):
                continue
            if mode!="deadline" and ctrl["na"]==case["na"]:
                continue
            parts=[abs(case[k]-ctrl[k])/case["pa" if k=="pa" else "pb"] for k in ("pa","pb","lag")]
            if max(parts)<=.25:
                candidates.append((sum(parts),case["b"],ctrl["b"],case["rec"],case,ctrl))
    used=set()
    selected=[]
    for cost,b,c,rec,case,ctrl in sorted(candidates):
        keys = ("nb",) if mode=="deadline" else ("na","nb")
        ids={(rec,r[k]) for r in (case,ctrl) for k in keys}
        if used.intersection(ids):
            continue
        used.update(ids)
        selected.append((case,ctrl))
    return selected


def effect(pairs, group, title, mode, outputs):
    if not pairs:
        print(title,mode,"no matches")
        return
    bydate=defaultdict(list)
    for u,v in pairs:
        delta=u["delay"]-v["delay"]
        outputs.append(dict(analysis=title,mode=mode,day=u["day"],rec=u["rec"],case=u["b"],
                            control=v["b"],a_role=u["ar"],a_control=v["ar"],case_delay=u["delay"],
                            control_delay=v["delay"],delta=delta))
        bydate[u["day"]].append(delta)
    vals=[mean(v) for v in bydate.values()]
    diff=mean(vals)
    tail=mean(int(sum(x*y for x,y in zip(s,vals))>=sum(vals)-1e-10)
              for s in product([-1,1],repeat=len(vals)))
    omitted=[(sum(vals)-x)/(len(vals)-1) for x in vals] if len(vals)>1 else []
    print(title,mode,len(pairs),len(vals),"mean",round(diff,5),"tail",round(tail,5),
          "date",[(k,round(mean(v),5)) for k,v in bydate.items()],"omit",[round(x,4) for x in omitted])
    if mode!="main":
        return
    # Mean contrast over every non-zero rotation, separately in each REC.
    # Rotate standardized and clipped signed errors preserving each B series' order.
    shifts=defaultdict(list)
    for u,v in pairs:
        block=sorted([r for r in group if r["rec"]==u["rec"]],key=lambda r:r["B"])
        i,j=block.index(u),block.index(v)
        dist=[block[(i+k)%len(block)]["delay"]-block[(j+k)%len(block)]["delay"]
              for k in range(1,len(block))]
        shifts[u["day"]].append(mean(dist))
    print("nonzero rotations",round(mean(mean(v) for v in shifts.values()),5))


def enrich(path, blocks):
    rows=[]
    for raw in csv.DictReader(path.open()):
        r = dict(raw)
        for k in "A B pa pb lag start_slot end_slot dueA dueB rb ra nextA nextB errorA errorB delay keep wait adjust follow".split():
            r[k]=float(r[k]) if r[k] else None
        for k in "a b ar br na nb strict past before distinct opportunity collision dual bad".split():
            r[k]=int(float(r[k])) if r[k] else None
        r["kind"]=r["exposure"]
        b=blocks[r["rec"]][r["b"]]
        r["future"]=int(r["start_slot"]>b.t/core.S)
        r["after"]=int(r["start_slot"]>b.end/core.S)
        rows.append(r)
    return rows


def deadline(group):
    # Reconstruct the information set at 1.2 periods after A. Return marks later
    # than the deadline cannot change A's classification or influence inclusion.
    data=[]
    for r in group:
        if r["bad"] or r["dual"] or r["collision"]:
            continue
        t=r["end_slot"]
        if r["dueB"]<t+.25 or (r["nextB"] is not None and r["nextB"]<=t):
            continue
        on=r["nextA"] is not None and r["nextA"]<=t
        if on and (r["astatus"]!="good" or r["exposure"]!="on"):
            continue
        data.append(dict(r,kind="on" if on else "skip",
                         decision=t,b_hit=int(r["rb"]<=1.2) if r["bstatus"]=="good" else None))
    return data


def summaries(path,blocks):
    forecasts=enrich(path/"forecast.csv",blocks)
    outputs,tests,counts=[],[],[]
    scored=[r for r in forecasts if r["status"]=="score"]
    def events(data):
        return dict(n=len(data),bon=sum(r["response"]=="on" for r in data),
            before=sum(r["before"] for r in data),strict=sum(r["strict"] for r in data),
            clear=sum(r["after"] for r in data),dates=len({r["day"] for r in data}))
    for src,direction in product(("S19A","S04"),("to_wearer","from_wearer")):
        title=src+" "+direction
        group=[r for r in scored if r["source"]==src and r["direction"]==direction]
        print(title,len(group),"A on",sum(r["exposure"]=="on" for r in group),
              "B on",sum(r["response"]=="on" for r in group))
        for kind in ("skip","on","late","early","long"):
            hit=[r for r in group if r["exposure"]==kind]
            if not hit:
                continue
            for day in ["all"]+sorted({r["day"] for r in hit}):
                sub=[r for r in hit if day=="all" or r["day"]==day]
                a=dict(source=src,direction=direction,day=day,kind=kind,**events(sub))
                if kind in ("skip","late"):
                    for key in ("keep","adjust","wait","follow"):
                        vals=[r[key] for r in sub]
                        a[key+"_mae"],a[key+"_median"]=mean(vals),median(vals)
                counts.append(a)
                if day=="all" and kind in ("skip","late"):
                    print(kind,events(sub),{k:round(x,3) for k,x in a.items() if k.endswith("_mae")})
        for mode in ("main","same"):
            effect(matches(group,mode),group,title,mode,outputs)
        dg=deadline([r for r in forecasts if r["source"]==src and r["direction"]==direction])
        tests.extend(dg)
        for strict in (False,True):
            subset=[r for r in dg if not strict or r["after"]]
            print("deadline",strict,Counter((r["kind"],r["b_hit"]) for r in subset),
                  "A outstanding",Counter(r["exposure"] for r in subset if r["kind"]=="skip"))
            good=[r for r in subset if r["bstatus"]=="good"]
            effect(matches(good,"deadline"),good,title+(" clear" if strict else " full"),"deadline",outputs)
    core.save(path/"matches.csv",outputs)
    core.save(path/"rates.csv",counts)
    core.save(path/"landmarks.csv",tests)
    core.save(path/"cases.csv",[r for r in scored if r["exposure"]=="skip"])


if __name__=="__main__":
    d,m,o=map(Path,sys.argv[1:])
    blocks={g[0].rec:{x.uid:x for x in g} for g in core.read(d,m)}
    summaries(o/"primary",blocks)
    core.main(d,m,o/"short",2)
    summaries(o/"short",blocks)
