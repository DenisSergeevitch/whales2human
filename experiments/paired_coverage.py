"""What if every wearer opening reached the other tag? See paired-coverage-plan.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from itertools import product
from math import floor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_descent as test


def prefix(mask):
    return np.r_[0, np.cumsum(mask, dtype=int)]


def bounds(data):
    depth, speed, pitch = data
    # run[j] counts the 50-sample blocks starting strictly before sample j.
    blocks = np.convolve((speed >= .9).astype(int), np.ones(50, int), "valid") == 50
    return (len(depth), prefix(~np.isfinite(data).all(axis=0)), prefix(depth > 10),
            prefix((speed >= .9) | (pitch <= -10)), prefix(blocks))


def possible(call, offset, radius, trace):
    size, bad, deep, veto, run = trace
    def ticks(k):
        center = floor((call.times[k] + offset) * 10)
        return center + np.arange(-10*radius, 10*radius+1)
    # Independent shifts include every rigid shift at the sensor resolution.
    a, b = ticks(0), ticks(4)
    a, b = a[a >= 154, None], b[b + 350 < size][None, :]
    covered = (a <= b) & (bad[b+351] == bad[a-100])
    clear = covered & (deep[b+1] == deep[a]) & (veto[b+1] == veto[a-50])
    onset = clear & (run[b+301] > run[b+1])
    return tuple(int(np.any(m)) for m in (covered, clear, onset))


def opportunities(source, other, offset, calls, starts, pairs, col, src, trace, details):
    """Scan virtual first clicks, then count distinct beginnings of sustained runs."""
    anchors = [p[1-col].times[0] for p in pairs]
    wearers = sorted(x.times[0]+offset for x in calls if x.wearer)
    either = [t+offset for t in starts[source]] + starts[other]
    size, bad, deep, veto, run = trace
    src_bad = prefix(~np.isfinite(src).all(axis=0))
    blocks = np.flatnonzero(np.diff(run))
    beginnings = blocks[np.diff(blocks, prepend=-2) > 1]
    for duration in (4,8):
        a = np.arange(max(154,154+10*offset), min(size-350-duration,src.shape[1]+10*offset))
        s = a-10*offset
        b = a+duration
        valid = ((src_bad[s+1] == src_bad[s-100]) & (bad[b+351] == bad[a-100])
                 & (deep[b+1] == deep[a]) & (veto[b+1] == veto[a-50]))
        for span in ("all","between"):
            if span == "between":
                valid &= (a/10 >= min(anchors)) & (a/10 <= max(anchors))
            first = a[valid & (run[b+301] > run[b+1])]
            events = [j for j in beginnings if
                      first.searchsorted(j-duration) > first.searchsorted(j-duration-300)]
            assert bool(events) == bool(len(first))
            def distance(onsets):
                if not events:
                    return "-"
                return round(min(float(np.min(abs(first/10-x))) for x in onsets), 4)
            print("motion", source, other, span, duration/10, int(valid.sum()), len(first),
                  len(events), first[0]/10 if events else "-", distance(wearers), distance(either))
            if details and span == "between":
                for j in events:
                    hits = first[(first+duration < j) & (first+duration+300 >= j)]
                    for part in np.split(hits, 1+np.flatnonzero(np.diff(hits) > 1)):
                        print("inspect", source, other, duration/10, j/10, part[0]/10,
                              part[-1]/10, (part[0]-10*offset)/10, (part[-1]-10*offset)/10)


def audit(root, details):
    calls, conflicts = test.read_calls(root)
    links, _ = test.link(calls, conflicts, .002)
    kept = {x.row: y for x,y in links}
    starts = defaultdict(list)
    with test.checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            starts[r["REC"][2:6]].append(float(r["TsTo"]))
    records = []
    if details:
        print("inspect source other seconds run_s other_from other_to source_from source_to")
    print("motion source other span seconds clear_ticks positive_ticks runs first_s wearer_s either_s")
    for a,b in sorted({tuple(sorted([x.tag,y.tag])) for x,y in links}):
        bins = defaultdict(list)
        for x,y in product(calls[a], calls[b]):
            if max(abs(i-j) for i,j in zip(x.gaps,y.gaps)) < .002:
                bins[round(y.times[0]-x.times[0])].append((x,y))
        k, pairs = max(bins.items(), key=lambda p: len(p[1]))
        assert len(pairs) >= 5 and sum(len(v) >= len(pairs) for v in bins.values()) == 1
        for source, other, offset, col in [(a,b,k,0),(b,a,-k,1)]:
            paired = {p[col].row: p[1-col] for p in pairs}
            assert len(paired) == len(pairs)
            times = [p[col].times[0] for p in pairs]
            src = test.movement(root,source)
            dest = test.movement(root,other)
            trace = bounds(dest)
            opportunities(source, other, offset, calls[source], starts, pairs, col, src, trace, details)
            for x in calls[source]:
                if not x.wearer:
                    continue
                near = any(abs(t-x.times[0]-offset) <= .5 for t in starts[other])
                status = ("kept" if x.row in kept else "disputed" if x.row in paired
                          else "nearby" if near else "no-start")
                bracket = min(times) <= x.times[0] <= max(times)
                cover = test.screen(x,src,False,0) is not None
                for radius in (1,2):
                    gates = possible(x,offset,radius,trace) if cover else (0,0,0)
                    if x.row in kept:
                        y = kept[x.row]
                        assert y == paired[x.row]
                        assert max(abs(j-i-offset) for i,j in zip(x.times,y.times)) <= radius
                        _, shallow, moving, hit = test.screen(y,dest,True,0)
                        if shallow and moving == "clear":
                            assert gates[1] and hit <= gates[2]
                    records.append((radius,source,other,x.row,"fast" if x.fast else "slow",
                                    status, int(bracket), *gates))
    assert sum(r[0]==1 and r[5]=="kept" for r in records)==len(kept)==97
    fields = "radius_s source other row tempo link bracket covered clear onset"
    if details:
        print(fields)
        for r in records:
            print(*r)
    print("radius bracket day tempo total kept disputed nearby no-start covered clear onset")
    for radius,bracket in product((1,2),(0,1)):
        for day in sorted({r[1][:3] for r in records}):
            for tempo in ("fast","slow"):
                q = [r for r in records if r[0]==radius and r[6]>=bracket
                     and r[1][:3]==day and r[4]==tempo]
                counts = Counter(r[5] for r in q)
                print(radius,bracket,day,tempo,len(q),
                      *(counts[c] for c in ("kept","disputed","nearby","no-start")),
                      *(sum(r[j] for r in q) for j in (7,8,9)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    audit(args.inputs, args.details)
