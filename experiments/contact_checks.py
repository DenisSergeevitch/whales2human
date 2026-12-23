"""Independent identity calculation and condition checks. See contact-guards.md."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

G = ["ICI1","ICI2","ICI3","ICI4"]
TYPES = ["5R1", "1+1+3"]
D, HIST, OUT = map(Path, sys.argv[1:])
h = pd.read_csv(HIST, nrows=4930, dtype={"IDN":str})
z = h[h.IDN.str.fullmatch(r"[0-9]{4}", na=False) & h.Unit.notna() &
      h.nClicks.eq(5) & (h[G] > 0).all(axis=1)].copy()
z = z[z.groupby(["Date", *G]).IDN.transform("nunique").eq(1)]
z = z[z.CodaType.isin(TYPES)].reset_index(drop=True)
z["date"] = pd.to_datetime(z.Date,format="%d/%m/%Y")
ids = z.IDN.to_numpy()
gaps = z[G].to_numpy()


def shape(v):
    return np.log(v/v.sum(axis=-1, keepdims=True))


def compare(patterns, a, b, test):
    first = patterns[:, a].mean(axis=1, keepdims=True)
    second = patterns[:, b].mean(axis=1, keepdims=True)
    return (np.sign(((patterns[:, test]-second)**2).sum(axis=-1) -
                    ((patterns[:, test]-first)**2).sum(axis=-1))+1)/2


def folds(kind, how):
    sub = z[z.CodaType == kind]
    for (date, unit), group in sub.groupby(["date","Unit"]):
        library = sub[(sub.Unit==unit) & (sub.date!=date)]
        if how == "earlier":
            library = library[library.date < date]
        if how == "different_year":
            library = library[library.date.dt.year != date.year]
        train = {k: v.index.to_numpy() for k,v in library.groupby("IDN")
                 if len(v)>=3 and (how!="two_dates" or v.date.nunique()>=2)}
        keep = sorted(set(train).intersection(group.IDN))
        yield date, unit, group, keep, train


primary = pd.read_csv(OUT/"identity.csv", dtype={"caller":str,"rival":str})
primary = primary[primary.both==1].set_index(["code","rival"])
y = shape(gaps)[None]
rng = np.random.default_rng(311)
jittered = shape(gaps[None]+np.diff(rng.uniform(-.001,.001,(500,len(z),5)),axis=-1))
rows = []
total = 0
for kind in TYPES:
    for how in ["main","earlier","different_year","two_dates"]:
        tests = []
        for date, unit, group, keep, train in folds(kind,how):
            if len(keep) == 3 and how == "main":
                centers = np.array([y[0,train[k]].mean(axis=0) for k in keep])
                test = group[group.IDN.isin(keep)]
                nearest = np.argmin(cdist(y[0,test.index], centers),axis=1)
                acc = (test.IDN == np.asarray(keep)[nearest]).groupby(test.IDN).mean()
                print("three", kind, str(date.date()), acc.to_dict(), acc.mean())
            for a,b in combinations(keep,2):
                checks = []
                for i,j in [(a,b),(b,a)]:
                    test = group.index[group.IDN==i].to_numpy()
                    def run(p):
                        return compare(p,train[i],train[j],test)
                    result = run(y)
                    checks.append(result.mean())
                    if how != "main":
                        continue
                    full = run(np.log(gaps)[None])
                    dur = run(np.log(gaps.sum(axis=1,keepdims=True))[None])
                    for k,t in enumerate(test):
                        base = primary.loc[(z.at[t,"codaNUM2018"],j)]
                        assert [full[0,k], dur[0,k], result[0,k]] == list(base[["full","duration","shape"]])
                    total += len(test)
                    variants = [run(y[:,:,k:k+1]).mean() for k in range(4)]
                    rounded = [run(shape(np.rint(gaps/scale))[None]).mean() for scale in [.001,.005]]
                    rows.append([kind, str(date.date()), unit, a+"-"+b, i, len(test), result.mean(),
                                 *variants, *rounded, *run(jittered).mean(axis=1)])
                tests.append((date,np.mean(checks)))
        summary = pd.DataFrame(tests,columns=["date","score"]).groupby("date").score.mean()
        print(kind,how,len(tests),"pair days",len(summary),"dates",summary.mean())
assert total == len(primary)
print("verified",total,"test/rival decisions")
cols = ["kind","day","unit","pair","caller","n","shape","g1","g2","g3","g4","ms1","ms5"]
t = pd.DataFrame(rows,columns=cols+list(range(500)))
t[cols].to_csv(OUT/"caller-scores.csv",index=False)
u = t.groupby(["kind","day","unit","pair"])[cols[6:]+list(range(500))].mean()
target = u.loc["5R1"].reset_index()
def score(v):
    return v.groupby("day").shape_score.mean().mean()
target["shape_score"] = target["shape"]
print(target[["day","pair","shape","g1","g2","g3","g4"]].to_string(index=False))
daily = target.groupby("day")[cols[6:]+list(range(500))].mean()
print("by day", daily[cols[6:]].to_string())
print(daily[cols[6:]].mean())
print("jitter 2.5/50/97.5th",np.percentile(daily[list(range(500))].mean(),[2.5,50,97.5]))
print("drop largest pair",score(target[target.pair!="5562-6058"]))
for x in sorted(t[t.kind=="5R1"].caller.unique()):
    print("drop",x,score(target[~target.pair.str.contains(x)]))
print("common support",u.loc["5R1"].index.intersection(u.loc["1+1+3"].index))
for x in ["5562","6058","6035","5979","5987"]:
    med = np.median(np.exp(y[0,(ids==x) & (z.CodaType=="5R1")]),axis=0)
    print("shares", x,med.round(5))


# Timed check. Use a separate table join, integer microseconds for comparisons
# only where annotations have exact matches and unrounded gaps for distances.
s = pd.read_csv(D/"dswp-2014-2016-retagged-maor-2025.csv", low_memory=False,
                dtype={"IDN":str}).set_index("codaNUM2018")
s["tag"] = s.Tag.str.slice(2)
s["day"] = s.tag.str[:3]
s["code"] = s.index
cols = [f"ICI{i}" for i in range(1,41)]
focal = (s.Focal==1)
cut = {"061b":26830,"078a":35600,"085a":34260,"090b":32485,"106a":30655,
       "106b":32175,"114b":23390,"119a":33470,"119b":31620}
ic = np.rint(s[cols].values*1e9)
on = np.rint(s.TsTo.values*1e9)
mask = np.arange(40)[None,:] < s.nClicks.to_numpy()[:,None]-1
ic[~mask] = 0
s["on"] = on.astype(int)
s["off"] = (on+ic.sum(axis=1)).astype(int)
good = (((s.Focal==1) & (s.Whale==1)) | ((s.Focal==0) & (s.Whale!=1)))
good &= (s.nClicks<=41) & ((ic>0) | (~mask)).all(axis=1)
good &= s.off < 1e9*(s.tag.map(cut).fillna(1e9)-30)
for _,group in s[focal & s.nClicks.between(4,41)].groupby(["day","nClicks"]):
    arr = np.rint(group[cols[:int(group.nClicks.iloc[0])-1]].values*1e9)
    same = cdist(arr,arr,metric="chebyshev") <= 2e6
    clash = (group.tag.to_numpy()[:,None] != group.tag.to_numpy()[None,:]) & same
    good.loc[group.index[clash.any(axis=1)]] = False
marks = np.cumsum(np.c_[on,ic],axis=1)
for tag, block in s.groupby("tag"):
    times = sorted((t,code) for code,m,n in zip(block.index,marks[s.tag==tag],block.nClicks)
                   for t in m[:n])
    for (t,i),(v,j) in zip(times,times[1:]):
        if i!=j and v-t<=2e6:
            good.loc[[i,j]] = False
s["good"] = good
calls = s[good & focal & s.nClicks.eq(5) & s.guy_coda_type.isin(TYPES)]
catalog = pd.read_csv(D/"codamd.csv",index_col="codanum")
checks = []
def predict(g, keys, templates):
    zz = [np.array([np.log(t).mean(axis=0) for t in templates]),
          np.array([shape(t).mean(axis=0) for t in templates]),
          np.array([shape(t).mean(axis=0)[1:2] for t in templates]),
          np.array([[np.log(t.sum(axis=1)).mean()] for t in templates])]
    x = g[G].values
    vv = [np.log(x),shape(x),shape(x)[:,1:2],np.log(x.sum(axis=1,keepdims=True))]
    return np.array([np.array(keys)[cdist(a,b).argmin(axis=1)] for a,b in zip(vv,zz)]).T

for (tag,kind,unit,i),test in calls.groupby(["tag","guy_coda_type","Unit","IDN"]):
    ref = z[(z.CodaType==kind) & (z.Unit==unit)]
    library = {k:v[G].values for k,v in ref.groupby("IDN") if len(v)>=3}
    if i not in library or len(library)<2:
        continue
    chosen = predict(test,list(library),list(library.values()))
    scores = (chosen == i).mean(axis=0)
    print("era",tag,kind,i,len(test),"candidates",list(library),"full shape second duration",scores)
    for (code,r),names in zip(test.iterrows(),chosen):
        confirm = (code in catalog.index and catalog.at[code,"whale"]==r.Name and catalog.at[code,"focal"])
        checks.append((kind,r.Name,i,tag,code,confirm,*names))
out=pd.DataFrame(checks,columns=["kind","name","id","tag","code","named","full","shape","g2","duration"])
out.to_csv(OUT/"later.csv",index=False)
print("later confirmed",out[out.named].groupby(["kind","name"]).size())
for a,b,offset in [("119a","119b",-1870.1607),("078a","078c",-2466.8383),
                   ("090a","090b",-1449.715),("091a","091b",-2000.202)]:
    group = [calls[(calls.tag==tag)&(calls.guy_coda_type=="5R1")].sort_values("on") for tag in [a,b]]
    print("available",a,b,[len(g) for g in group])
    if min(map(len,group))<6:
        continue
    tt = [g.iloc[:len(g)//2] for g in group]
    boundary = max(tt[0].TsTo.max(),tt[1].TsTo.max()-offset)
    for tag,g,shift in zip([a,b],group,[0,offset]):
        test = g[g.TsTo>boundary+shift+1e-8]
        if len(test):
            print("later half",tag,len(test),(predict(test,[a,b],[v[G].values for v in tt])==tag).mean(axis=0))

# Verify role opportunities and contact pairs from source rows, without reading primary predictions.
return_ids,rows = [],[]
for tag,block in s.groupby("tag"):
    block = block.sort_values(["on","code"])
    wear = block[block.Focal==1]
    used = set()
    for j in range(1,len(wear)-1):
        p,a,b = wear.iloc[j-1:j+2].itertuples()
        if not (p.good and a.good and b.good and p.REC==a.REC==b.REC):
            continue
        if not 10e9<=a.on-p.off<=60e9 or not 0<b.on-a.off<=10e9:
            continue
        if {a.code,b.code}.intersection(used):
            continue
        used.update([a.code,b.code])
        inter = block[(block.REC==a.REC)&(block.on>p.off)&(block.on<a.on)&(block.Focal!=1)]
        return_ids.append((a.code,b.code,len(inter)))
    seq = list(block.itertuples())
    for k,(a,b) in enumerate(zip(seq,seq[1:])):
        if not (a.good and b.good and a.Focal==0 and a.guy_coda_type in TYPES and a.nClicks==5
                and a.REC==b.REC and 4e8 < b.on-a.off <= 64e8):
            continue
        if any(c.off>=a.on for c in seq[:k]):
            continue
        ref = wear[wear.good & (wear.nClicks==5) & (wear.guy_coda_type==a.guy_coda_type)
                   & (wear.off<=a.on-30e9)]
        if len(ref)<3:
            continue
        prior = [p for p in seq[:k] if p.Focal==1 and p.good and p.REC==a.REC]
        age = min(30,(a.on-prior[-1].on)/1e9) if prior else 30
        test = block.loc[[a.code],G].values
        err = np.linalg.norm(np.log(test)-np.log(ref[G].values).mean(axis=0))
        sh = np.linalg.norm(shape(test)-shape(ref[G].values).mean(axis=0))
        rows.append((a.guy_coda_type,tag,a.code,b.code,int(b.Focal),age,err,sh))
r=pd.read_csv(OUT/"returns.csv")
assert sorted(return_ids)==sorted(zip(r["first"],r.second,r.others))
q=pd.DataFrame(rows,columns=["kind","tag","start","next","switch","age","self_dist","relative"])
q.to_csv(OUT/"copy-shape.csv",index=False)
original=pd.read_csv(OUT/"addresses.csv").dropna(subset=["self_dist"])
pd.testing.assert_frame_equal(q[["kind","tag","start","next","switch","age","self_dist"]]
    .sort_values("start").reset_index(drop=True),original[["kind","tag","start","next","switch","age","self_dist"]]
    .sort_values("start").reset_index(drop=True),check_dtype=False)
print("verified",len(q),"address opportunities with history and",len(return_ids),"return pairs")
for kind,part in q.groupby("kind"):
    scores = []
    for tag,f in part.groupby("tag"):
        if f.switch.nunique()!=2:
            continue
        ranks = f[["self_dist","relative","age"]].rank(ascending=False)
        n = f.switch.sum()
        auc = (ranks[f.switch==1].sum()-n*(n+1)/2)/(n*(len(f)-n))
        scores.append((tag[:3],tag,len(f),*auc))
    df = pd.DataFrame(scores,columns=["day","tag","n","raw","relative","recency"])
    print("copy",kind,df.to_string(index=False),df.groupby("day")[["raw","relative","recency"]].mean().mean())


# April paired audit. The tag times differ by the fixed offset from the independent motion study.
frame = s[s.day=="091"].copy()
frame["tt"] = frame.TsTo + (frame.tag=="091b")*2000.202
frame["finish"] = frame.tt + (frame.off-frame.on)*1e-9
frame = frame[frame.nClicks==5].sort_values("tt")
clean = frame.good & frame.guy_coda_type.eq("5R1")
obs = frame[clean & frame.Focal.eq(1)]
matches = []
for k,r in obs.iterrows():
    def links(a):
        return frame[frame.tag.ne(a.tag) & ((frame.tt-a.tt).abs()<=.5) &
                     ((frame[G]-a[G].astype(float)).abs().max(axis=1)<=.00200000001)]
    found = links(r)
    if len(found)==1 and clean[found.index[0]] and found.iloc[0].Focal==0 and len(links(found.iloc[0]))==1:
        matches.append((k,found.index[0]))
audit=pd.read_csv(OUT/"duet.csv").set_index("source")
assert sorted(matches)==sorted(zip(audit.index,audit.other))
for k,j in matches:
    own,other = obs.loc[k],frame.loc[j]
    lib = obs[(obs.finish<=own.tt-30)|(obs.tt>=own.finish+30)]
    for mode,c in (("both",lib),("earlier",lib[lib.finish<=own.tt-30])):
        if not (c.groupby("Name").size().reindex(["SAM","TBB"], fill_value=0)>=3).all():
            assert np.isnan(audit.at[k,mode+"_shape"])
            continue
        pools=[c[c.Name==v][G].values for v in [own.Name,other.Name]]
        answers = predict(frame.loc[[j]], [1,0], pools)[0]
        assert list(answers[1:])==[audit.at[k,mode+"_"+item] for item in ["shape","second","duration"]]
print("independently verified", len(matches), "duet joins and main and earlier assignments")
sub=frame.loc[[k for k,j in matches]].copy()
sub["period"]=(sub.tt.diff()>600).cumsum()
assert sub.period.nunique()==2
res=[]
for period,test in sub.groupby("period"):
    train=sub[sub.period!=period]
    labels=["TBB","SAM"]
    pools=[train[train.Name==key][G].values for key in labels]
    print("test period",period,"n",len(test),"training counts",list(map(len,pools)))
    if min(map(len,pools))<3:
        continue
    trials=frame.loc[audit.loc[test.index].other]
    pred=predict(trials,labels,pools)
    tmp=test[["tt","Name","period"]].copy()
    tmp["partner_id"]=trials.index
    for ix,key in enumerate(["full","shape","second","duration"]):
        tmp[key]=(pred[:,ix]==tmp.Name).astype(int)
    print(tmp.groupby("Name")[["shape","second","duration"]].agg(["sum","count"]))
    tmp["close_pair"] = 0
    opts=sorted((abs(a.tt-b.tt),i,j) for i,a in tmp.iterrows() for j,b in tmp.iterrows()
                if a.Name=="TBB" and b.Name=="SAM" and abs(a.tt-b.tt)<=10)
    used=set()
    p=0
    for delta,i,j in opts:
        if i not in used and j not in used:
            used.update([i,j])
            p+=1
            tmp.loc[[i,j],"close_pair"]=p
    print("both correct out of",p, tmp[tmp.close_pair>0].groupby("close_pair")[["shape","second","duration"]].min().sum())
    res.append(tmp)
pd.concat(res).to_csv(OUT/"periods.csv")
