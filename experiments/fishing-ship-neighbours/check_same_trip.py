"""Reviewer's probes, chosen after the score. Unlike check.py this one uses the made-up worlds and the table of stay.py.

python3 -I check_same_trip.py LINES.tsv > check_same_trip.txt     about 5 minutes

Could the same-trip comparison of after.py (part 4) have seen whales that leave? And how much do the comparison windows overlap with the time after an arrival?
"""
import os
import sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, stay
from lines import load
T=load(sys.argv[1]); idx=stay.pieces(T); N=[[float(x.sperm>0) for x in t] for t in T]
arr=collections.defaultdict(list)
for x in idx:
    if T[x[0]][x[1]].killer: arr[x[0]].append(x[1])
# clean: drop from comparison windows any line at/after the first killer line (censor); 
def cens(idx,mode):
    out=[]
    for n,i,past,nxt,late,fake,old in idx:
        t=T[n]
        if not t[i].killer:
            if mode=="censor":
                k=next((j for j in nxt if t[j].killer),None)
                if k is not None: nxt=[j for j in nxt if j<k]
        out.append((n,i,past,nxt,late,fake,old))
    return out
R0=stay.table(T,N,idx,"next")
# share of comparison weight on lines within 72 h after a scored arrival
def after(n,k): return any(0<=T[n][k].time-T[n][a].time<=72 for a in arr[n])
tot=con=0; 
for n,i,past,nxt,*_ in idx:
    if T[n][i].killer or not any(N[n][j] for j in past) or len(nxt)<2: continue
    tot+=1; con+=np.mean([after(n,k) and k>=min(a for a in arr[n]) for k in nxt]) if arr[n] else 0
print("comparison lines weight that lies within 72 h after a scored arrival: %.3f of %d"%(con/tot,tot))
def show(name,ix):
    for c,a in stay.losses(stay.table(T,N,ix,"next"),1000,1,("all","clear","with")).items(): print(name,c,int(a[0,2]),"noted %.3f exp %.3f"%(a[0,0],a[0,1]),"missing %+.2f (%+.2f to %+.2f)"%stay.loss(a)[:3],flush=True)
show("as is",idx); show("comparison windows end at first killer whales",cens(idx,"censor"))
# compare clear with clear only
Rz=R0[R0[:,4]==0]; 
a=stay.losses(Rz,1000,1)["all"]; print("clear, model learned from clear lines only: noted %.3f exp %.3f"%(a[0,0],a[0,1]),"missing %+.2f (%+.2f to %+.2f)"%stay.loss(a)[:3])
def four(N,cut):
    R=stay.table(T,N,idx,"next"); 
    if cut: R=R[R[:,4]==0]
    m=collections.defaultdict(list)
    for r in R: m[int(r[0]),int(r[1]),r[2],r[8]].append(r[6])
    L={k:np.mean(v) for k,v in m.items()}; d=[];ov=[]
    by=collections.defaultdict(list)
    for (n,i,c,l),v in L.items():
        if not c: by[n,l].append((i,v))
    nx={(x[0],x[1]):set(x[3]) for x in idx}
    for (n,i,c,l),v in L.items():
        if c and by[n,l]:
            d.append(v-np.mean([x[1] for x in by[n,l]]))
            ov.append(np.mean([len(nx[n,j]&nx[n,i])>0 for j,_ in by[n,l]]))
    return np.mean(d),np.mean(ov)
print("same-trip check, real: all %+.3f clear %+.3f; share of its comparison windows that share next lines with the arrival's own window %.2f"%(four(N,0)[0],four(N,1)[0],four(N,0)[1]))
for size in (0,.25,.33,.5,1):
    A=[];B=[];M=[]
    for r in range(60):
        rng=np.random.default_rng([r,99]); w=stay.world(T,rng); s=stay.plant(T,w,rng,"leave 72 h",size) if size else w
        A.append(four(s,0)[0]);B.append(four(s,1)[0])
    print("made-up, leave 72 h after %.2f of arrivals: same-trip difference all %+.3f (sd %.3f) clear %+.3f (sd %.3f); runs with clear <= -0.03: %.0f%%, > -0.08: %.0f%%"%(size,np.mean(A),np.std(A),np.mean(B),np.std(B),100*np.mean(np.array(B)<=-.03),100*np.mean(np.array(B)>-.08)),flush=True)
