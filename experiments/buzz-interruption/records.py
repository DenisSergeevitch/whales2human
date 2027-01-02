"""Pinned sources and guarded opportunities. Times are integer UTC milliseconds."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
import gzip
import hashlib
from pathlib import Path
import warnings
import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
M = 60000
PAIRS = [("sw"+a, "sw"+b) for a,b in (
    ("05_199a","05_199b"), ("17_182a","17_182b"), ("17_186a","17_186b"),
    ("19_241a","19_241b"), ("19_244a","19_245a"), ("19_254a","19_255b"),
    ("19_259a","19_259b"))]
DIR = [p for pair in PAIRS for p in (pair, pair[::-1])]


def files(folder):
    paths = []
    for line in (HERE/"input.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (HERE.parents[1] if "/" in name else Path(folder)) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong input {name}")
        paths.append(path)
    return paths


def spans(values, gap=0):
    out = []
    for a,b in sorted(values):
        if not out or a > out[-1][1]+gap:
            out.append((a,b))
        else:
            out[-1] = out[-1][0], max(out[-1][1], b)
    return out


class Coverage:
    def __init__(self, intervals):
        self.edges = np.array(spans(intervals), dtype="i8").reshape(-1)
        self.total = np.r_[0, np.cumsum(np.diff(self.edges)[::2])]

    def until(self, t):
        k = np.searchsorted(self.edges, t)
        return self.total[k//2] + (k%2)*(t-self.edges[k-1])

    def seconds(self, a, b):
        return (self.until(b)-self.until(a))/1000


def flag(starts, a, b):
    return np.searchsorted(starts,b) > np.searchsorted(starts,a)


class Tag:
    def __init__(self, events):
        all_spans = [(a,b) for a,b,_ in events]
        self.lo = min(a for a,b in all_spans)
        self.hi = max(b for a,b in all_spans)
        self.buzz = np.sort([a for a,b,k in events if k=="BUZZ"])
        self.rc = Coverage([(a,b) for a,b,k in events if k=="RC"])
        self.any = Coverage(all_spans)
        self.hunts = [(a,b) for a,b in spans(all_spans, 480000) if b-a >= 600000]
        self.cut = 10**15

    def assign(self, g, time, target, name):
        self.t = np.rint(g[time].to_numpy(float)*1000).astype("i8")
        assert (np.diff(self.t) >= M).all()
        self.depth = g.depth_first.to_numpy(float)
        value = g[target].to_numpy(float)
        finite = np.isfinite(value)
        conflict = (flag(self.buzz, self.t, self.t+M) != (value > 0)) & finite
        assert not (conflict & (value>0)).any()
        assert conflict.sum() == {"sw19_244a":140, "sw19_255b":117}.get(name,0), name
        base = finite & np.isfinite(self.depth) & g.valid.to_numpy(bool)
        keep, strict = base.copy(), base & ~conflict
        edges = np.diff(np.r_[False, self.depth>=15, False].astype(int))
        for i,j in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1),strict=True):
            if conflict[i:j].any():
                strict[i:j] = False
            if conflict[i:j].sum() >= 5:
                keep[i:j] = False
        self.valid = {}
        for label, good in (("base",base),("drop5",keep),("drop1",strict)):
            self.valid[label] = Coverage(zip(self.t[good], self.t[good]+M))
        if "SEL_max_incr" in g:
            positive = (g[["SEL_max_incr","NS","TS","UPAS_2h"]].to_numpy(float)>0).any(axis=1)
            if positive.any():
                self.cut = self.t[positive][0]

    def inside(self, left, right, mask):
        ok = (left>=self.lo) & (right<=self.hi)
        coverage = self.valid[mask]
        return ok & (coverage.until(right)-coverage.until(left) == right-left)

    def history(self, t):
        i = self.t.searchsorted(t,side="right")-1
        assert np.all((i>=2) & (self.t[i]-self.t[i-2]==2*M))
        return [self.rc.seconds(t-M,t)/60, self.rc.seconds(t-2*M,t-M)/60,
                self.rc.seconds(t-5*M,t-2*M)/180, self.depth[i]/1000,
                (self.depth[i]-self.depth[i-2])/100]


def load(folder, keep_bad=False):
    audit, heads, earlier, later = files(folder)
    events = defaultdict(list)
    with gzip.open(audit,"rt") as f:
        for r in csv.DictReader(f):
            a, d = float(r["GMTtime"]), float(r["duration"])
            if r["ind"]=="sw10_147a" and not keep_bad:
                continue
            if d < 0 and r["ind"]=="sw10_147a" and r["label"]=="RC":
                d = 0
            assert d >= 0 and r["label"] in ("RC","BUZZ")
            events[r["ind"]].append((round(a*1000),round((a+d)*1000),r["label"]))
    tags = {name:Tag(rows) for name,rows in events.items()}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        old = rdata.read_rda(earlier)["mtab"]
        bundle = rdata.read_rda(later)
    new = bundle["mtab"]
    old["valid"] = old.Session == "Baseline"
    new["valid"] = np.asarray(bundle["fitBool_baseline"], bool)
    for name,_ in DIR:
        if name.startswith("sw19"):
            tags[name].assign(new[new.ind==name].sort_values("datetime"),"datetime","BUZZ_pres",name)
        else:
            tags[name].assign(old[old.Tag_ID==name].sort_values("Start_UTC"),"Start_UTC","nBUZZ",name)
    with gzip.open(heads,"rt") as f:
        for r in csv.DictReader(f):
            if r["sonar"]=="yes" or r["session"]!="Baseline":
                t = datetime.fromisoformat(r["start_utc"]).replace(tzinfo=timezone.utc)
                if r["tag"] in tags:
                    tag = tags[r["tag"]]
                    tag.cut = min(tag.cut,round(t.timestamp()*1000))
    return tags


def shift(name):
    if name.startswith("sw05"):
        return 7200000
    return {"sw17_182a":282000,"sw17_186b":-5000}.get(name,0)


def decisions(tags, mode="base", verbose=False):
    chunks = []
    if verbose:
        print("A B nativeB supported eligible recent old future")
    for d,(a,b) in enumerate(DIR):
        if mode=="omit" and d//2 in (4,5):
            continue
        A,B = tags[a], tags[b]
        dt = {"minus":-20000, "plus":20000, "attach":shift(a)-shift(b)}.get(mode,0)
        t = B.t
        q = t-20000-dt
        mask = mode if mode.startswith("drop") else "base"
        ok = B.inside(t-5*M,t+2*M,mask) & A.inside(q-5*M,t+3*M-dt,mask)
        if mode=="cut":
            ok &= (t+3*M <= min(A.cut+dt,B.cut))
        issued = t[ok & (B.rc.seconds(t-M,t)>=30)]
        q = issued-20000-dt
        hb,ha = B.history(issued),A.history(q)
        recent = flag(A.buzz,q-M,q)
        old = flag(A.buzz,q-3*M,q-2*M)
        late = flag(A.buzz,issued+2*M-dt,issued+3*M-dt)
        if verbose:
            print(a,b,len(t),ok.sum(),len(issued),recent.sum(),old.sum(),late.sum())
        if not len(issued):
            continue
        y = (B.any if mode=="union" else B.rc).seconds(issued,issued+2*M)
        if mode=="plant":
            y = np.maximum(0,y-20*recent)
        x = [np.ones(len(y)),*hb,flag(B.buzz,issued-M,issued),flag(B.buzz,issued-5*M,issued-M),
             *ha,abs(hb[3]-ha[3]),hb[0]*ha[0]]
        chunks.append(np.column_stack([issued*0+d,issued,y,*x,recent,old,late]))
    return np.vstack(chunks)
