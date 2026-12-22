"""S19A clocks on seven later dates. No response extraction or model fits.

CPython 3.13 stdlib. Use DATA or --test. Only aggregate counts go to stdout.
"""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import sys
from typing import NamedTuple

S = 10**9
MS = S//1000
LATER = "091b 097a 100b 103a 115b 133a 134a".split()
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
COUNTS = {"all": (158,158,52), "spaced": (158,98,36), "delay": (159,159,52)}


class Clock(NamedTuple):
    day: str
    rec: str
    t: float
    a_period: float
    period: float
    age: float
    a_age: float


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    role: int
    marks: tuple[int,...]
    valid: bool
    end: int

    @property
    def start(self):
        return self.marks[0]


def ns(x):
    return round(Decimal(x)*S)


def decode(i,r):
    tag = r["Tag"].removeprefix("sw")
    assert r["REC"].startswith("sw"+tag)
    role = int(r["Whale"]) if r["Focal"] else 0
    assert (role==1)==(r["Focal"]=="1.0") and role>=0
    marks = [ns(r["TsTo"])]
    n = int(r["nClicks"])
    for j in range(1,n):
        v = r.get(f"ICI{j}")
        if not v or ns(v)<=0:
            break
        marks.append(marks[-1]+ns(v))
    good = role>0 and len(marks)==n
    end = marks[-1] if good else max(marks[-1],marks[0]+ns(r["Duration"]))
    return Call(i,tag,r["REC"],role,tuple(marks),good,end)


def load(root):
    path = Path(root)/"S19A"/"retagged.csv"
    if not path.is_file() or path.is_symlink():
        raise ValueError("Missing or linked S19A table")
    blob = path.read_bytes()
    if sha256(blob).hexdigest()!=PIN:
        raise ValueError("Unexpected S19A checksum")
    reader = DictReader(StringIO(blob.decode("utf-8-sig"),newline=""),strict=True)
    bytag = defaultdict(list)
    for i,r in enumerate(reader,2):
        assert reader.line_num==i and None not in r and None not in r.values()
        c = decode(i,r)
        bytag[c.tag].append(c)
    assert sum(map(len,bytag.values()))==3933 and len(bytag)==23
    for seq in bytag.values():
        seq.sort(key=lambda c:(c.start,c.row))
    return bytag


def conflicts(bytag):
    """Same-date disputed A credits and exact shared marks involving A."""
    buckets = defaultdict(list)
    duplicate,shared = set(),set()
    for tag,calls in bytag.items():
        local = defaultdict(list)
        for c in calls:
            for t in c.marks:
                local[t].append(c)
            if c.role==1 and c.valid:
                gaps = tuple(y-x for x,y in zip(c.marks,c.marks[1:]))
                buckets[tag[:3],len(gaps)].append((c,gaps))
        for group in local.values():
            if len(group)>1 and any(c.role==1 for c in group):
                shared.update(c.row for c in group)
    for seq in buckets.values():
        for (c,g),(d,h) in combinations(seq,2):
            if c.tag!=d.tag and all(abs(x-y)<2*MS for x,y in zip(g,h,strict=True)):
                duplicate.update((c.row,d.row))
    return duplicate,shared


def valid_period(x):
    return 1500*MS<=x<=8*S


def candidates(seq,flags,lag,flow=None):
    """Yield every eligible B issue. Keep missing A clocks until after thinning."""
    if flow is None:
        flow = Counter()
    n = Counter(c.start for c in seq)
    bad = [c for c in seq if not c.valid or c.row in flags or n[c.start]>1]
    last_mark = max(c.marks[-1] for c in seq)
    previous = {}
    wearers = []
    for i,b in enumerate(seq):
        if b.role==1:
            wearers.append(b.start)
        if b.role<2:
            continue
        old = previous.get(b.role)
        previous[b.role] = b.start
        flow["B_onsets"] += 1
        if old is None:
            flow["first"] += 1
            continue
        if not valid_period(b.start-old) or len(b.marks)<2:
            flow["interval_or_marks"] += 1
            continue
        cut = b.marks[1]+100*MS
        t = cut+lag
        left,right = t-10*S,t+6*S
        if old<left or seq[0].start>left or last_mark<right:
            flow["span"] += 1
            continue
        if i+1<len(seq) and seq[i+1].start<=cut:
            flow["interrupted"] += 1
            continue
        if any(c.start<=right and c.end>=left for c in bad):
            flow["ambiguous"] += 1
            continue
        # No later onset is visible by cut. Only starts before b can supply A.
        pair = None
        if len(wearers)>=2 and wearers[-2]>left:
            p = wearers[-1]-wearers[-2]
            if not valid_period(p):
                flow["A_outside"] += 1
            if valid_period(p):
                pair = Clock(b.tag,b.rec,t/S,p/S,(b.start-old)/S,
                             (t-b.start)/S,(t-wearers[-1])/S)
        else:
            flow["A_missing"] += 1
        yield t,pair


