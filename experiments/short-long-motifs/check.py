#!/usr/bin/env python3
"""Independent full scalar recount: no imports from the scorer."""
import csv, datetime, hashlib, json, math, statistics, sys
from collections import Counter, defaultdict
import numpy as np

source, result_file=sys.argv[1:]
out=json.load(open(result_file))
assert hashlib.sha256(open(source,"rb").read()).hexdigest()==out["input_sha256"]
rows=list(csv.DictReader(open(source,encoding="utf-8-sig")))
ids=Counter(int(x["codaNUM2018"]) for x in rows)
bad={5092,5111,5528,6319,6371,6627,6629,7497,8078,8305,8315,8563}
seen=set();train=[];test=[];reject=Counter();unused=Counter()
for r in sorted(rows,key=lambda x:int(x["codaNUM2018"])):
    k=int(r["codaNUM2018"])
    if ids[k]!=1 or k in bad or k<1 or k>8878:reject["key"]+=1;continue
    try:
        date=datetime.datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y").date().isoformat()
        n=int(r["nClicks"])
        if n<4 or n>10:reject["count"]+=1;continue
        if "NOISE" in r["CodaType"].upper():reject["noise"]+=1;continue
        g=tuple(float(r["ICI"+str(j)]) for j in range(1,n))
        if min(g)<.015 or not all(math.isfinite(x) for x in g):reject["gap"]+=1;continue
    except (ValueError, KeyError):reject["parse"]+=1;continue
    if (date,n,g) in seen:reject["duplicate_vector"]+=1;continue
    seen.add((date,n,g))
    rr=(k,date,n,r["CodaType"],g)
    if k<=4930 and n<=5:train.append(rr)
    elif k>4930 and n>=6:test.append(rr)
    else:unused["historical_long" if k<=4930 else "later_short"]+=1
assert dict(reject)==out["rejected"] and dict(unused)==out["unused"]
assert len(train)==out["train_n"] and len(test)==out["test_n"]
assert sorted({r[1] for r in train})==out["train_dates"]
assert sorted({r[1] for r in test})==out["test_dates"]
assert not (set(out["train_dates"])&set(out["test_dates"]))
def quant(x):return sum(x>=v for v in (.5,.8,1.25,2.))
def context(g,k):
    prev=g[k-1]
    return (sum(prev>=v for v in (.05,.10,.20,.40)),
            quant(prev/statistics.median(g[:k-1])),quant(prev/g[k-2]))
def bank(rep):
    frequency=Counter()
    for key,_,n,_,gg in train:
        g=gg if rep is None else list(np.random.default_rng(20261227+100000*rep+key).permutation(gg))
        for j in range(2,len(g)):
            ctx=context(g,j)
            y=quant(g[j]/g[j-1])
            for i in range(4):frequency[(ctx[:i],y)]+=1
    return frequency
banks=[bank(None)]+[bank(b) for b in range(16)]
assert [banks[0][((),j)] for j in range(5)]==out["train_global_counts"]
assert sum(out["train_global_counts"])==out["training_windows"]
def forecasts(b,ctx):
    totals=[b[((),j)] for j in range(5)]
    pp=[(x+1)/(sum(totals)+5) for x in totals];result=[pp]
    for k in range(1,4):
        totals=[b[(ctx[:k],j)] for j in range(5)]
        pp=[(totals[j]+10*pp[j])/(sum(totals)+10) for j in range(5)]
        result.append(pp)
    return result
names=["global","tempo","prefix","fragment","flat","shuffled"]
def get_pred(x):
    first=forecasts(banks[0],x)
    shuffled=[forecasts(b,x)[-1] for b in banks[1:]]
    return dict(zip(names,first+[[.025,.025,.9,.025,.025],[statistics.mean(z[i] for z in shuffled) for i in range(5)]]))
def eq(x,y):
    assert abs(x-y)<1e-10,(x,y)
