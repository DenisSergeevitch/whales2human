"""Frozen minute-level gating experiment; no source rows in output."""
import argparse, csv, hashlib, json, math, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import rdata

FILES = {
    "Manuscript_mtab_etab.Rd":"966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Supplementary_data.Rdata":"aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "reference.csv":"e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61"}
GROUPS = [
    ("2005-07-18","sw05_",["199a","199b","199c"]),
    ("2017-07-01","sw17_",["182a","182b"]),
    ("2017-07-05","sw17_",["186a","186b"]),
    ("2019-08-29/30","sw19_",["241a","241b"]),
    ("2019-09-02","sw19_",["244a","245a"]),
    ("2019-09-12","sw19_",["254a","255b","255c"]),
    ("2019-09-16","sw19_",["259a","259b"])]
REASONS = ["B missing","B mask/depth","B flag","A cue/window missing","A mask/depth","A flag","shallow","A preflag nonzero","eligible"]
def utc(s): return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)
def load(root):
    root=Path(root)
    for name,h in FILES.items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a=rdata.read_rda(root/"Manuscript_mtab_etab.Rd")["mtab"]
        bdata=rdata.read_rda(root/"Supplementary_data.Rdata")
        b=bdata["mtab"]
    assert len(a)==26165 and len(b)==17710
    out={}
    for frame,tag,time,buzz in [(a,"Tag_ID","Start_UTC","nBUZZ"),(b,"ind","datetime","BUZZ_pres")]:
        tags=np.asarray(frame[tag],str)
        depth=np.asarray(frame["depth_first"],float)
        sec=np.asarray(frame[time],float)
        flag=np.asarray(frame[buzz],float)
        if frame is a:
            flag=np.where(np.isfinite(flag)&(flag>=0), (flag>0).astype(float), np.nan)
            session=np.asarray(frame["Session"],str)
            base=session=="Baseline"
            exposure=~base & ~np.isin(session, ["","<NA>","nan","None","NA"])
            chart=np.ones(len(frame),bool)
        else:
            flag=np.where(np.isin(flag,[0.,1.]),flag,np.nan)
            base=np.asarray(bdata["fitBool_baseline"],float).reshape(-1)==1
            exposure=np.asarray(bdata["fitBool_exposures"],float).reshape(-1)==1
            chart=np.zeros(len(frame),bool)
        orig=flag.copy()
        repaired={}
        if frame is b:
            for r in csv.DictReader((root/"reference.csv").open()):
                i,j=int(r["first_row"])-1,int(r["last_row"])
                assert np.all(tags[i:j]==r["deployment"]),r
                chart[i:j]=True
                if int(r["add_starts_per_row"])>0:
                    assert np.all(flag[i:j]==0),r
                    flag[i:j]=1
                    repaired[r["deployment"]]=repaired.get(r["deployment"],0)+j-i
            assert repaired=={"sw19_244a":140,"sw19_255b":117},repaired
        for tagid in np.unique(tags):
            loc=np.flatnonzero((tags==tagid)&np.isfinite(sec))
            tm=np.rint(sec[loc]*1000).astype(np.int64)
            order=np.argsort(tm,kind="stable"); loc=loc[order]; tm=tm[order]
            first=tm[exposure[loc]].min() if exposure[loc].any() else np.iinfo(np.int64).max
            unique=np.r_[True,tm[1:]!=tm[:-1]] & np.r_[tm[:-1]!=tm[1:],True] if len(tm) else np.array([],bool)
            # Retain duplicated time markers as invalid rather than bridge them.
            bad=np.zeros(len(tm),bool)
            for tid,start,end in [("sw19_244a","2019-09-02T15:51","2019-09-02T20:14"),("sw19_255b","2019-09-12T11:04","2019-09-12T18:41")]:
                if tagid==tid: bad=(tm>=utc(start))&(tm<=utc(end))
            out[tagid]=dict(t=tm,d=depth[loc],flag=flag[loc],orig=orig[loc],base=base[loc],pre=tm<first,chart=chart[loc],bad=bad,unique=unique)
    for _,prefix,tags in GROUPS:
        assert all(prefix+x in out for x in tags), (prefix,tags)
    return out

def locate(T,desired):
    ts=T["t"]; l=np.searchsorted(ts,desired-500); r=np.searchsorted(ts,desired+500,side="right")
    return int(l) if r-l==1 and T["unique"][l] else -1
def mask(T,idx,variant):
    ok=T["base"][idx] & np.isfinite(T["d"][idx]) & (T["d"][idx]>=0)
    if variant=="pre": ok &= T["pre"][idx]
    if variant=="omit": ok &= ~T["bad"][idx]
    return np.all(ok)
def flags(T,idx,variant): return T["orig" if variant=="original" else "flag"][idx]
