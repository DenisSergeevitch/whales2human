"""Diagnostic registered after the forecast, before counting order."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forecast as f
import numpy as np


def main(folder):
    tags, clean = f.load(folder)
    data = f.build(tags,clean)
    folds = f.Folds(data)
    print("block cues B_before tie after nearbyB inForecast nearbyB A_before tie after gainCueWithout")
    total = np.zeros(10,dtype=int)
    for i,pair in enumerate(f.PAIRS):
        counts = np.zeros(10,dtype=int)
        for row in data[(data[:,0]//2==i)&(data[:,3+f.CUE]==1)]:
            d,s = map(int,row[:2])
            a,b = (tags[n] for n in f.DIR[d])
            t = s+1000
            x = a.buzz[a.buzz.searchsorted(s)]
            j = b.rc.edges.searchsorted(s)
            assert j%2==1 and s<=x<t
            end = b.rc.edges[j]
            near = np.any(abs(b.buzz-end)<=2000)
            counts[0] += 1
            if end<t:
                counts[1 if end<x else 2 if end==x else 3] += 1
                counts[4] += near
            elif end<t+20000:
                counts[5] += 1
                counts[6] += near
            if not row[3+f.A_LAST]:
                k = a.rc.edges.searchsorted(t)
                assert k%2==0 and k>0
                stop = a.rc.edges[k-1]
                counts[7 if stop<x else 8 if stop==x else 9] += 1
        removed = folds.score("order",omit=i,quiet=True)
        print(pair[0],*counts,f"{f.gain(removed,cue=True):+.7f}")
        total += counts
    print("total",*total)
    for name,rows in [("same",data),("same-clean",f.build(tags,clean,"clean"))]:
        # A gap is seconds / 10. A last end at s is included.
        same = rows[(rows[:,3+f.A_LAST]==0)&(rows[:,3+23]<=.1)]
        print(name,"A B buzz other")
        for d,(a,b) in enumerate(f.DIR):
            cue = same[same[:,0]==d,3+f.CUE]
            print(a,b,int(cue.sum()),int(len(cue)-cue.sum()))
        f.Folds(same).score(name,detail=True)


if __name__=="__main__":
    main(sys.argv[1])
