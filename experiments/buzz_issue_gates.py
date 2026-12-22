"""Audit past-only issuance against #1038's retrospective cohort."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
import numpy as np
from buzz_time_direction import PAIRS, get_sequence, contiguous, select, fit, weights_mse
from buzz_rdx import read_table

PINS = {"buzz_time_direction.py":"68d9d9d26dce7dafd4e06351b5fa9f8e4968f40bacfd968fd6e3f21719769fa1",
        "buzz_rdx.py":"eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b"}
MODELS = ("own", "joint", "past", "rotated", "last", "zero")

def check_pins():
    for name, sha in PINS.items():
        assert hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() == sha

def issue(B, A, j):
    """No later recipient or donor interval is consulted here."""
    t = B["datetime"][j]
    b, a = B["depth_first"], A["depth_first"]
    if not contiguous(B, j-4, j):
        return "B_past_coverage", None
    if not np.all(B["valid"][j-4:j]) or not np.isfinite(b[j]):
        return "B_past_invalid", None
    s = int(np.searchsorted(A["datetime"], t-120, side="right")-1)
    if not (0 <= s < len(a) and t-180 < A["datetime"][s] <= t-120
            and contiguous(A, s-3, s+1)):
        return "A_past_coverage", None
    if not np.all(A["valid"][s-3:s+1]) or not np.isfinite(a[s+1]):
        return "A_past_invalid", None
    gap = a[s+1]-b[j]
    if min(a[s+1], b[j]) < 100:
        return "shallow", None
    if abs(gap) < 50:
        return "depth_gap", None
    d = int(np.sign(gap))
    b1 = d*(b[j]-b[j-1])
    a1 = d*(a[s+1]-a[s])
    own = [b[j], d, b1, d*(b[j]-b[j-2]), d*(b[j]-b[j-4]), abs(b1),
           B["BUZZ_pres"][j-1], np.mean(B["BUZZ_pres"][j-3:j]), np.mean(B["fluken"][j-3:j])]
    own += [B[k][j-1] for k in ("DW_2h","UPAS_2h","TS")]
    joint = own+[a[s+1], abs(gap), a1, d*(a[s+1]-a[s-1]), d*(a[s+1]-a[s-3]), abs(a1),
                 A["BUZZ_pres"][s-1], np.mean(A["BUZZ_pres"][s-3:s]), np.mean(A["fluken"][s-3:s])]
    joint += [A[k][s] for k in ("DW_2h","UPAS_2h","TS")]
    h = int(np.searchsorted(B["datetime"], A["datetime"][s], side="right")-1)
    assert h>=j-3 and h<=j-2
    return "issued", dict(Brow=int(B["row"][j]), Prow=int(A["row"][s]), t=float(t),
                          direction=d, past=int(A["BUZZ_pres"][s]), own=np.array(own),
                          joint=np.array(joint), last=b1, zero=0, s=s,
                          pre_cue=d*(b[h]-b[h-1]), lead=t-A["datetime"][s]-60)

def truncated(seq, end):
    ans = {k:v[:end+1].copy() for k,v in seq.items()}
    for k in ("valid", "baseline", "BUZZ_pres", "fluken", "DW_2h", "UPAS_2h", "TS"):
        ans[k][-1] = 0 if k in ("valid","baseline") else np.nan
    return ans

def exclusion(B,A,j,s,t):
    """Nonexclusive reasons the original retrospective gate rejects a scored row."""
    reasons=[]
    if not B["valid"][j]: reasons.append("B_t_invalid")
    if not B["valid"][j+1]: reasons.append("B_next_invalid")
    f = int(np.searchsorted(A["datetime"],t+120,side="left"))
    if not (f<len(A["row"]) and t+120<=A["datetime"][f]<t+180):
        reasons.append("A_future_absent")
    elif not contiguous(A,s-3,f+1):
        reasons.append("A_future_gap")
    elif not np.all(A["valid"][s+1:f+2]):
        reasons.append("A_future_invalid")
    return reasons

def key(e):
    return e["Brow"]

def collect(table):
    issued, gates = [], {}
    old,_ = select(table)
    oldby = {key(e):e for e in old}
    for pair,tags in PAIRS.items():
        for bt,at in (tags,tags[::-1]):
            B,A = get_sequence(table,bt),get_sequence(table,at)
            c=gates[pair,bt]=Counter()
            for j,t in enumerate(B["datetime"]):
                c["candidate"]+=1
                gate,e=issue(B,A,j)
                c[gate]+=1
                if e is None: continue
                # All future rows removed, the two endpoint interval marks blanked.
                _,prefix=issue(truncated(B,j),truncated(A,e["s"]+1),j)
                assert prefix is not None
                for field in ("own","joint","past","direction","Prow","Brow","last","pre_cue"):
                    np.testing.assert_array_equal(e[field],prefix[field])
                e.update(pair=pair,recipient=bt,donor=at,Bnext=None,y=None,old=False,
                         baseline_t=int(B["baseline"][j]),reasons="")
                issued.append(e)
                if not contiguous(B,j,j+1) or not np.isfinite(B["depth_first"][j+1]):
                    c["censored"]+=1
                    continue
                e.update(Bnext=int(B["row"][j+1]),y=e["direction"]*(B["depth_first"][j+1]-B["depth_first"][j]))
                c["scored"]+=1
                excluded=exclusion(B,A,j,e["s"],t)
                e["reasons"]=";".join(excluded)
                e["old"]=key(e) in oldby
                assert e["old"] == (not excluded)
                if e["old"]:
                    parent=oldby[key(e)]
                    for field in ("pair","recipient","donor","Brow","Bnext","Prow","direction","past","y","last","own","joint"):
                        np.testing.assert_array_equal(e[field],parent[field])
                    e["future"]=parent["future"]
                else:
                    for reason in excluded: c["reason_"+reason]+=1
                c["old" if e["old"] else "new"]+=1
    assert {key(e) for e in issued if e["old"]}==set(oldby)
    return issued,gates

def forecast(trainset,testset,prefix, future=False):
    slopes={}
    for pair in PAIRS:
        tr=[e for e in trainset if e["pair"]!=pair]
        te=[e for e in testset if e["pair"]==pair]
        assert tr and te
        for model in ("own","joint","past") + (("future",) if future else ()):
            modeltest=[e for e in te if model!="future" or e["old"]]
            predictor,beta=fit(tr,model)
            if model=="past":
                slopes[pair]=float(beta[-1])
            for e in modeltest:
                e[prefix+model]=predictor(e)
            if model=="past":
                for recipient in PAIRS[pair]:
                    seq=sorted([e for e in te if e["recipient"]==recipient],key=lambda e:e["t"])
                    for e,nxt in zip(seq,seq[1:]+seq[:1]):
                        e[prefix+"rotated"]=predictor({**e,"past":nxt["past"]})
        for e in te:
            e[prefix+"last"]=e["last"]; e[prefix+"zero"]=0
    return slopes

def rms(rows,prefix,models=MODELS):
    return {m:float(np.sqrt(weights_mse(rows,prefix+m))) for m in models}

def summary(rows,prefix,models=MODELS):
    r=rms(rows,prefix,models)
    gain=1-r["past"]/r["joint"]
    print(prefix,len(rows)," ".join(f"{m}={x:.8f}" for m,x in r.items()),f"gain={gain:.8f}")
    return r,gain

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--details",type=Path,required=True)
    args=parser.parse_args()
    check_pins()
    issued,gates=collect(read_table(args.data))
    scored=[e for e in issued if e["y"] is not None]
    old=[e for e in scored if e["old"]]
    new=[e for e in scored if not e["old"]]
    baseline=[e for e in scored if e["baseline_t"]==1]
    for k,c in gates.items(): print("gates",k,dict(c))
    for pair in PAIRS:
        for recipient in PAIRS[pair]:
            for cue in (0,1):
                group=[e for e in issued if e["recipient"]==recipient and e["past"]==cue]
                print("support",pair,recipient,cue,len(group),sum(e["y"] is not None for e in group),
                      sum(e["old"] for e in group),
                      "mean previous/pre-cue", float(np.mean([e["last"] for e in group])),
                      float(np.mean([e["pre_cue"] for e in group])))
    print("issued scored old new baseline",len(issued),len(scored),len(old),len(new),len(baseline))
    print("past lead range",min(e["lead"] for e in issued),max(e["lead"] for e in issued))
    # Separate old-model rotations on old set versus all set.
    oldslopes=forecast(old,old,"old_",True)
    allslopes=forecast(scored,scored,"all_")
    forecast(old,scored,"transfer_")
    bslopes=forecast(baseline,baseline,"baseline_")
    print("slopes",oldslopes,allslopes,bslopes)
    print("POOLED parent replay"); ro,go=summary(old,"old_",MODELS+("future",))
    print("POOLED enlarged"); ra,ga=summary(scored,"all_")
    print("COHORT comparisons")
    for rows in (old,new,scored):
        summary(rows,"all_"); summary(rows,"transfer_")
    print("Baseline at t sensitivity"); summary(baseline,"baseline_")
    wins=0; support=[]
    for pair in PAIRS:
        for recipient in PAIRS[pair]:
            g=[e for e in scored if e["recipient"]==recipient]
            print("RECIPIENT",pair,recipient); summary(g,"all_")
        rows=[e for e in scored if e["pair"]==pair]
        print("PAIR",pair); _,g=summary(rows,"all_")
        summary([e for e in old if e["pair"]==pair],"old_",MODELS+("future",))
        if g>0: wins+=1
        p=sum(e["past"] for e in rows)
        support.append(len(rows)>=30 and min(p,len(rows)-p)>=5)
    largest=max(PAIRS,key=lambda p:sum(e["pair"]==p for e in scored))
    print("OMIT",largest); _,gdrop=summary([e for e in scored if e["pair"]!=largest],"all_")
    # Leave-one-pair-out aggregation range, no refit: dependency-sensitive descriptive bound.
    print("pair omission gain range")
    print([1-rms([e for e in scored if e["pair"]!=p],"all_")["past"]/
             rms([e for e in scored if e["pair"]!=p],"all_")["joint"] for p in PAIRS])
    print("eligibility share / gain difference / sign",len(new)/len(scored),ga-go,np.sign(ga)!=np.sign(go))
    print("material",len(new)/len(scored)>=.10 or abs(ga-go)>=.01 or np.sign(ga)!=np.sign(go))
    candidate=(all(support) and ga>=.05 and ra["past"]<min(ra[m] for m in ("own","last","rotated","zero"))
               and wins>2 and sum(x>0 for x in allslopes.values())>2 and gdrop>0)
    print("candidate",candidate,"support",support,"wins",wins)
    worst=max(new,key=lambda e:(e["all_past"]-e["y"])**2-(e["all_joint"]-e["y"])**2)
    print("worst new",{k:worst[k] for k in ("pair","recipient","Brow","Prow","Bnext","past","y","all_joint","all_past","reasons")})
    fields=sorted({k for e in issued for k in e if k not in ("own","joint","s")})
    fields+=["own","joint"]
    with args.details.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        for e in issued:
            writer.writerow({**e,"own":";".join(map(str,e["own"])),"joint":";".join(map(str,e["joint"]))})

if __name__=="__main__":
    main()
