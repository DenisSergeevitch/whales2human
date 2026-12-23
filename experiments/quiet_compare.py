"""Frozen audio candidates against released XLS. See quiet-plan.md."""
import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
import xlrd

sys.path.insert(0,str(Path(__file__).resolve().parent))
from quiet_detect import files, copies

SEEDS = {"CETI22-027","CETI23-223"}
BIG = {"CETI23-222","CETI23-223"}


def broad_group(name):
    # Conservative ranges for sensitivity only, not assertions of a shared date.
    v = int(name[7:10])
    for a,b in [(37,38),(86,93),(109,116),(157,164),(184,192),(205,225),(232,239)]:
        if a<=v<=b:
            return name[:7]+str(a)
    return name[:10]


def sheets(root):
    result = {}
    total = 0
    for path in files(root,".xls"):
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = [tuple(t for t in sh.row_values(j) if t not in ("",0,None)) for j in range(sh.nrows)]
        assert all(len(ts)>=2 and min(np.diff(ts))>0 for ts in rows)
        total+=len(rows)
        result[path.stem] = [np.array(v) for v in dict.fromkeys(rows)]
    print("label rows",total,"unique",sum(map(len,result.values())))
    return result


def trains(path):
    d = {}
    with path.open(encoding="utf8",newline="") as f:
        for r in csv.DictReader(f):
            t = np.array(list(map(float,r["times"].split())))
            assert 4<=len(t)<=7 and min(np.diff(t))>.05999
            d.setdefault(r["rec"],[]).append(dict(t=t,db=float(r["db"]),ipi=float(r["ipi"]),
                    corr=float(r.get("corr",np.nan)),snr=float(r.get("snr",np.nan))))
    return d


def concordant(t,alt):
    for r in alt:
        s = r["t"]
        if abs(s[0]-t[0])<.46 and abs(s[-1]-t[-1])<.46:
            hit = (abs(t[:,None]-s).min(axis=1)<=.001).sum()
            if hit>=max(3,math.ceil(.75*max(len(s),len(t)))):
                return True
    return False


def label(t,rows,marks):
    d = abs(t[:,None]-marks).min(axis=1)
    hits = int((d<=.001+1e-10).sum())
    same = max((int((abs(t[:,None]-v).min(axis=1)<=.001+1e-10).sum())
                for v in rows if v[0]<=t[-1]+.001 and v[-1]>=t[0]-.001),default=0)
    return dict(hit=hits,same=same,missing=int(hits==0),partial=int(0<hits<len(t)),
                full=int(hits==len(t)),not_one=int(2*same<len(t)),
                miss2=int(d.min()>.002+1e-10),miss5=int(d.min()>.005+1e-10),
                interior=marks.min()<=t[0] and t[-1]<=marks.max(),
                shifted=np.mean([int(abs(t[:,None]+z-marks).min()>.001+1e-10)
                                 for z in (-.57,-.37,.37,.57)]))


def build(signals,other,xls):
    assert set(signals)<=set(xls)
    out = []
    for rec,labels in xls.items():
        rows = signals.get(rec,[])
        if not rows:
            continue
        times = np.concatenate([r["t"] for r in rows])
        assert len(set(times))==len(times)
        marks = np.unique(np.concatenate(labels))
        level = np.median([r["db"] for r in rows])
        for r in rows:
            t = r["t"]
            overlap,local = [],[]
            for s in rows:
                if r is s:
                    continue
                g = max(s["t"][0],t[0])-min(s["t"][-1],t[-1])
                if g<0:
                    overlap.append(s)
                elif g<=1:
                    local.append(s)
            high = max(overlap,key=lambda s:s["db"],default=None)
            low = min(overlap,key=lambda s:s["db"],default=None)
            gap = max([s["db"]-r["db"] for s in local],default=-np.inf)
            delta = high["db"]-r["db"] if high else -np.inf
            solo = not overlap
            key = ("solo" if solo else "quiet" if delta>=6 else
                   "loud" if r["db"]-low["db"]>=6 else "similar")
            entry = dict(rec=rec,block=broad_group(rec),start=t[0],end=t[-1],n=len(t),
               duration=t[-1]-t[0],db=r["db"],ipi=r["ipi"],snr=r["snr"],corr=r["corr"],
               below=r["db"]<=level,kind=key,solo=solo,delta=delta,neighbour=gap,
               louder=r["db"]-low["db"] if low else -np.inf,
               agree=concordant(t,other.get(rec,[])),rivals=len(overlap),
               **label(t,labels,marks))
            if high:
                v = high["t"]
                entry.update(partner=v[0],lagdiff=abs(r["ipi"]-high["ipi"]),
                      closest=abs(t[:,None]-v).min(),parallel=copies(t,v,.012),
                      span=min(t[-1],v[-1])-max(t[0],v[0]),
                      both=concordant(v,other.get(rec,[])))
            out.append(entry)
    df = pd.DataFrame(out)
    for k in ["both","parallel"]:
        df[k] = df[k].eq(True)
    return df


