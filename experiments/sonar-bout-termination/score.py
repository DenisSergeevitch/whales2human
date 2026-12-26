"""Fixed-time S160W bout termination comparison from the frozen plan."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import sys

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GROUP = {"241a":"241","241b":"241","243a":"243","244a":"244-245","245a":"244-245",
         "248b":"248","250a":"250","253b":"253","253c":"253","254a":"254",
         "255b":"255","255c":"255","255d":"255","259a":"259","259b":"259"}

def load(path):
    import rdata
    p = Path(path)
    if sha256(p.read_bytes()).hexdigest() != SHA:
        raise SystemExit("unexpected S160W input hash")
    raw = rdata.read_rda(p)
    m = raw["mtab"]
    base, expo = [bool(x) for x in raw["fitBool_baseline"]], [bool(x) for x in raw["fitBool_exposures"]]
    cols = {k:m[k].tolist() for k in ("datetime","ind","BUZZ_pres","state","TS","NS","SEL_max_incr")}
    tags = defaultdict(list)
    for i, ident in enumerate(cols["ind"]):
        name = str(ident).replace("sw19_", "")
        tags[name].append((round(cols["datetime"][i]), cols["BUZZ_pres"][i], str(cols["state"][i]),
                           "SON" if cols["SEL_max_incr"][i] > 0 else "NS" if bool(cols["NS"][i]) else
                           "BASE" if base[i] and not bool(cols["TS"][i]) and cols["SEL_max_incr"][i] <= 0 and not bool(cols["NS"][i]) else "OTHER",
                           float(cols["SEL_max_incr"][i])))
    for name in list(tags):
        if name not in GROUP:
            del tags[name]
        else:
            tags[name].sort(key=lambda r:r[0])
            first = next((i for i,r in enumerate(tags[name]) if r[3] in ("SON","NS")),len(tags[name]))
            tags[name] = [r[:3] + (("BASE" if j < first else "OTHER") if r[3] == "BASE" else (r[3] if r[3] != "BASE" else "OTHER"), r[4]) for j,r in enumerate(tags[name])]
    return tags

def contiguous(rows, a, b):
    return 0 <= a <= b < len(rows) and all(rows[i+1][0]-rows[i][0] == 60 for i in range(a,b))

def stop(rows, i):
    return any(contiguous(rows, j, j+4) and all(rows[k][1] == 0 for k in range(j,j+5)) for j in range(i,i+10))

def eligible_events(tags):
    out=[]
    for tag, rows in tags.items():
        i=0; order=0
        while i < len(rows):
            if rows[i][3] != "SON": i+=1; continue
            j=i+1
            while j < len(rows) and rows[j][3] == "SON": j+=1
            order += 1
            prev=rows[i-5:i] if i>=5 else []
            if (len(prev)==5 and contiguous(rows,i-5,i-1) and contiguous(rows,i,j-1)
                and i>0 and all(r[1] is not None for r in prev) and sum(r[1] or 0 for r in prev)>=1):
                # Restrict to T-478's already scorable episodes: >=20 same-stratum Baseline references.
                n=0
                for q in range(i):
                    if rows[q][3] != "BASE" or q<5 or not contiguous(rows,q-5,q): continue
                    h=rows[q-5:q]
                    if all(r[1] is not None for r in h) and min(2,sum(r[1] or 0 for r in h)) == min(2,sum(r[1] or 0 for r in prev)):
                        n+=1
                if n>=20 and contiguous(rows,i,i+13):
                    out.append((tag,order,i,stop(rows,i),rows[i-1][2],sum(r[1] or 0 for r in prev),rows[i][0]))
            i=j
    return out

def controls(tags, tag, state, count, event_time):
    rows=tags[tag]; out=[]
    for i in range(5,len(rows)-13):
        if not contiguous(rows,i-5,i+13): continue
        span=rows[i-5:i+14]
        if not all(r[3]=="BASE" and r[1] is not None for r in span): continue
        if sum(r[1] or 0 for r in rows[i-5:i]) != count or rows[i-1][2] != state: continue
        day=86400; d=abs((rows[i][0]-event_time)%day); d=min(d,day-d)
        if d>3600: continue
        out.append(stop(rows,i))
    return out

def main(path):
    tags=load(path); events=eligible_events(tags); by=defaultdict(list); detail=[]
    for tag,order,i,y,state,count,t in events:
        cs=controls(tags,tag,state,count,t)
        if not cs: detail.append((tag,order,"NO_MATCH",int(y),0)); continue
        diff=y-sum(cs)/len(cs); by[GROUP[tag]].append(diff)
        detail.append((tag,order,"SCORED",int(y),len(cs),sum(cs),round(diff,6)))
    groups={g:sum(v)/len(v) for g,v in by.items()}
    obs=sum(groups.values())/len(groups) if groups else float("nan")
    vals=list(groups.values()); signs=[sum(s*x for s,x in zip(ss,vals))/len(vals) for ss in product((-1,1),repeat=len(vals))] if vals else []
    p=sum(x>=obs-1e-12 for x in signs)/len(signs) if signs else float("nan")
    rng=random.Random(0); boots=[]
    for _ in range(10000):
        if vals: boots.append(sum(rng.choice(vals) for _ in vals)/len(vals))
    boots.sort(); lo=boots[int(.025*(len(boots)-1))] if boots else float("nan")
    loo=[sum(x for j,x in enumerate(vals) if j!=k)/(len(vals)-1) for k in range(len(vals)) if len(vals)>1]
    print("eligible_events",len(events),"groups",len(groups),"group_mean_RD",round(obs,6),"signflip_p",round(p,6),"boot95_lo",round(lo,6),"loo_range",(round(min(loo),6),round(max(loo),6)) if loo else None)
    for g in sorted(groups): print("GROUP",g,"n",len(by[g]),"RD",round(groups[g],6))
    for row in detail: print("EVENT",*row)
    print("verdict", "SUPPORTED_EXPLORATORY" if len(groups)>=6 and obs>=.20 and p<=.05 and lo>0 and loo and min(loo)>0 else "INCONCLUSIVE" if len(groups)<6 else "NOT_SUPPORTED")

if __name__ == "__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: score.py Supplementary_data.Rdata")
    main(sys.argv[1])
