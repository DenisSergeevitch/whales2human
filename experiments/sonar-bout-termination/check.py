"""Independent row-based recount of the frozen matched pause comparison."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import math
import random
import sys
from itertools import product

PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
CLUSTER = {"241a":"241","241b":"241","243a":"243","244a":"244-245","245a":"244-245","248b":"248","250a":"250","253b":"253","253c":"253","254a":"254","255b":"255","255c":"255","255d":"255","259a":"259","259b":"259"}

def read(path):
    import rdata
    p=Path(path)
    assert sha256(p.read_bytes()).hexdigest()==PIN
    d=rdata.read_rda(p); m=d["mtab"]
    names=m["ind"].tolist(); tm=m["datetime"].tolist(); buzz=m["BUZZ_pres"].tolist(); state=m["state"].tolist()
    ts=m["TS"].tolist(); ns=m["NS"].tolist(); level=m["SEL_max_incr"].tolist(); baseline=d["fitBool_baseline"]
    data=defaultdict(list)
    for n,t,b,s,x,y,l,base in zip(names,tm,buzz,state,ts,ns,level,baseline):
        tag=str(n).replace("sw19_","")
        if tag not in CLUSTER: continue
        event="SON" if l>0 else "NS" if bool(y) else "BASE" if bool(base) and not bool(x) and not bool(y) else "OTHER"
        data[tag].append([round(t),b,str(s),event])
    for tag,rows in data.items():
        rows.sort(key=lambda r:r[0]); first=next((j for j,r in enumerate(rows) if r[3] in ("SON","NS")),len(rows))
        for j in range(first,len(rows)):
            if rows[j][3]=="BASE": rows[j][3]="OTHER"
    return data

def intact(rows,a,b):
    return a>=0 and b<len(rows) and all(rows[j+1][0]-rows[j][0]==60 for j in range(a,b))

def ended(rows,start):
    for q in range(start,start+10):
        if intact(rows,q,q+4) and all(rows[k][1] is not None and rows[k][1]==0 for k in range(q,q+5)):
            return 1
    return 0

def run(path):
    data=read(path); items=[]
    for tag,rows in data.items():
        i=0; order=0
        while i<len(rows):
            if rows[i][3]!="SON": i+=1; continue
            stop=i+1
            while stop<len(rows) and rows[stop][3]=="SON": stop+=1
            order+=1; prior=rows[i-5:i]
            if i>=5 and intact(rows,i-5,i-1) and intact(rows,i,stop-1) and all(r[1] is not None for r in prior):
                stratum=min(2,sum(r[1] for r in prior)); refs=0
                for q in range(5,i):
                    h=rows[q-5:q]
                    if rows[q][3]=="BASE" and all(r[1] is not None for r in h) and intact(rows,q-5,q-1) and min(2,sum(r[1] for r in h))==min(2,stratum): refs+=1
                active=sum(r[1] for r in prior)>=1
                complete=intact(rows,i, i+13)
                if refs>=20 and active and complete:
                    t=rows[i][0]; state=rows[i-1][2]; matches=[]
                    for c in range(5,len(rows)-13):
                        if not intact(rows,c-5,c+13): continue
                        w=rows[c-5:c+14]
                        if not all(r[3]=="BASE" and r[1] is not None for r in w): continue
                        if sum(r[1] for r in rows[c-5:c])!=sum(r[1] for r in prior) or rows[c-1][2]!=state: continue
                        delta=abs((rows[c][0]-t)%86400); delta=min(delta,86400-delta)
                        if delta<=3600: matches.append(ended(rows,c))
                    items.append((tag,order,ended(rows,i),matches))
            i=stop
    by=defaultdict(list)
    for tag,order,y,cs in items:
        if cs: by[CLUSTER[tag]].append(y-sum(cs)/len(cs))
    gr={g:sum(v)/len(v) for g,v in by.items()}
    mean=sum(gr.values())/len(gr) if gr else math.nan
    rng=random.Random(0); boot=sorted(sum(rng.choice(list(gr.values())) for _ in gr)/len(gr) for _ in range(10000)) if gr else []
    low=boot[int(.025*(len(boot)-1))] if boot else math.nan
    vals=list(gr.values()); perm=[sum(a*b for a,b in zip(sign,vals))/len(vals) for sign in product((-1,1),repeat=len(vals))] if vals else []
    p=sum(x>=mean-1e-12 for x in perm)/len(perm) if perm else math.nan
    loo=[sum(x for j,x in enumerate(vals) if j!=i)/(len(vals)-1) for i in range(len(vals))] if len(vals)>1 else []
    print("eligible",len(items),"matched",sum(bool(x[3]) for x in items),"groups",len(gr),"mean_rd",mean,"signflip_p",p,"boot95_lo",low,"loo_range",(min(loo),max(loo)) if loo else None)
    for g in sorted(gr): print("GROUP",g,"n",len(by[g]),"RD",gr[g])
    for x in items: print("EPISODE",x[0],x[1],"event",x[2],"controls",len(x[3]),"control_stops",sum(x[3]))

if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: check.py Supplementary_data.Rdata")
    run(sys.argv[1])