def retain(issues,spaced):
    selected = []
    limit = None
    for t,pair in sorted(issues,key=lambda x:x[0]):
        if not spaced or limit is None or t>=limit:
            selected.append(pair)
            limit = t+6*S
    return selected


def census(root,mode,flow=None,alternates=False):
    if not __debug__ or mode not in COUNTS:
        raise ValueError("Require assertions and all, spaced or delay")
    data = load(root)
    dup,shared = conflicts(data)
    assert (len(dup),len(shared))==(109,10)
    result,counts = [],{}
    for day in (("091a","100a","133b") if alternates else LATER):
        # No selected tag needs a release truncation or a REC repair.
        parts = defaultdict(list)
        for c in data[day]:
            parts[c.rec].append(c)
        spans = sorted((v[0].start,max(c.end for c in v)) for v in parts.values())
        assert spans and all(u[1]<v[0] for u,v in zip(spans,spans[1:]))
        lag = 100*MS if mode=="delay" else 0
        issues = [x for seq in parts.values() for x in candidates(seq,dup|shared,lag,flow)]
        assert len({t for t,_ in issues})==len(issues)
        selected = retain(issues,mode=="spaced")
        pairs = [p for p in selected if p is not None]
        result.extend(pairs)
        counts[day] = (len(issues),len(selected),len(pairs))
    if not alternates:
        assert tuple(map(sum,zip(*counts.values())))==COUNTS[mode]
    return result,counts


def roster(root,mode):
    """Ordered clocks in seconds, one tag per date. Keep row-level data local."""
    return census(root,mode)[0]


def test():
    def call(i,role,s):
        return Call(i,"091b","demo",role,(ns(s),ns(s)+200*MS),True,ns(s)+200*MS)
    seq = [call(i+1,r,s) for i,(r,s) in enumerate([(1,0),(1,4),(2,6),(1,8),(2,10),
                                                   (3,"10.4"),(3,"16.2")])]
    def run(rows,lag=0,flags=()):
        return list(candidates(rows,set(flags),lag))
    assert run(seq)==[(ns("10.3"),Clock("091b","demo",10.3,4.,4.,.3,2.3))]
    assert run(seq,100*MS)==[(ns("10.4"),Clock("091b","demo",10.4,4.,4.,.4,2.4))]
    assert run(seq[:5]+[call(6,1,"10.4")]+seq[6:],100*MS)==run(seq,100*MS)
    assert not run(seq,flags=[6]) and not run(seq[:-1])
    assert not run(seq[:5]+[call(6,3,"10.3")]+seq[6:])
    assert not run(seq[:5]+[call(6,3,10)]+seq[6:])
    assert run(seq[:3]+seq[4:])==[(ns("10.3"),None)]
    assert retain([(0,None),(S,1),(6*S,2)],True)==[None,2]
    assert valid_period(1500*MS) and valid_period(8*S) and not valid_period(8*S+1)
    print("Clock, delay, conflict, coverage and thinning checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        for mode in COUNTS:
            flow = Counter()
            rows,counts = census(Path(sys.argv[1]),mode,flow)
            missing = sum(v for k,v in flow.items() if k!="B_onsets" and not k.startswith("A_"))
            assert flow["B_onsets"]-missing==COUNTS[mode][0]
            print(json.dumps(dict(mode=mode,columns=["eligible","retained","paired"],
                                  by_day=counts,total=COUNTS[mode],before_thinning=flow,
                                  sections=len({(r.day,r.rec) for r in rows}))))
