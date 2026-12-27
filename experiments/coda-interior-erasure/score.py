"""One deliberately erased interior click; see frozen plan. Python + NumPy."""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
import numpy as np

EXPECTED="53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

def parse(path):
    assert hashlib.sha256(open(path,"rb").read()).hexdigest()==EXPECTED
    with open(path,encoding="utf-8-sig",newline="") as f:raw=list(csv.DictReader(f))
    nums=Counter()
    for r in raw:
        try: nums[int(r["codaNUM2018"])]+=1
        except ValueError: pass
    flow=Counter(raw=len(raw)); rows=[]
    for r in raw:
        try:
            k=int(r["codaNUM2018"])
            if not 1<=k<=4930:continue
            flow["historical"]+=1
            if nums[k]!=1:continue
            flow["unique_key"]+=1
            day=datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y")
            n=int(r["nClicks"])
            if not 4<=n<=10 or "NOISE" in r["CodaType"].upper():continue
            a=np.array([float(r["ICI"+str(j)]) for j in range(1,n)])
            if not np.all(np.isfinite(a)) or np.any(a<.015) or a.sum()<=0:continue
            dur=float(a.sum()); a=a/dur
            pos=int(hashlib.sha256(str(k).encode()).hexdigest()[:8],16)%(n-2)
            unit=r["Unit"].strip()
            rows.append((k,day.year,n,unit,a,dur,pos))
        except (ValueError,TypeError,KeyError):continue
    flow["eligible"]=len(rows)
    return sorted(rows),dict(flow)

def merged(a,p):
    return np.r_[a[:p],a[p]+a[p+1],a[p+2:]]

def template(train,decoy):
    X=[]; idx=[]; frac=[]
    for k,y,n,u,a,d,p in train:
        if decoy:a=np.random.default_rng(20261227+k).permutation(a)
        for j in range(n-2):
            X.append(merged(a,j));idx.append(j);frac.append(a[j]/(a[j]+a[j+1]))
    return np.array(X),np.array(idx),np.array(frac)

def decode(train,test):
    out=[]
    for n in sorted(set(r[2] for r in test)):
        tr=[r for r in train if r[2]==n];te=[r for r in test if r[2]==n]
        if not tr:continue
        X,J,F=template(tr,False);Xd,Jd,Fd=template(tr,True)
        for offset in range(0,len(te),32):
            batch=te[offset:offset+32]
            Z=np.stack([merged(r[4],r[6]) for r in batch])
            i=np.argmin(((Z[:,None,:]-X[None,:,:])**2).sum(axis=2),axis=1)
            idc=np.argmin(((Z[:,None,:]-Xd[None,:,:])**2).sum(axis=2),axis=1)
            for q,(k,y,n,u,a,d,p) in enumerate(batch):
                z=Z[q]; base=int(np.argmax(z));truth=float(a[:p+1].sum())
                choices=[(base,.5),(int(J[i[q]]),float(F[i[q]])),(int(Jd[idc[q]]),float(Fd[idc[q]]))]
                err=[abs(float(z[:j].sum())+f*float(z[j])-truth) for j,f in choices]
                out.append({"id":k,"year":y,"n":n,"unit":u,"index":p+1,"duration":d,
                            "err":err,"loc":[int(j==p) for j,f in choices]})
    return out

def summary(cases,field):
    by=defaultdict(list)
    for r in cases:by[r[field]].append(r)
    means=[]; components={}
    for g,rs in sorted(by.items()):
        e=np.array([r["err"] for r in rs]);d=np.array([r["duration"] for r in rs])
        loc=np.array([r["loc"] for r in rs])
        vals=e.mean(axis=0);means.append(vals)
        components[str(g)]={"n":len(rs),"normalized_mae":vals.tolist(),"ms_mae":(1000*e*d[:,None]).mean(axis=0).tolist(),"position_accuracy":loc.mean(axis=0).tolist(),"hit_5pct":(e<=.05).mean(axis=0).tolist()}
    a=np.array(means)
    gain=a[:,0]-a[:,1];d=a[:,2]-a[:,1];mae=a.mean(axis=0)
    rng=np.random.default_rng(20261228);boot=rng.integers(0,len(a),(10000,len(a)))
    return {"n":len(cases),"groups":len(a),"mae":mae.tolist(),"gain":float(gain.mean()),
            "gain_percent":float(100*gain.mean()/mae[0]),"gain_ci":np.quantile(gain[boot].mean(axis=1),[.025,.975]).tolist(),
            "decoy_gain_percent":float(100*d.mean()/mae[2]),"decoy_ci":np.quantile(d[boot].mean(axis=1),[.025,.975]).tolist(),
            "positive_groups":int(sum(gain>0)),"min_leave_one_gain":float(min((gain.sum()-gain)/(len(gain)-1))) if len(gain)>1 else None,
            "breakdown":components}

def main(path,raw_case_path):
    rows,flow=parse(path)
    cases=[]
    for y in sorted(set(r[1] for r in rows)):
        cases.extend(decode([r for r in rows if r[1]!=y],[r for r in rows if r[1]==y]))
    primary=summary(cases,"year")
    counts=Counter(r[3] for r in rows if r[3] and r[3].lower() not in ("unknown","na","nan","0"))
    eligible=[r for r in rows if counts[r[3]]>=10]
    sensitivity=[]
    for u in sorted(set(r[3] for r in eligible)):
        sensitivity.extend(decode([r for r in eligible if r[3]!=u],[r for r in eligible if r[3]==u]))
    units=summary(sensitivity,"unit")
    result={"input_sha256":EXPECTED,"eligibility":flow,"primary":primary,"leave_unit_out":units,
            "by_n":summary(cases,"n")["breakdown"],"by_erased_index":summary(cases,"index")["breakdown"]}
    gates={"support":primary["n"]>=1000 and primary["groups"]>=4,
           "gain":primary["gain_percent"]>=20 and primary["gain_ci"][0]>0,
           "positive_years":primary["positive_groups"]>=math.ceil(2*primary["groups"]/3),
           "order_control":primary["decoy_gain_percent"]>=10 and primary["decoy_ci"][0]>0}
    result["gates"]=gates;result["verdict"]="OPERATIONAL_RECOVERY_SUPPORTED" if all(gates.values()) else ("UNDER_SUPPORTED" if not gates["support"] else "NOT_SUPPORTED")
    result["numpy"]=np.__version__;result["python"]=sys.version.split()[0]
    with open(raw_case_path,"w") as f:json.dump(cases,f)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__":main(*sys.argv[1:])