samples={(s["key"],s["position"]):s for s in out["sample"]}
checks=0;rows2=[]
for key,date,n,t,g in test:
    for j in range(4,len(g)):
        ctx=context(g,j);y=quant(g[j]/g[j-1]);ps=get_pred(ctx)
        loss={m:(-math.log2(p[y]),int(max(range(5),key=lambda i:p[i])==y)) for m,p in ps.items()}
        s=samples.get((key,j))
        if s:
            assert list(ctx)==s["context"] and y==s["class"]
            for m,p in ps.items():
                for x,v in zip(p,s["probabilities"][m]):eq(x,v);checks+=1
                eq(loss[m][0],s["metrics"][m][0]);eq(loss[m][1],s["metrics"][m][1]);checks+=2
        uneven=any(quant(g[i]/g[i-1])!=2 for i in range(1,j))
        rows2.append((key,date,n,t,j,y,uneven,j<len(g)-1,loss))
assert len(rows2)==out["primary"]["gaps"]
aggregates=0
def verify(panel,rs):
    global aggregates
    assert panel["gaps"]==len(rs)
    assert panel["codas"]==len({r[0] for r in rs})
    assert panel["dates"]==len({r[1] for r in rs})
    assert dict(Counter(str(r[5]) for r in rs))==panel["classes"]
    ds=defaultdict(lambda:defaultdict(list))
    for r in rs:ds[r[1]][r[0]].append(r)
    for date,codas in ds.items():
        assert panel["day_n"][date]==len(codas)
        assert panel["day_gaps"][date]==sum(len(v) for v in codas.values())
    diff={}
    for m in names:
        for i,k in enumerate(("loss","accuracy")):
            vals={d:statistics.mean(statistics.mean(r[-1][m][i] for r in cr) for cr in codas.values())
                  for d,codas in sorted(ds.items())}
            for d,x in vals.items():eq(x,panel["day"][d][m][k]);aggregates+=1
            eq(statistics.mean(vals.values()),panel["equal_date"][m][k])
            eq(statistics.mean(r[-1][m][i] for r in rs),panel["pooled_gap"][m][k])
            eq(statistics.mean(statistics.mean(r[-1][m][i] for r in cr) for codas in ds.values() for cr in codas.values()),panel["pooled_coda"][m][k]);aggregates+=3
            if k=="loss":diff[m]=vals
    for m,c in panel["comparisons"].items():
        v=[diff[m][d]-diff["fragment"][d] for d in sorted(ds)]
        eq(statistics.mean(v),c["gain_bits"]);assert sum(x>0 for x in v)==c["positive_dates"]
        rng=np.random.default_rng(20261228)
        boot=sorted(statistics.mean(v[j] for j in ix) for ix in rng.integers(0,len(v),(10000,len(v))))
        for q,z in zip((.025,.975),c["ci95"]):
            i=(len(boot)-1)*q;b=int(i);eq(boot[b]+(boot[b+1]-boot[b])*(i-b),z)
        if len(v)>1:
            loo=[statistics.mean(v[:j]+v[j+1:]) for j in range(len(v))]
            eq(min(loo),c["leave_one_date_out"][0]);eq(max(loo),c["leave_one_date_out"][1])
        aggregates+=6
verify(out["primary"],rows2)
for name,select in [("first_unseen",lambda r:r[4]==4),("nonfinal",lambda r:r[7]),
                    ("uneven_prefix",lambda r:r[6]),("even_prefix",lambda r:not r[6])]:
    verify(out["diagnostics"][name],[r for r in rows2 if select(r)])
for n,panel in out["by_count"].items():verify(panel,[r for r in rows2 if r[2]==int(n)])
for r in out["examples"]:
    rr=next(x for x in rows2 if x[0]==r["key"] and x[4]==r["position"])
    assert rr[5]==r["class"]
    for m in names:eq(rr[-1][m][0],r["loss"][m])
supported=sum(out["train_global_counts"])>=1000 and len(test)>=100 and len({r[1] for r in test})>=8
assert supported==out["supported"]
gate=supported and all(out["primary"]["comparisons"][m]["gain_bits"]>=.1 and out["primary"]["comparisons"][m]["ci95"][0]>0
                             for m in ["tempo","prefix","flat","shuffled"])
assert gate==out["gate"]
print(json.dumps({"input_verified":True,"test_dates_disjoint":True,"independent_full_gap_predictions":len(rows2),
        "model_predictions":len(rows2)*len(names),"sample_quantities_checked":checks,
        "aggregate_quantities_checked":aggregates,"gate_verified":True},sort_keys=True))
