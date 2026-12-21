"""Minimum span for the complete signed tilt comparison. No answer values."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
import json
from pathlib import Path
import runpy
import sys



def checked(file,digest):
    from hashlib import sha256
    path = Path(__file__).with_name(file)
    if not __debug__ or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("Check local study dependency")
    return runpy.run_path(str(path))

def windows(observations, margins, clearance):
    """Sweep by start, ending the window at each successive call.

    To have both orders in each label, both labels must attain a high
    enough positive gap and a low enough negative gap. Testing the
    common correction then needs only two maxima and two minima.
    """
    least = None
    local = None
    any_offset = None
    best_gap = None
    one_minute = 0
    values = sorted(observations)
    for left,(first,*_) in enumerate(values):
        minima, maxima = {},{}
        counts = Counter()
        for t,idx,c in values[left:]:
            m,M = margins[idx]
            counts[c]+=1
            minima[c] = min(minima.get(c,M),M)
            maxima[c] = max(maxima.get(c,m),m)
            if min(counts[0],counts[1])<2:
                continue
            lo,hi = max(minima.values()),min(maxima.values())
            span = t-first
            if span<=60:
                one_minute+=1
                local = max(local if local is not None else hi-lo,hi-lo)
            if hi-lo>2*clearance and (any_offset is None or span<any_offset):
                any_offset = span
            if lo < -clearance and hi>clearance and (least is None or span<least):
                least = span
                best_gap = [float(lo),float(hi)]
    return dict(native_s=least, offset_s=any_offset,
                possible_1min=one_minute, radius_1min=None if local is None else float(local/2),
                extremes=best_gap)


def run(root):
    data = checked("pitch_order.py","743bec487ecd5b03f6132e69f2b9bee69b008d5dd443576ca09066bf25154f60")
    src = checked("pitch_order_source.py","815c767c96f6cf9d373188ef617472b57433c77a87a1087faae73b2c40145de4")
    calls = data["inputs"](root)({})
    # Among these records IDN is always available. Compare the same roster.
    assert len(calls)==116 and all(c.named for c in calls)
    match = dict(src["selection"](root,Decimal)[1])
    links = {a:b for a,b in match}
    sections = {i:r["REC"] for i,r in enumerate(src["rows"](root,"S19A/retagged.csv"),2)}
    times = {c.idx:c.end+Decimal("0.4") for seq in src["roster"](root,Decimal)[0].values()
             for c in seq}
    assert all(int(10*times[links[c.row]])==c.tick for c in calls)
    for m in (1,0):
        margins = {c.row:((c.low,c.high) if m else (c.gap,c.gap)) for c in calls}
        for rhythm,section in ((True,False),(True,True),(False,False),(False,True)):
            for exact in (False,True):
                groups = defaultdict(list)
                for c in calls:
                    sec = (sections[c.row],sections[links[c.row]])
                    key = c.a,c.b,c.rhythm if rhythm else ""
                    t = times[links[c.row]] if exact else Decimal(c.tick)/10
                    groups[key,sec if section else ()].append((t,c.row,c.i))
                reports = [dict(group="/".join(key), **windows(v,margins,m))
                           for (key,_),v in groups.items()]
                candidates = [r for r in reports if r["offset_s"] is not None or r["possible_1min"]]
                print(json.dumps(dict(m=m,rhythm=rhythm,section=section,exact=exact,
                                    groups=len(groups), available=candidates),default=str))


def test():
    # Two positive and two negative calls, straddling a pressure adjustment.
    seq = [(t,j,j%2) for j,t in enumerate((0,5,11,60))]
    edges = {i:(F(h),F(h)) for i,h in enumerate((2,2,6,6))}
    ans = windows(seq,edges,1)
    assert ans["native_s"] is None and ans["offset_s"]==60
    assert ans["radius_1min"]==2
    assert windows(seq,edges,2)["offset_s"] is None
    assert windows(seq[:-1],edges,0)["radius_1min"] is None


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    test()
    run(Path(sys.argv[1]))
