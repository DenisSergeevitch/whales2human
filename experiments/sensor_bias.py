"""Same-click transfer using the first usable pair as reference."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sensor_shape as s

root = Path(sys.argv[1])
files = {'sw140a_Coda_15','sw140a_Coda_16','sw140b_Coda_19','sw140b_Coda_21'}
manifest=s.manifest
try:
    s.manifest=lambda name:{k:v for k,v in manifest(name).items() if Path(k).stem in files}
    calls,audio=s.may_inputs(root)
finally:
    s.manifest=manifest
assert set(audio)==files
marks = {f:np.concatenate([c.marks for c in seq]) for f,seq in calls.items()}


def rms(x):
    return np.sqrt(np.mean(x*x,axis=-1))*10/np.log(10)


for key,group in s.links(calls,False):
    counts = Counter()
    scores = []
    for a,b,_ in group:
        diffs = []
        indices = []
        for j,times in enumerate(zip(a.marks,b.marks),1):
            views = list(zip(key,times))
            cuts = [s.cut(audio[f],t,60000) for f,t in views]
            if any(len(x)!=1500 for x in cuts):
                counts['boundary']+=1
                continue
            if any(np.sum(abs(marks[f]-t)<=1200)>1 for f,t in views):
                counts['crowded']+=1
                continue
            p,q = [s.measure(x,60000) for x in cuts]
            if p[1] or q[1]:
                counts['clipped']+=1
                continue
            if min(p[0],q[0])<5:
                counts['weak']+=1
                continue
            indices.append(j)
            diffs.append(np.subtract(q[2],p[2]))
        print(a.row,b.row,indices,end=' ')
        if len(diffs)<2:
            counts['unused']+=len(diffs)
            print('skip')
            continue
        counts['anchor']+=1
        counts['test']+=len(diffs)-1
        d=np.array(diffs)
        raw=rms(d[1:]).mean(axis=0)
        fixed=rms(d[1:]-d[0]).mean(axis=0)
        scores.append(np.array([raw,fixed,raw-fixed]))
        print(scores[-1].T.round(3).tolist())
    print(key,counts)
    if scores:
        x=np.stack(scores)
        print('medians',np.median(x,axis=0),'wins',(x[:,2]>0).sum(axis=0))
        if len(x)>1:
            loo=np.array([np.median(np.delete(x[:,2],i,axis=0),axis=0) for i in range(len(x))])
            print('delete one',loo.min(axis=0),loo.max(axis=0))
