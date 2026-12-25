"""Earlier dates only. Run from worktree root with the input directory."""
import csv
import sys
from pathlib import Path
from statistics import mean
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masked
import vowel_move as vm

root = Path(sys.argv[1])
md, sp = [{r["codanum"]: r for r in csv.DictReader(vm.checked(root,"S58B/"+file+".csv").open())}
          for file in ("codamd","codasp")]
claims = []
with masked.checked(root,"Assayag/roles.csv").open() as stream:
    for r in csv.DictReader(stream):
        if r["Focal"]=="1.0" or r["Whale"]=="1":
            gaps = [float(r[f"ICI{i}"]) for i in range(1,min(41,int(r["nClicks"])))]
            claims.append((r["Date"][-4:]+r["Tag"][2:5],r["Tag"],gaps,r))


def matched_mse(pool,y,size):
    # Post hoc exact mean Brier over equal-size samples without replacement.
    n=len(pool)
    p=mean(pool)
    variance=0 if n==1 else p*(1-p)*(n-size)/(size*(n-1))
    return (p-y)**2+variance


for field in ("handv","autovbycoda"):
    calls = defaultdict(list)
    for d,t,g,r in claims:
        w,k,n = r["Name"],r["codaNUM2018"],int(r["nClicks"])
        if r["Focal"]!="1.0" or r["Whale"]!="1" or not 4<=n<=41 or min(g)<=0:
            continue
        if any(a==d and b!=t and int(s["nClicks"])==n and max(abs(i-j) for i,j in zip(g,h))<=.002
               for a,b,h,s in claims):
            continue
        m = md.get(k,{})
        v = m if field=="handv" else sp.get(k,{})
        if w in ("","UNID") or any(s.get("focal")!="True" or s.get("whale")!=w for s in (m,v)):
            continue
        if abs(sum(g)-float(m["Duration"]))<=.001 and v.get(field) in ("i","a"):
            calls[r["guy_coda_type"],n].append((d,w,k,int(v[field]=="i")))
    errors = defaultdict(list)
    for rows in calls.values():
        for d,w,k,y in rows:
            pools = [[z for a,b,_,z in rows if a<d and (b==w)==same] for same in (True,False)]
            if all(pools):
                p,q = map(mean,pools)
                size=min(map(len,pools))
                errors[d,w].append(((p-y)**2,(q-y)**2,*(matched_mse(z,y,size) for z in pools)))
                if "--details" in sys.argv:
                    print(d,w,k,y,p,q,*map(len,pools))
    scores = {key:tuple(map(mean,zip(*e))) for key,e in sorted(errors.items())}
    print(field,sum(map(len,calls.values())),sum(map(len,errors.values())))
    for key in scores:
        print(key,len(errors[key]),scores[key])
    for omit in ["all"]+sorted({w for d,w in scores}):
        print(omit,list(map(mean,zip(*(scores[d,w] for d,w in scores if w!=omit)))))
