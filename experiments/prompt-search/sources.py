"""Read the pinned inputs in UTC milliseconds. Adapted from our #5745
records.py and fragments.py, with the reciprocal link check of #5739.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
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
        path = (HERE.parents[1] if name.startswith("experiments/") else Path(folder)) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong input {name}")
        paths.append(path)
    return paths


def spans(values):
    out = []
    for a,b in sorted(values):
        if a >= b:
            continue
        if not out or a > out[-1][1]:
            out.append((a,b))
        else:
            out[-1] = out[-1][0], max(out[-1][1], b)
    return out


class Coverage:
    def __init__(self, intervals):
        self.edges = np.array(spans(intervals), dtype="i8").reshape(-1)
        self.total = np.r_[0, np.cumsum(np.diff(self.edges)[::2])]

    def until(self, t):
        if not len(self.edges):
            return np.zeros_like(t)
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
        self.valid = Coverage(zip(self.t[base], self.t[base]+M))
        if "SEL_max_incr" in g:
            positive = (g[["SEL_max_incr","NS","TS","UPAS_2h"]].to_numpy(float)>0).any(axis=1)
            if positive.any():
                self.cut = self.t[positive][0]

    def inside(self, left, right):
        ok = (left>=self.lo) & (right<=self.hi)
        coverage = self.valid
        return ok & (coverage.until(right)-coverage.until(left) == right-left)


def load(folder):
    audit, heads, earlier, later, regular = files(folder)
    events = defaultdict(list)
    with gzip.open(audit,"rt") as f:
        for r in csv.DictReader(f):
            a, d = float(r["GMTtime"]), float(r["duration"])
            if r["ind"] not in {a for a,_ in DIR}:
                continue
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
    return tags, classify(audit, regular)


def shift(name):
    if name.startswith("sw05"):
        return 7200000
    return {"sw17_182a":282000,"sw17_186b":-5000}.get(name,0)


def classify(audit_path, path):
    trial, ends, times = {}, {}, defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["label"]=="RC":
                a,d,n = D(r["sfromtot"]),D(r["duration"]),D(r["ClickN"])
                trial.setdefault((r["ind"],a),(a+d,not (5<n<=5*d)))
    with gzip.open(audit_path,"rt") as f:
        for r in csv.DictReader(f):
            if r["label"]!="RC":
                continue
            tag,a,d = r["ind"],D(r["sfromtot"]),D(r["duration"])
            t, length = float(r["GMTtime"]),float(r["duration"])
            times[tag].append((a,round(t*1000),round((t+length)*1000),d))
            ends.setdefault((tag,a),a+d)
    by = defaultdict(list)
    for tag,a in sorted(ends):
        by[tag].append(a)
    links = defaultdict(list)
    hits = Counter()
    eps = D(".005")
    for (tag,a),(b,bad) in trial.items():
        starts = by[tag]
        for x in starts[bisect_left(starts,a-eps):bisect_right(starts,a+eps)]:
            if abs(ends[tag,x]-b)<=eps:
                links[tag,x].append(bad)
                hits[tag,a] += 1
    # Require reciprocal uniqueness even if a source row has multiple partners.
    linked = {}
    for (tag,a),(b,bad) in trial.items():
        if hits[tag,a]!=1:
            continue
        starts = by[tag]
        for x in starts[bisect_left(starts,a-eps):bisect_right(starts,a+eps)]:
            if len(links[tag,x])==1 and abs(ends[tag,x]-b)<=eps:
                linked[tag,x] = bad
    print("S299R distinct fragments",sum(b for _,b in trial.values()),"linked",sum(linked.values()))
    assert sum(linked.values())==1462
    for name in ("sw17_182a","sw17_182b","sw17_186a","sw17_186b"):
        audit = [k for k in ends if k[0]==name]
        print(name,"distinct RC",len(audit),"flagged",sum(linked.get(k,False) for k in audit),
              "unlinked",sum(k not in linked for k in audit))
    return {name: Coverage((t,u) for a,t,u,d in rows if not linked.get((name,a),False))
            for name,rows in times.items() if name in {a for a,_ in DIR}}
