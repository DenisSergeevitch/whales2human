"""Independent exact-rational DP check of the frozen audit-budget plan."""
import hashlib,json,sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
HASHES=("13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b",
        "1c60efa4597d2e386c91bfef8e28c0425d4c227face612e39de200c4e150db8c")
def parse(path,sha):
    v=Path(path).read_bytes();assert hashlib.sha256(v).hexdigest()==sha
    return json.loads(v,parse_float=F)
def max_sums(vals):
    """Knapsack DP: exact maximum sum for each subset size, no sorting."""
    dp=[F(0)]
    for value in vals:
        nxt=dp+[dp[-1]+value]
        for k in range(1,len(dp)):
            nxt[k]=max(dp[k],dp[k-1]+value)
        dp=nxt
    return dp
def check(bp,xp,rp):
    b,x=[parse(p,h) for p,h in zip((bp,xp),HASHES)]
    r=json.load(open(rp));cc={v["anchor"]:v for v in b["case_predictions"]}
    links={v["anchor"]:v for v in x["tolerances"]["1.0"]["cases"]}
    assert set(cc)==set(links) and len(cc)==45
    biggest=b["largest_date"]
    sets={k:{} for k in ("union","both","retained")}
    for a,v in cc.items():
        t=links[a];assert (v["y"],v["date"],v["status"])==(t["old_h"],t["date"],t["status"])
        observed={z for z in (v["y"],t["h"]) if z is not None}
        if len(observed)!=1:continue
        label=observed.pop();sets["union"][a]=label
        if v["y"] is not None and t["h"] is not None:sets["both"][a]=label
        if v["status"]=="retained":sets["retained"][a]=label
    assert r["pool_sizes"]=={k:len(v) for k,v in sets.items()}
    err=0.;checked=0;minima={}
    def close(a,g):
        nonlocal err,checked
        delta=abs(float(a)-g);err=max(err,delta);checked+=1
        assert delta<1e-10,(a,g)
    for rs in ("0.00","0.02"):
        ratio=F(rs);q=[];bases=[]
        for dropped in (False,True):
            eligible=[a for a,v in cc.items() if not dropped or v["date"]!=biggest]
            n=Counter(cc[a]["date"] for a in eligible);d={};bm=F(0)
            for a in eligible:
                v=cc[a];w=F(2,len(n)*n[v["date"]])
                losses=[(w*(v["p0"]-h)**2,w*(v["p1"]-h)**2) for h in (0,1)]
                d[a]=[(1-ratio)*l0-l1 for l0,l1 in losses];bm+=min(l0 for l0,_ in losses)
            q.append(d);bases.append(bm)
        for name,labels in sets.items():
            low=[sum(min(pair) for pair in d.values()) for d in q]
            # Lifts for largest and other strata, full objective.
            group={True:[],False:[]}
            for a,y in labels.items():group[cc[a]["date"]==biggest].append(max(F(0),q[0][a][y]-q[0][a][1-y]))
            ls,ns=[max_sums(group[z]) for z in (True,False)]
            lm,nm=[max(group[z],default=F(0)) for z in (True,False)]
            scale=F(len({v["date"] for v in cc.values()}),len({v["date"] for v in cc.values()})-1)
            assert all(q[1][a][i]==scale*q[0][a][i] for a in q[1] for i in (0,1))
            def direct(chosen,allow,table):
                # Sum worst unknown contributions; explicitly consider each possible single verified flip.
                chosen={a:y for a,y in chosen.items() if a in table}
                base=sum(table[a][chosen[a]] if a in chosen else min(v) for a,v in table.items())
                vals=[base]
                if allow:
                    for a,y in chosen.items():vals.append(base-table[a][y]+table[a][1-y])
                return min(vals)
            for allow in (0,1):
                key=f"{name}/{rs}/{allow}";actual=r["results"][key];assert actual["pool"]==len(labels)
                for i,d in enumerate(q):
                    close(bases[i],actual["base_min"][i]);close(low[i],actual["all_free"][i])
                    close(direct({a:sets["union"][a] for a in (2734,3557)},allow,d),actual["two_influential"][i])
                    close(direct(labels,allow,d),actual["all_pool"][i])
                first=None
                for k in range(len(labels)+1):
                    possibilities={}
                    for kl in range(max(0,k-(len(ns)-1)),min(k,len(ls)-1)+1):
                        kn=k-kl;full=low[0]+ls[kl]+ns[kn];drop=low[1]+scale*ns[kn]
                        if allow:
                            full-=max(lm if kl else F(0),nm if kn else F(0))
                            if kn:drop-=scale*nm
                        possibilities[kl]=(full,drop)
                    best=max(min(pair) for pair in possibilities.values());got=actual["curve"][k]
                    assert got["k"]==k
                    close(best,got["bottleneck"])
                    pair=possibilities[got["largest"]]
                    close(pair[0],got["lower"][0]);close(pair[1],got["lower"][1])
                    if first is None and best>F("0.000000000001"):first=k
                assert first==(actual["first"]["k"] if actual["first"] else None)
                if first is not None:
                    got=actual["first"];ids=got["anchors"];assert len(set(ids))==len(ids)==first and set(ids)<=set(labels)
                    assert sum(cc[a]["date"]==biggest for a in ids)==got["largest"]
                    for i,table in enumerate(q):close(direct({a:labels[a] for a in ids},allow,table),got["lower"][i])
                minima[key]=first
    assert r["verified"]==0 and r["known_mapped_complete"]==x["audio_placement"]["full"]==0
    print(json.dumps({"exact_dp_minima":minima,"max_absolute_error":err,"checks":checked,
                      "cases":len(cc),"pool_sizes":r["pool_sizes"],"verdict":"all match"},
                     indent=2,sort_keys=True))
if __name__=="__main__":check(*sys.argv[1:])
