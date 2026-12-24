"""Recount via pinned parent XML reader and independent all-pairs matrices."""
import collections as C
import csv, hashlib, itertools, runpy, sys
from pathlib import Path
import numpy as np

def main(book,manifest,verifier,details):
    assert hashlib.sha256(Path(verifier).read_bytes()).hexdigest()=="c5d1b7ceb3992eedf6f975f16db012a8ed1dee94c95bd292b9dc4f6bd6c555bb"
    sys.argv=[verifier,book,manifest]
    v=runpy.run_path(verifier,run_name="__main__")
    marks,bad,chosen,ints,records=(v[x] for x in ("marks","bad","chosen","ints","records"))
    links=C.defaultdict(list); pairs={}
    for d,primary in sorted(chosen.items()):
        tags={m[1] for m in marks.values() if m[0]==d and m[1]!=primary}
        for alt in sorted(tags):
            xr=[i for i,m in marks.items() if m[:2]==(d,primary) and i not in bad]
            yr=[i for i,m in marks.items() if m[:2]==(d,alt) and i not in bad]
            raw=[]
            for n in {len(marks[i][6]) for i in xr} & {len(marks[j][6]) for j in yr}:
                xx=[i for i in xr if len(marks[i][6])==n]
                yy=[j for j in yr if len(marks[j][6])==n]
                a=np.array([marks[i][6] for i in xx]);b=np.array([marks[j][6] for j in yy])
                hits=np.argwhere(np.max(np.abs(a[:,None,:]-b[None,:,:]),axis=2)<2000)
                raw.extend((xx[i],yy[j],marks[yy[j]][5]-marks[xx[i]][5]) for i,j in hits)
            bins=C.Counter(t//1000000 for i,j,t in raw)
            best=max(bins.values(),default=0)
            if best<5 or list(bins.values()).count(best)>1:
                pairs[d,primary,alt]=(len(raw),best,0,0,0);continue
            key=next(k for k,n in bins.items() if n==best)
            median=np.median([t for i,j,t in raw if t//1000000==key])
            near=[(i,j,t) for i,j,t in raw if abs(t-median)<=100000]
            un=[(i,j,t) for i,j,t in near if sum(x==i for x,y,z in near)==1 and sum(y==j for x,y,z in near)==1]
            dt=np.array([marks[i][5] for i,j,t in un]);o=np.array([t for i,j,t in un])
            delta=dt[None,:]-dt[:,None]
            close=(np.abs(o[None,:]-o[:,None])<=100000)&(np.abs(delta)<=60000000)
            flank=((close&(delta<0)).any(axis=1)&(close&(delta>0)).any(axis=1))
            credits=0
            for (i,j,t),ok in zip(un,flank):
                if ok and marks[i][3]!=marks[j][3]:links[i].append(j);credits+=1
            pairs[d,primary,alt]=(len(raw),best,len(un),int(flank.sum()),credits)
    for k,z in pairs.items():print("CHECK PAIR",*k,*z)
    assert sum(z[4] for z in pairs.values())==75
    link={i:js[0] for i,js in links.items() if len(js)==1}
    ends={b:(a,end) for vals in ints.values() for a,b,end,age in vals}
    def inspect(b,t):
        a,end=ends[b]
        if a not in link or b not in link:return 0,"","",()
        ma,mb=marks[link[a]],marks[link[b]]
        if ma[:3]!=mb[:3]:return 0,"","",()
        rr=[(i,t-v[5]) for i,v in marks.items() if v[:3]==marks[b][:3] and v[3]=="0" and i not in bad]
        actual=sorted(i for i,age in rr if 200000<age<=1200000)
        decoy=sorted(i for i,age in rr if 1400000<age<=2400000)
        cc=actual+decoy
        if not cc or any(i not in link or marks[link[i]][:3]!=ma[:3] for i in cc):return 1,ma[1],"",tuple(sorted(cc))
        return 2,ma[1],str(int(bool(actual))),tuple(sorted(cc))
    observed={}
    for b,r in records.items():
        age=r[5];case=inspect(b,marks[b][5])
        for c in map(int,r[-1].split(";")):
            control=inspect(c,ends[c][1]+age)
            wins=case[0]==control[0]==2 and case[1]==control[1] and case[2]!=control[2]
            observed[b,c]=case,control,int(wins)
    with open(details,newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(observed)==4752
    seen={}
    def rowgroup(r,p):
        return int(r[p+"_stage"]),r[p+"_alt"],r[p+"_actual"],tuple(sorted(int(i) for i in r[p+"_cue_rows"].split(",") if i))
    for r in rows:
        k=int(r["case"]),int(r["control"])
        a,b,w=observed[k]
        assert (a,b,w)==(rowgroup(r,"case"),rowgroup(r,"control"),int(r["qualifies"])),(k,a,b,w,r)
        seen[k[0]]=a[0]
    print("MATCH ALL 4752 uses; cases",C.Counter(seen.values()),"controls",C.Counter(b[0] for a,b,w in observed.values()),"qualified",sum(w for a,b,w in observed.values()))

if __name__=="__main__":
    main(*sys.argv[1:])
