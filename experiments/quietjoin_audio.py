"""T-789. Search WhAM for pooled eight-mark patterns and decoys."""
import sys
from pathlib import Path
from collections import defaultdict, Counter
from itertools import accumulate
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import two_tag_audio as detector
from quietjoin_transfer import read, SEC


def patterns(path):
    rows = {c.row:c for seq in read(path).values() for c in seq}
    for label,i in (("sw119a",3509),("sw119b",3604)):
        a,b = rows[i],rows[i+1]
        assert a.tag == b.tag == label and a.start < b.start
        x = list(accumulate(a.steps,initial=0))
        y = list(accumulate(b.steps,initial=b.start-a.start))
        assert sorted(map(len,[x,y])) == [3,5]
        times = np.asarray(sorted(x+y),dtype=np.int64)
        yield label+" pooled", times
        yield label+" reverse", times[-1]-times[::-1]
        yield label+" delayed", np.asarray(sorted(x+[v+30*SEC//1000 for v in y]))
        single = x if len(x)==5 else y
        yield label+" five", np.asarray(single)-single[0]


def hits(points,rate,ticks,tol):
    # Compare the detector's interpolation-free distance to an
    # independent intersection of inclusive integer sample ranges.
    bound = tol*SEC//1_000_000
    assert min(np.diff(ticks)) > 2*bound and ticks[0] == 0
    peak = detector.residuals(points,rate,ticks/SEC)
    selected = points[peak.max(axis=1)<=tol/1000] if len(points) else points
    ok = points
    for v in ticks[1:]:
        low = ok + ((v-bound)*rate+SEC-1)//SEC
        high = ok + (v+bound)*rate//SEC
        ok = ok[np.searchsorted(points,low)<np.searchsorted(points,high,side="right")]
    assert np.array_equal(selected,ok)
    return len(ok)


def main(retag, dialogue, folder):
    detector.clips.check(folder)
    jobs = list(patterns(retag))
    old = {item["row"]:item for g in detector.order.load(dialogue).values() for item in g}
    controls = {1258:56,1260:58}
    totals = defaultdict(Counter)
    coverage = Counter()
    for clip in range(1,1502):
        rate,wave = detector.clips.pcm(folder,clip)
        peaks = detector.peaks(detector.filtered(wave,rate),round(rate/1000))
        for ch,mask in enumerate(peaks.T,1):
            points = np.flatnonzero(mask)
            coverage[rate] += 1
            if clip in controls:
                known = np.rint(detector.anchors(old[controls[clip]])*SEC).astype(np.int64)
                print("control",clip,ch,*[hits(points,rate,known,t) for t in (150,1000)])
            for name,times in jobs:
                for tol in (150,1000):
                    n = hits(points,rate,times,tol)
                    for group in (["all","120k"] if rate==120000 else ["all"]):
                        totals[group,name,tol][clip,ch] = n
    print("channels", coverage)
    for k,counts in sorted(totals.items()):
        print(*k, "files channels offsets",len({i for i,j in counts if counts[i,j]}),
              sum(n>0 for n in counts.values()),sum(counts.values()))
        if k[-1]==150 and "pooled" in k[1]:
            print("candidate identifiers",[(i,j) for (i,j),n in counts.items() if n])


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
