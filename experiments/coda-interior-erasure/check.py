"""Independent scalar recount of the frozen sample and all year summaries."""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
import numpy as np

def load(path):
    assert hashlib.sha256(open(path,"rb").read()).hexdigest()=="53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    raw=list(csv.DictReader(open(path,encoding="utf-8-sig")));counts=Counter(int(r["codaNUM2018"]) for r in raw)
    rows=[]
    for r in raw:
        try:
            k=int(r["codaNUM2018"]);n=int(r["nClicks"])
            if k not in range(1,4931) or counts[k]!=1 or n not in range(4,11) or "NOISE" in r["CodaType"].upper():continue
            y=datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").year
            a=[float(r["ICI"+str(j)]) for j in range(1,n)]
            if any(not math.isfinite(x) or x<.015 for x in a):continue
            total=math.fsum(a)
            if total<=0:continue
            s=[x/total for x in a]
            erase=int(hashlib.sha256(str(k).encode()).hexdigest()[:8],16)%(n-2)
            rows.append((k,y,n,s,erase))
        except (ValueError,TypeError,KeyError):continue
    return sorted(rows)

def damaged(a,j):return a[:j]+[a[j]+a[j+1]]+a[j+2:]

def decoder(rows,q,shuffle):
    key,year,n,a,erase=q;z=damaged(a,erase)
    best=None;prediction=None;where=None
    for k,y,v,b,unused in rows:
        if y==year or v!=n:continue
        # Apply the identical seeded permutation to integer indices; independent arithmetic.
        if shuffle:b=[b[i] for i in np.random.default_rng(20261227+k).permutation(len(b))]
        for j in range(n-2):
            c=damaged(b,j)
            d=math.fsum((u-v)**2 for u,v in zip(z,c))
            index=(d,k,j)
            if best is None or index<best:
                best=index;where=j;prediction=math.fsum(z[:j])+z[j]*b[j]/(b[j]+b[j+1])
    return prediction,int(where==erase)

def main(path,casesfile,resultfile):
    rows=load(path);cases=json.load(open(casesfile));public=json.load(open(resultfile))
    by=defaultdict(list)
    for r in cases:by[r["year"]].append(r)
    assert len({r["id"] for r in cases})==len(rows)==len(cases)==public["primary"]["n"]
    groups=defaultdict(list)
    for r in rows:groups[(r[1],r[2])].append(r)
    lookup={r["id"]:r for r in cases};maxdiff=0.;locdiff=0;checked=0;disagreements=[]
    for g in sorted(groups)[:20]:
        q=groups[g][0];k,y,n,a,j=q;z=damaged(a,j);truth=math.fsum(a[:j+1])
        mid=max(range(len(z)),key=z.__getitem__);b=math.fsum(z[:mid])+z[mid]/2
        p,hit=decoder(rows,q,False);d,dhit=decoder(rows,q,True)
        v=[abs(b-truth),abs(p-truth),abs(d-truth)]
        expected=lookup[k];error=max(abs(a-b) for a,b in zip(v,expected["err"]))
        loc=int([int(mid==j),hit,dhit]!=expected["loc"])
        if error>1e-10 or loc:disagreements.append({"stratum":list(g),"max_error":error,"location_diff":loc})
        maxdiff=max(maxdiff,error);locdiff+=loc;checked+=1
    # aggregate independent arithmetic over private full case table, never publish row IDs
    reconstructed=[]
    for y,rs in sorted(by.items()):
        avg=[math.fsum(r["err"][j] for r in rs)/len(rs) for j in range(3)]
        assert len(rs)==public["primary"]["breakdown"][str(y)]["n"]
        assert max(abs(x-z) for x,z in zip(avg,public["primary"]["breakdown"][str(y)]["normalized_mae"]))<1e-12
        reconstructed.append(avg)
    mae=[math.fsum(row[j] for row in reconstructed)/len(reconstructed) for j in range(3)]
    assert max(abs(x-z) for x,z in zip(mae,public["primary"]["mae"]))<1e-12
    print(json.dumps({"eligible":len(rows),"independent_sample":checked,"max_error_diff":maxdiff,
                      "location_disagreements":locdiff,"disagreements":disagreements,
                      "reconstructed_mae":mae,"status":"PASS" if not disagreements else "CHECK_DISAGREEMENTS"},indent=2))
if __name__=="__main__":main(*sys.argv[1:])
