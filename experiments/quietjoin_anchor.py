"""T-789. Look for individual March 31 codas in clips with the known crop format."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_march import ROWS, SEC, detector, distinct, read

TOL = 1500   # units of 0.1 microsecond
MATE = {i+k: i+1-k for pair in ROWS for i in pair for k in (0, 1)}


def companion(rows, call):
    candidates = [r for r in rows if r.rec == call.rec and r.start != call.start and r.steps]
    if call.row in MATE:
        return next(r for r in candidates if r.row == MATE[call.row])
    if candidates:
        return min(candidates, key=lambda r: (abs(r.start-call.start), r.row))


def jobs(path):
    records = read(path)
    for tag in ("sw090a", "sw090b"):
        calls = records[tag]
        keep = [r for r in calls if "_" in r.rec and r.steps
                and (len(r.steps) >= 4 or r.row in MATE)]
        print(tag, len(calls), len(keep), Counter(len(r.steps)+1 for r in keep))
        for call in keep:
            if call.day != "2015-03-31":
                raise ValueError(call.day)
            mate = companion(calls, call)
            ticks = tuple(accumulate(call.steps, initial=0))
            context = []
            if mate:
                other = accumulate(mate.steps, initial=mate.start-call.start)
                context = [(i,t) for i,t in enumerate(other) if min(abs(t-v) for v in ticks)>SEC//500]
            yield call.row, "forward", ticks, context
            yield call.row, "reverse", tuple(accumulate(reversed(call.steps), initial=0)), []


def verify(points, anchor, ticks, fs):
    """Use integer sample cross-products from right to left, anchor fixed."""
    j = len(points)
    for gap in reversed(ticks[1:]):
        j = bisect_right(points, anchor+(gap+TOL)*fs//SEC, 0, j)-1
        if j<0 or points[j]<=anchor or (points[j]-anchor)*SEC < (gap-TOL)*fs:
            return False
    return True


def main(table, dialogue, folder):
    detector.clips.check(folder)
    items = list(jobs(table))
    assert {j[0] for j in items if j[0] in MATE} == set(MATE)
    rows = {r["row"]:r for seq in detector.order.load(dialogue).values() for r in seq}
    controls = {1258:56, 1260:58}
    passed = set()
    origins, channels = Counter(), Counter()
    counts = defaultdict(list)
    second = np.array([j[2][1] for j in items])
    for number in range(1,1502):
        fs, pcm = detector.clips.pcm(folder,number)
        peaks = detector.peaks(detector.filtered(pcm,fs),round(fs/1000))
        fits = defaultdict(list)
        for ch,mask in enumerate(peaks.T,1):
            channels[fs] += 1
            points = np.flatnonzero(mask)
            scaled = points*SEC
            refs = points[abs(2*points-fs)*250 <= fs]
            origins[fs] += bool(len(refs))
            for first in refs.tolist():
                if number in controls and abs(2*first-fs)*500<=fs:
                    t = np.rint(detector.anchors(rows[controls[number]])*SEC).astype(int).tolist()
                    if distinct(points,first,t,fs,TOL) and verify(points,first,t,fs):
                        passed.add((number,ch))
                # Candidate filter checks only the next mark. Compare left
                # and right searches before checking complete templates.
                expected = first*SEC+fs*second
                start = np.searchsorted(scaled,expected-fs*TOL)
                stop = np.searchsorted(scaled,expected+fs*TOL,side="right")
                for ix in np.flatnonzero(start<stop):
                    row,kind,ticks,context = items[ix]
                    short = distinct(points,first,ticks[:5],fs,TOL)
                    assert short == verify(points,first,ticks[:5],fs)
                    if not short:
                        continue
                    label = "short" if len(ticks)<5 else "long"
                    if label == "long":
                        counts[kind,label,"five"].append((row,number,ch))
                    full = distinct(points,first,ticks,fs,TOL)
                    assert full == verify(points,first,ticks,fs)
                    if not full:
                        continue
                    counts[kind,label,"whole"].append((row,number,ch))
                    covered = [(i,t) for i,t in context if 0 <= first*SEC+t*fs <= (len(mask)-1)*SEC]
                    found = {i for i,t in covered if distinct(points,first,[t],fs,TOL)}
                    fits[row,kind,label].append((ch,first,found))
                    print("full",row,kind,len(ticks),number,fs,ch,first,len(covered),len(found))
        for (row,kind,label),seq in fits.items():
            for a,u,f in seq:
                for b,v,g in seq:
                    if a==1 and b==2 and abs(u-v)*1000<=fs:
                        counts[kind,label,"both"].append((row,number,0))
                        if kind=="forward" and label=="long" and len(f & g)>=3:
                            print("lead",row,number)
    assert passed == {(i,j) for i in controls for j in (1,2)}
    print("controls",sorted(passed),"channels",channels,"with anchor",origins)
    for kind in ("forward","reverse"):
        for label in ("long","short"):
            for level in ("five","whole","both"):
                if level=="five" and label=="short":
                    continue
                hits = counts[kind,label,level]
                print(kind,label,level,"rows files views disputed rows",
                      len({t[0] for t in hits}),len({t[1] for t in hits}),len(set(hits)),
                      len({t[0] for t in hits if t[0] in MATE}))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
