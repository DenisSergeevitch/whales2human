"""Verified inputs and elapsed-wait comparisons for the lead denominator audit."""
from bisect import bisect_right
from collections import Counter,defaultdict
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
from typing import NamedTuple
import json
import sys

S = 10**22
DAY = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
TIMES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TARGETS = ((-10,-5,106,56.36),(-5,-2,81,44.66),(-2,0,82,38.47),
           (0,2,82,40.12),(2,5,117,66.05),(5,10,78,100.21),
           (-10,0,262,135.90),(0,10,272,201.12))


class Call(NamedTuple):
    tag: str
    line: int
    start: int
    last: int
    role: int | None
    size: int
    gaps: tuple
    flag: bool

    @property
    def complete(self):
        return self.size<=40 and len(self.gaps)+1==self.size


class Wait(NamedTuple):
    tag: str
    origin: int
    length: int
    event: bool
    duration: int | None
    coverage: int
    reach: int


def csv_rows(path,digest):
    assert path.is_file() and not path.is_symlink() and path.stat().st_size<=3_000_000
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==digest
    yield from DictReader(StringIO(raw.decode("utf-8-sig"),newline=""))


def fixed(v):
    x = Fraction(v or "0")*S
    assert x.denominator==1
    return x.numerator


def load(root):
    dates = {}
    for r in csv_rows(root/"S01/DominicaCodas.csv",DAY):
        d = r["Date"].strip().replace("/","-")
        k = r["codaNUM2018"].strip()
        assert dates.setdefault(k,d)==d
    days = {}
    pool = defaultdict(list)
    calls = []
    for line,r in enumerate(csv_rows(root/"S19A/retagged.csv",TIMES),2):
        tag = r["Tag"].strip()
        code = r["codaNUM2018"].strip().removesuffix(".0")
        if code in dates:
            assert days.setdefault(tag,dates[code])==dates[code]
        n = int(float(r["nClicks"]))
        seq = []
        for j in range(1,min(n,41)):
            gap = fixed(r[f"ICI{j}"].strip())
            if gap<=0:
                break
            seq.append(gap)
        start = fixed(r["TsTo"].strip())
        role = {"0.0":0,"1.0":1,"":None}[r["Focal"].strip()]
        calls.append(Call(tag,line,start,start+sum(seq),role,n,tuple(seq),False))
    assert len(calls)==3933 and len(days)==23
    for row in calls:
        pool[days[row.tag],row.size,len(row.gaps)].append(row)
    flagged = set()
    for block in pool.values():
        for j,q in enumerate(block):
            for r in block[:j]:
                if r.tag==q.tag or 1 not in (q.role,r.role):
                    continue
                if all(abs(a-b)<=S//500 for a,b in zip(q.gaps,r.gaps)):
                    flagged.update((q.line,r.line))
    streams = defaultdict(list)
    for row in sorted(calls,key=lambda w:(w.tag,w.start,w.line)):
        streams[row.tag].append(row._replace(flag=row.line in flagged))
    return dict(streams),days


def roster(rows):
    if all(r.role is None for r in rows):
        return []
    by = []
    for r in rows:
        if not by or r.start>by[-1][0]+30*S:
            by.append([r.last,[]])
        by[-1][0] = max(by[-1][0],r.last)
        by[-1][1].append(r)
    reaches = {r.line:end for end,items in by for r in items}
    blocked = [r.last for r in rows if r.role==0 and not r.complete]
    flags = [r for r in rows if r.flag]
    own = [r for r in rows if r.role==1]
    result = []
    for i,r in enumerate(own):
        end = r.last
        if not r.complete or r.flag or any(u.start<=end and u.last>=end-60*S for u in flags):
            continue
        if any(u<=end<=u+7*S for u in blocked):
            continue
        nxt = own[i+1] if i+1<len(own) else None
        if nxt and nxt.start<=end:
            continue
        cover = min([reaches[r.line],end+60*S]+[v for v in blocked if v>end]+
                    [v.start for v in flags if v.start>end])
        incident = bool(nxt and nxt.start<=cover and not nxt.flag)
        limit = nxt.start if incident else cover
        if limit>end:
            duration = nxt.last-nxt.start if incident and nxt.complete else None
            result.append(Wait(r.tag,end,limit-end,incident,duration,cover,reaches[r.line]))
    assert len(result)==len(set((w.origin,w.length) for w in result))
    return result


def compare(waits):
    for u in waits:
        if u.event:
            yield u,tuple(w for w in waits if w.length>=u.length)


def present(a,t,lo,hi):
    return int(bisect_right(a,t+lo*S//10)<bisect_right(a,t+hi*S//10))


def duration(w):
    if w.duration is None:
        return "unknown"
    if w.duration<=S//2:
        return "short"
    return "medium" if w.duration<=S else "long"


def verify(streams,allwaits):
    stats = defaultdict(lambda:[0,0,Fraction()])
    n = 0
    for tag,waits in allwaits.items():
        a = [r.start for r in streams[tag] if r.role==0]
        for u,peers in compare(waits):
            n += 1
            targets = [(lo,hi) for lo,hi,_,_ in TARGETS]
            for lo,hi in targets:
                k = sum(present(a,w.origin+u.length,lo,hi) for w in peers)
                hit = present(a,u.origin+u.length,lo,hi)
                keys = [f"{lo},{hi}"]
                if (lo,hi)==(5,10):
                    keys.append(duration(u))
                    if duration(u) in ("long","unknown"):
                        keys.append("long_or_unknown")
                for key in keys:
                    rec = stats[key]
                    rec[0] += 1
                    rec[1] += hit
                    rec[2] += Fraction(k,len(peers))
    assert n==959
    result = {k:[a,b,float(v)] for k,(a,b,v) in stats.items()}
    for lo,hi,obs,exp in TARGETS:
        count,o,e = result[f"{lo},{hi}"]
        assert o==obs and abs(e-exp)<.00501, (lo,hi,o,e)
    for k,j,o,e in (("short",162,10,14.27),("long_or_unknown",511,57,54.01)):
        a,b,v = result[k]
        assert a==j and b==o and abs(v-e)<.00501
    return dict(events=n,waits=sum(map(len,allwaits.values())),profile=result)


def prepare(data):
    streams,days = load(Path(data))
    allwaits = {k:roster(v) for k,v in streams.items()}
    gate = verify(streams,allwaits)
    return streams,days,allwaits,gate


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    print(json.dumps(prepare(sys.argv[1])[-1],allow_nan=False))
