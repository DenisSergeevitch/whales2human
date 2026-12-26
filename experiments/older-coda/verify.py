"""Separate overlap test by interval degrees and vectorized score recount."""
from pathlib import Path
import collections
import sys
import numpy as np
import soundfile as sf
import xlrd

def check(folder):
    d={}
    for file, corpus in [("inputs","S04"),("paired-opening","Remote")]:
        for line in Path("experiments", file+".sha256").read_text().splitlines():
            if line.endswith(".xls") and " "+corpus+"/" in line:
                stem=Path(line.split()[-1]).stem
                d[stem]=folder/Path(line.split()[-1]).name
    groups=collections.defaultdict(list)
    sig=collections.Counter()
    for name,p in sorted(d.items()):
        may=name.startswith("sw")
        src=p.with_suffix(".flac" if may else ".WAV")
        sheet=xlrd.open_workbook(p).sheet_by_index(0)
        events=[]
        with sf.SoundFile(src) as f:
            r=f.samplerate
            for row in range(int(may),sheet.nrows):
                ticks=[v for v in sheet.row_values(row)[4*may:] if isinstance(v,float) and np.isfinite(v)]
                if not ticks:
                    continue
                a,b=np.rint([ticks[0]*r,ticks[-1]*r]).astype(int)+[-round(r*.002),round(r*.018)]
                assert 0<=a<b<=len(f) and len(ticks)>=3 and np.all(np.diff(np.rint(np.array(ticks)*r))>0)
                f.seek(a)
                # Python bytes compare the full array after a hash collision.
                buf=f.read(b-a,dtype="float32",always_2d=True)[:,0].tobytes()
                sig[buf]+=1
                events.append((a,b,min(2,max(0,len(ticks)-4)),buf))
        events.sort(key=lambda x:x[0])
        a,b=np.array([r[:2] for r in events]).T
        hits=np.sum((a[:,None]<b[None,:])&(b[:,None]>a[None,:]),axis=1)
        tag=name[:5] if may else name[:6]
        groups[tag].append([(u,z,h) for (_,_,u,z),h in zip(events,hits)])
    cubes=[]
    for tag, files in sorted(groups.items()):
        t=np.zeros((3,3,3),int)
        for file in files:
            stack=[]
            for u,z,h in file:
                if h!=1 or sig[z]>1:
                    stack.clear()
                else:
                    stack.append(u)
                    if len(stack)==3:
                        t[tuple(stack)]+=1
                        stack.clear()
        print(tag,t.sum())
        cubes.append(t)
    scores=[]
    for t in cubes:
        a=sum(cubes)-t
        p=(a.sum(axis=0)+1)/(a.sum(axis=(0,2))[:,None]+3)
        q=(a+6*p)/(a.sum(axis=2)[:,:,None]+6)
        scores.append((t*np.log2(q/p)).sum()/t.sum())
    print(np.round(scores,6), np.round(np.mean(scores),6))
if __name__=="__main__":
    check(Path(sys.argv[1]))
