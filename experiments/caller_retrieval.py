"""Exploratory verification across deployments and S07 listening candidates."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
import sys
import numpy as np
from scipy.io import wavfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
import caller_transfer as ct
from trio_links import ratio,gaps


def retrieval(tags,names):
    blocks={t:np.array([np.median([v for _,v in series[j:j+5]],axis=0)
                       for j in range(0,len(series)-4,5)]) for t,series in tags.items()}
    distance=defaultdict(dict)
    for t,u in combinations(blocks,2):
        if ct.date(t)==ct.date(u):
            continue
        diff=blocks[t][:,None,:]-blocks[u][None,:,:]
        ipi=np.abs(diff[:,:,0])/.1
        spec=np.sqrt(np.mean(diff[:,:,1:]**2,axis=-1))
        m=np.median([ipi,spec,np.hypot(ipi,spec)],axis=(1,2))
        distance[t][u]=distance[u][t]=m
    counts=Counter(names[t] for t in tags)
    pos=[(t,u) for t in tags for u in distance[t] if t<u and names[t]==names[u]]
    print("track pairs",sum(map(len,distance.values()))//2,"positive",len(pos))
    for t,u in pos:
        print("same",names[t],t,u,np.round(distance[t][u],4))
    for recurrent in (False,True):
        byname=defaultdict(list)
        for t in tags:
            same=[x for u,x in distance[t].items() if names[t]==names[u]]
            other=[x for u,x in distance[t].items() if names[t]!=names[u]
                   and (not recurrent or counts[names[u]]>=2)]
            if not same or not other:
                continue
            trial=np.mean([(s<o)+.5*(s==o) for s in same for o in other],axis=0)
            byname[names[t]].append(trial)
        vectors=[q for values in byname.values() for q in values]
        omitted=[np.mean([q for n,v in byname.items() if n!=name for q in v],axis=0) for name in byname]
        print("recurrent-only",recurrent,"queries",len(vectors),"IPI spectrum combined",
              "means",np.round(np.mean(vectors,axis=0),4),
              "omit lo/hi",np.round(np.min(omitted,axis=0),4),np.round(np.max(omitted,axis=0),4))
        for name,v in sorted(byname.items()):
            print("  ",name,np.round(np.mean(v,axis=0),4))


def lookup(data,tags,names):
    eligible={i for rows in tags.values() for i,_ in rows[:len(rows)//5*5]}
    source=next(ct.load(data))
    calls={idx:r for idx,r in enumerate(source,2) if 5<=int(r["nClicks"])<=41}
    spans={i:(1+sum(gaps(r)))*120000 for i,r in calls.items()}
    matches=[]
    manifest=Path(__file__).parent/"lead-runs/clips.sha256"
    for line in manifest.read_text().splitlines():
        digest,name=line.split()
        path=data/name
        assert sha256(path.read_bytes()).hexdigest()==digest
        rate,x=wavfile.read(path,mmap=True)
        assert rate==120000 and x.shape[1]==2
        matches.extend((i,path) for i in spans if abs(len(x)-spans[i])<=1)
    count1,count2=map(Counter,zip(*matches))
    flags=Counter()
    for i,path in matches:
        if count1[i]>1 or count2[path]>1:
            continue
        flags["unique"]+=1
        r=calls[i]
        _,x=wavfile.read(path)
        deriv=np.diff(x.astype(float),axis=0,prepend=0)
        g=gaps(r)
        a,b=[min(ratio(deriv,round(t*120000)) for t in accumulate(seq,initial=Decimal(".5")))
             for seq in (g,g[::-1])]
        flags["forward"]+=int(a>=4)
        flags["reverse"]+=int(b>=4)
        if a>=4 and b<4 and r["codaNUM2018"] in eligible:
            flags["accepted"]+=1
            print("audio",r["Tag"],names[r["Tag"]],path.name,r["codaNUM2018"],i,r["nClicks"],
                  round(float(a),1),round(float(b),2))
    print("links",len(calls),len(matches),dict(flags))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--listen",action="store_true")
    args=p.parse_args()
    tags,names=ct.features(args.data)
    retrieval(tags,names)
    if args.listen:
        lookup(args.data,tags,names)
