"""Audit reuse of the two pressure series without scoring a coda response."""
from pathlib import Path
from collections import Counter
import itertools
import math
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    depths,spans,codas,_=verify.raw_data()
    reasons=Counter()
    for block,names in verify.PAIRS.items():
        tags=["sw"+name for name in names.split()]
        data=[]
        raw=eligible=0
        for tag,partner in itertools.permutations(tags):
            a,b=depths[tag],depths[partner]
            valid=Counter()
            for u in codas[tag]:
                if not max(min(a),min(b))<=u<min(max(a),max(b)):continue
                raw+=1
                t,=[k for k in b if k-80000<u<=k-20000]
                q=t-20000
                p=max(k for k in a if k<=q)
                assert q-120000>=max(min(spans[tag]),min(spans[partner]))
                assert q<=min(max(spans[tag]),max(spans[partner]))
                history=[d[end-z*60000] for d,end in [(a,p),(b,t)] for z in range(6)]
                assert math.isfinite(b[t+60000])
                if not all(map(math.isfinite,history)): reasons["missing"]+=1
                elif min(history)<0: reasons["negative"]+=1
                else:
                    valid[(min(t,p)-300000,t+60000)]+=1
                    reasons["eligible"]+=1
                    eligible+=1
            data.extend(valid)
        if not raw: continue
        selected=[]
        for lo,hi in sorted(data,key=lambda x:x[1]):
            if not selected or lo>selected[-1][1]:selected.append((lo,hi))
        best=max(n for n in range(len(data)+1) for subset in itertools.combinations(data,n)
                 if all(b<c or d<a for (a,b),(c,d) in itertools.combinations(subset,2)))
        assert best==len(selected)
        groups=[]
        for lo,hi in sorted(data):
            if not groups or groups[-1][1]<lo:
                groups.append([lo,hi,1])
            else:
                groups[-1][1]=max(groups[-1][1],hi)
                groups[-1][2]+=1
        print(block,"starts",raw,"eligible",eligible,"windows",len(data),
              "component sizes",[g[2] for g in groups],"maximum disjoint",best)
    print("Reasons",dict(reasons))


if __name__=="__main__":
    main()