def match(df,exposed,control,db=4,lag=None,snr=None):
    pairs = []
    for rec,g in df.groupby("rec"):
        a,b = g[exposed.loc[g.index]],g[control.loc[g.index]]
        if not len(a) or not len(b):
            continue
        def diff(key):
            return abs(a[key].to_numpy()[:,None]-b[key].to_numpy())
        level,count,time = diff("db"),diff("n"),diff("start")
        duration = abs(np.log(a.duration.to_numpy()[:,None]/b.duration.to_numpy()))
        allowed = (level<=db)&(count<=1)&(duration<=math.log(2))
        if lag is not None:
            allowed &= diff("ipi")<=lag
        if snr is not None:
            allowed &= diff("snr")<=snr
        cost = level/4+count+duration+np.minimum(1,time/30)
        i,j = linear_sum_assignment(np.where(allowed,cost,1e7))
        pairs.extend((a.index[u],b.index[v]) for u,v in zip(i,j) if allowed[u,v])
    if not pairs:
        return pd.DataFrame()
    assert len(set(sum(pairs,())))==2*len(pairs)
    return pd.concat([df.loc[list(k)].reset_index(drop=True).add_prefix(prefix)
                     for k,prefix in zip(zip(*pairs),["test_","base_"])],axis=1)


def evidence(p,key="missing",group="rec",detail=False):
    if p.empty:
        return "no pairs"
    x,y = p["test_"+key],p["base_"+key]
    d = (x-y).groupby(p["test_"+group]).mean().to_numpy()
    answer = (f"n={len(p)} groups={len(d)} misses={x.sum():g}/{y.sum():g} "
              f"discordant={sum(x>y)}/{sum(y>x)} pooled={(x-y).mean():+.4f} "
              f"equal={d.mean():+.4f} signs={sum(d>0)}/{sum(d<0)}/{sum(d==0)}")
    if len(d)>1:
        omit = (d.sum()-d)/(len(d)-1)
        answer+=f" leave={omit.min():+.4f}..{omit.max():+.4f}"
    if detail:
        rng = np.random.default_rng(6203)
        interval = np.quantile(rng.choice(d,(40000,len(d))).mean(axis=1),[.025,.975])
        u = d[d!=0]
        if len(u)<=20:
            flips = np.array([0.])
            for v in u:
                flips = np.concatenate([flips+v,flips-v])
            tail = (flips>=d.sum()-1e-10).mean()
        else:
            flips = rng.choice([-1,1],(100000,len(u)))@u
            tail = (1+(flips>=d.sum()-1e-10).sum())/(len(flips)+1)
        answer+=f" bootstrap={interval[0]:+.4f}..{interval[1]:+.4f} tail={tail:.5f}"
    return answer


def report(name,df,root):
    print(name,df.shape)
    quiet,solo = df.delta>=6,df.solo
    print(df.groupby("kind").agg(n=("n","size"),miss=("missing","sum"),partial=("partial","sum"),
          full=("full","sum"),db=("db","median"),agree=("agree","sum")).round(3).to_string())
    print(pd.crosstab([df.below,df.solo],df.missing).to_string())
    pairs = match(df,quiet,solo)
    print("primary",evidence(pairs,detail=True))
    by = df.assign(quiet=quiet.astype(int),qmiss=df.missing*quiet,smiss=df.missing*solo).groupby("rec")
    table = by.agg(total=("n","size"),miss=("missing","sum"),quiet=("quiet","sum"),
                   qmiss=("qmiss","sum"),solo=("solo","sum"),smiss=("smiss","sum"))
    if not pairs.empty:
        pt = pairs.groupby("test_rec").agg(pairs=("test_n","size"),miss1=("test_missing","sum"),
                                           miss0=("base_missing","sum"))
        print(table.join(pt).fillna(0).astype(int).to_string())
        print("balance medians",pairs[["test_db","base_db","test_duration","base_duration",
              "test_n","base_n"]].median().round(2).to_dict())
        print("block",evidence(pairs,group="block",detail=True))
        for title,keep in [("omit seeds",~pairs.test_rec.isin(SEEDS)),
                   ("omit two largest",~pairs.test_rec.isin(BIG)),
                   ("omit 205-225",pairs.test_block!="CETI23-205"),
                   ("omit 205-225 and seeds",(pairs.test_block!="CETI23-205")&~pairs.test_rec.isin(SEEDS))]:
            print(title,evidence(pairs[keep],detail=True))
        for key in ["miss2","miss5","not_one","partial","shifted"]:
            print(key,evidence(pairs,key))
        print("balance 2dB",evidence(match(df,quiet,solo,db=2)))
        print("same pulse +/-0.15",evidence(match(df,quiet,solo,lag=.15)))
    for title,e,c in [
        ("3 dB",df.delta>=3,solo),("10 dB",df.delta>=10,solo),
        ("distinct lags",quiet&(df.lagdiff>.15),solo),
        ("no close marks",quiet&(df.closest>.010),solo),
        ("no parallel",quiet&~df.parallel,solo),
        ("within sheet",quiet&df.interior,solo&df.interior),
        ("below median",df.below&~solo,solo&df.below),
        ("loud",df.louder>=6,solo),
        ("near vs remote",solo&(df.neighbour>=6),solo&(df.neighbour<6)),
        ("confirmed target",quiet&df.agree,solo&df.agree),
        ("confirmed both",quiet&df.agree&df.both,solo&df.agree),
        ("one rival",quiet&(df.rivals==1),solo),
        ("equal n five",quiet&(df.n==5),solo&(df.n==5))]:
        print(title,evidence(match(df,e,c)))
    df.to_csv(root/(name+"-trains.csv"),index=False)
    pairs.to_csv(root/(name+"-pairs.csv"),index=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ["root","a","b","output"]:
        parser.add_argument(field,type=Path)
    opt = parser.parse_args()
    xls = sheets(opt.root)
    a,b = trains(opt.a),trains(opt.b)
    report("wave",build(a,b,xls),opt.output)
    report("spectral",build(b,a,xls),opt.output)
