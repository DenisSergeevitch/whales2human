"""Independent SQL case construction and augmented weighted least-squares replay."""
import json,sys,runpy,math,sqlite3,statistics
from pathlib import Path
from collections import Counter
import numpy as np
Q=runpy.run_path(str(Path(__file__).with_name("aeon_neighbour.py")))
P=runpy.run_path(str(Path(__file__).with_name("aeon_pace_select.py")))
def main(root,coverage,result):
    d,_=Q["read_inputs"](root,require_all=False)
    m=sqlite3.connect(":memory:")
    m.execute("create table u(i integer primary key,rec text,day text,w integer,e real,l real)")
    keys=sorted(d)
    m.executemany("insert into u values(?,?,?,?,?,?)",[(i,*k,d[k]["early"],d[k]["late"]) for i,k in enumerate(keys)])
    m.execute("create index ix on u(rec,day)")
    rows=[]
    for i,k in enumerate(keys):
        a=d[k]
        if a["late"] is None:continue
        cand=m.execute("select b.i,b.e from u a join u b on a.rec=b.rec and a.day=b.day and a.i<>b.i where a.i=? order by abs(a.e-b.e),b.rec,b.day,b.w",(i,)).fetchall()
        if len(cand)<2:continue
        js=[keys[j] for j,_ in cand];v=[x for _,x in cand];own=a["early"];mu=statistics.mean(v);sd=statistics.pstdev(v);x=[own,mu,sd,min(v),max(v),statistics.median(v),math.log(len(v)),(own-mu)**2,(own-mu)*sd]
        rows.append(dict(key=k,week=a["week"],date=a["date"],split=a["split"],deployment=a["deployment"],x=x,y=a["late"],opts=js,residuals=[x-mu for x in v]))
    c=json.load(open(coverage))["no_angle"];res=json.load(open(result))
    # Compare case IDs and features with independent SQL construction, tolerance for arithmetic means.
    primary=P["cases_for"](runpy.run_path(str(Path(__file__).with_name("aeon_neighbour_coverage.py")))["inventory"](root)[0])
    assert len(primary)==len(rows)
    maxerr=0.
    for a,b in zip(primary,rows):
        assert all(a[k]==b[k] for k in ("key","week","date","split","deployment","opts","y"))
        maxerr=max(maxerr,max(abs(x-y) for x,y in zip(a["x"]+a["residuals"],b["x"]+b["residuals"])))
    assert maxerr<1e-12
    assert Q["hash_cases"](primary)==res["case_sha256"]
    train=[r for r in rows if r["split"]=="train"];test=[r for r in rows if r["split"]=="test"]
    assert len(train)==c["train"]["rows"] and len(test)==c["test"]["rows"]
    def wts(rr):
        n=Counter(r["week"] for r in rr);return np.array([1/(len(n)*n[r["week"]]) for r in rr])
    def design(rr,k,rng=None):
        return np.array([r["x"]+([] if k=="base" else [r["residuals"][int(rng.integers(len(r["residuals"]))) if rng is not None else (0 if k=="near" else -1)]]) for r in rr])
    models={};errors={};y=np.array([r["y"] for r in test]);ty=np.array([r["y"] for r in train]);w=wts(train)
    diffs=[]
    for k in ("base","near","far"):
        X=design(train,k);mu=np.average(X,axis=0,weights=w);sd=np.sqrt(np.average((X-mu)**2,axis=0,weights=w));sd[sd<1e-12]=1
        z=np.c_[np.ones(len(X)),(X-mu)/sd];pen=np.c_[np.zeros(X.shape[1]),.1*np.eye(X.shape[1])]
        coef=np.linalg.lstsq(np.r_[z*np.sqrt(w)[:,None],pen],np.r_[ty*np.sqrt(w),np.zeros(X.shape[1])],rcond=None)[0]
        if k!="base" and coef[-1]<0:
            mu=np.r_[models["base"][0],mu[-1]];sd=np.r_[models["base"][1],sd[-1]];coef=np.r_[models["base"][2],0.]
        models[k]=(mu,sd,coef)
        for actual,expected in zip(models[k],res["models"][k]):diffs.append(float(np.max(np.abs(actual-np.array(expected)))))
        errors[k]=(coef[0]+((design(test,k)-mu)/sd)@coef[1:]-y)**2
    errors["persistence"]=(np.array([r["x"][0] for r in test])-y)**2
    weeks=sorted({r["week"] for r in test});by={k:np.array([np.mean([e[i] for i,r in enumerate(test) if r["week"]==wk]) for wk in weeks]) for k,e in errors.items()}
    for k,arr in by.items():
        diffs.append(abs(arr.mean()-res["mse"][k]))
        for i,v in enumerate(arr):diffs.append(abs(v-res["week_scores"][i][k]))
    rg=np.random.default_rng(20261225);boot=rg.integers(len(weeks),size=(3999,len(weeks)))
    ci=np.percentile(1-by["near"][boot].mean(1)/by["base"][boot].mean(1),[2.5,97.5])
    diffs.extend(abs(ci-np.array(res["ci"])))
    wtest=wts(test);rg=np.random.default_rng(20261226);mu,sd,coef=models["near"]
    null=np.array([wtest@((coef[0]+((design(test,"near",rg)-mu)/sd)@coef[1:]-y)**2) for _ in range(199)])
    q=np.percentile(null,[2.5,50,97.5]);diffs.extend(abs(q-np.array(res["random_mse_quantiles"])))
    # With a zero additional coefficient all decoys are exactly the primary forecast; compare within numeric tolerance.
    assert max(diffs)<1e-10
    if models["near"][2][-1]==0:
        assert res["random_tail"]==1.0 and np.max(np.abs(null-by["near"].mean()))<1e-12
    else:
        assert abs((1+int(np.sum(null<=by["near"].mean())))/200-res["random_tail"])<=.0050000001
    print(json.dumps(dict(sql_keys=len(rows),max_feature_delta=maxerr,max_numeric_delta=max(diffs),weeks_checked=len(weeks),bootstrap_draws=3999,decoys=199,status="agree"),sort_keys=True))
if __name__=="__main__":main(*sys.argv[1:])
