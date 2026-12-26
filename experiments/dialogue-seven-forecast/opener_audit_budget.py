"""T-2937: exact conditional acoustic verification budget (no new labels)."""
import hashlib,json,math,sys
from collections import Counter
from pathlib import Path
B="13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b"
X="1c60efa4597d2e386c91bfef8e28c0425d4c227face612e39de200c4e150db8c"
TOL=1e-12
def read(path,sha):
    data=Path(path).read_bytes();assert hashlib.sha256(data).hexdigest()==sha
    return json.loads(data)
def inputs(bp,xp):
    b,x=read(bp,B),read(xp,X)
    rows=b["case_predictions"];cross={r["anchor"]:r for r in x["tolerances"]["1.0"]["cases"]}
    assert len(rows)==len(cross)==45
    labels={};both=set();retained=set()
    for row in rows:
        a=row["anchor"];r=cross[a];old=row["y"];new=r["h"]
        assert row["date"]==r["date"] and row["status"]==r["status"] and old==r["old_h"]
        assert old in (None,0,1) and new in (None,0,1)
        if old is not None and new is not None:
            if old!=new:continue
            both.add(a)
        if old is None and new is None:continue
        labels[a]=new if old is None else old
        if row["status"]=="retained":retained.add(a)
    assert set(labels)>=both and set(labels)>=retained
    return rows,labels,{"union":set(labels),"retained":retained,"both":both},b["largest_date"],x["audio_placement"]
def objective(rows,labels,r,omit=None):
    c=Counter(z["date"] for z in rows if z["date"]!=omit);q={};base={}
    for z in rows:
        if z["date"]==omit:continue
        a=z["anchor"];w=2/(len(c)*c[z["date"]]);p0,p1=z["p0"],z["p1"]
        base[a]=min(w*(p0-y)**2 for y in (0,1))
        q[a]=tuple(w*((1-r)*(p0-y)**2-(p1-y)**2) for y in (0,1))
    low=math.fsum(min(v) for v in q.values());d={a:q[a][y]-min(q[a]) for a,y in labels.items() if a in q}
    loss={a:max(0,d[a]-(q[a][1-y]-min(q[a]))) for a,y in labels.items() if a in q}
    return dict(low=low,lift=d,loss=loss,base_min=math.fsum(base.values()))
def lower(obj,selected,flip):
    ds=math.fsum(obj["lift"].get(a,0) for a in selected)
    loss=max((obj["loss"].get(a,0) for a in selected),default=0) if flip else 0
    return obj["low"]+ds-loss
def run(rows,labels,pool,largest,r,flip):
    a,b=(objective(rows,labels,r),objective(rows,labels,r,largest))
    date={z["anchor"]:z["date"] for z in rows}
    groups=[sorted((x for x in pool if (date[x]==largest)==same),key=lambda x:(-a["lift"][x],x)) for same in (True,False)]
    # A given split has a componentwise optimum: top lifts in each stratum.
    curve=[];first=None
    for k in range(len(pool)+1):
        cand=[]
        for kl in range(max(0,k-len(groups[1])),min(k,len(groups[0]))+1):
            chosen=sorted(groups[0][:kl]+groups[1][:k-kl])
            pair=[lower(o,chosen,flip) for o in (a,b)]
            cand.append((min(pair),chosen,kl,pair))
        best=sorted(cand,key=lambda z:(-z[0],z[1]))[0]
        kresult=dict(k=k,largest=best[2],lower=best[3],bottleneck=best[0])
        curve.append(kresult)
        if first is None and best[0]>TOL:first=dict(**kresult,anchors=best[1])
    target=[2734,3557];assert set(target)<=set(labels)
    return dict(pool=len(pool),largest_pool=len(groups[0]),base_min=[a["base_min"],b["base_min"]],
        all_free=[a["low"],b["low"]],two_influential=[lower(o,target,flip) for o in (a,b)],
        all_pool=[lower(o,pool,flip) for o in (a,b)],first=first,curve=curve)
def main(bp,xp):
    rows,labels,pools,largest,coverage=inputs(bp,xp)
    ans=dict(sources={"bounds":B,"crosswalk":X},cases=len(rows),dates=len({z["date"] for z in rows}),largest_date=largest,
             known_mapped_complete=coverage["full"],known_mapped_partial=coverage["any"],
             pool_sizes={k:len(v) for k,v in pools.items()},verified=0,results={})
    for r in (0.,.02):
        for name,pool in pools.items():
            for f in (0,1):
                ans["results"][f"{name}/{r:.2f}/{f}"]=run(rows,labels,pool,largest,r,f)
    print(json.dumps(ans,indent=2,sort_keys=True,allow_nan=False))
if __name__=="__main__":main(*sys.argv[1:])
