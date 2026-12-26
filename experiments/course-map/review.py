"""Checks made after the score, in an internal review by a second agent of the same kind: turns planted in the real headings, sample counts, and fresh chance seas

    review.py DATA
"""
import sys, time
import numpy as np, course_map as cm, data as d
from itertools import permutations
from concurrent.futures import ThreadPoolExecutor
def memo(f):
    s={}
    def g(*a,key=None):
        k=str([type(x).__name__ if not isinstance(x,str) else x for x in a]) if key is None else key
        if k not in s: s[k]=f(*a)
        return s[k]
    return g
d.depths,d.clicks,d.codas=memo(d.depths),memo(d.clicks),memo(d.codas)
sh=d.shared; S={}
def shared(a,b):
    k=(len(a),len(b),a[0],b[0]);
    if k not in S: S[k]=sh(a,b)
    return S[k]
d.shared=shared; hd=d.heard; HH={}
def heard(c,o,q,s,b):
    k=(len(c),c[0],len(s),s[0])
    if k not in HH: HH[k]=hd(c,o,q,s,b)
    return HH[k]
d.heard=heard; DR=cm.directions; base={}
def dirs(a,Z):
    if not base: base.update(DR(a,Z))
    return PL if PL else base
cm.directions=dirs; PL=None
a=(sys.argv[1]+"/S06",sys.argv[1]+"/clall.txt",sys.argv[1]+"/retag.csv")
t=time.time(); cm.load(*a); print("load",time.time()-t); G=cm.G
print("listener moments",sum(len(q["k"]) for q in G["L"].values()))
def counts(move):
    n=0;ev=np.zeros(9,int);tot=0; L=set(); days={}
    for x,c in permutations(sorted(d.ADD),2):
        if x[:8]!=c[:8] or x not in G["L"] or c not in G["cue"] or (move==2 and c in cm.BROKEN): continue
        q,(did,now)=G["L"][x],G["doing"][c]; k=q["k"]+q["t0"]-G["first"][c]; ok=(k>=330)&(k<len(now)); k=np.where(ok,k,0); inr=ok.sum()
        ok&=G["fine"][c][k]&~np.isnan(did[k]).any(1); K=np.zeros((len(ok),9)); K[ok]=G["cue"][c][k[ok]]
        ev+=(np.diff(np.r_[np.zeros((1,9)),K],axis=0)>0).sum(0).astype(int); n+=ok.sum(); tot+=inr; L.add((x[:8],x,k.size)); days[x[:8]]=days.get(x[:8],0)+int(ok.sum())
        LM.setdefault(move,{}).setdefault(x,np.zeros(len(ok),bool)); LM[move][x]|=ok
    print("move",move,"overlapping listener-caller moments",tot,"used",n,"distinct listener moments used",sum(v.sum() for v in LM[move].values()),"by date",days,"cue events",dict(zip(d.CUES,ev)))
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
print("listeners used", sorted({x for x,c in permutations(sorted(d.ADD),2) if x[:8]==c[:8] and x in G["L"] and c in G["cue"]}), "tags without click cues", [t for t in d.ADD if t not in G["cue"]])
def nul(i): return cm.one((i,{}))
def plant(a):
    global PL
    j,deg,seed=a; rng=np.random.default_rng([seed,j,deg]); by={t:int(rng.choice([-1,1])*rng.integers(600,2401)) for t in d.ADD}
    PL={}
    PL2=dict(base)
    for x in G["L"]:
        v=np.diff(base[x]); a_=np.zeros(len(v)); n=np.arange(len(v))
        for c in d.ADD:
            if c!=x and c[:8]==x[:8] and c in G["cue"]:
                q=G["cue"][c][:,j]; on=np.flatnonzero(np.diff(np.r_[0,q])>0)+G["first"][c]-by[c]-cm.G["first"][x]
                for o in on:
                    if 0<=o<len(v): a_+=rng.choice([-1,1])*np.radians(deg)*np.clip((n-o)/60,0,1)
        PL2[x]=np.r_[0,np.cumsum(v*np.exp(1j*a_))]
    PL=PL2; cm.load(*a_args); r=np.array([cm.cells(m,by) for m in range(3)]); PL=None; cm.load(*a_args)
    return j,deg,r
a_args=a
if __name__=="__main__":
    LM={}; counts(0); counts(2)
    if 1:
        null=np.array([nul(i) for i in range(20000,20400)])
        real=np.array([cm.cells(m,None) for m in range(3)]); b,s,z,p,top,crit=cm.scale(real,null); print("fresh 999 seas: top |z|",np.abs(z).max().round(2),"map p",round(top,4),"crit",round(crit,2),flush=True)
        f=lambda q:q[...,0,:]/(q[...,1,:]+1e-9); m0=f(null).mean(0)
        job=[(j,g,s_) for j in (3,7) for g in (30,60) for s_ in range(10)]
        out=[plant(q) for q in job]
    for j in (3,7):
        for g in (30,60):
            e=np.array([f(r)[:,j]-m0[:,j] for J,Q,r in out if (J,Q)==(j,g)]); zz=e/s[:,j]
            print("planted",g,"deg turn within a minute after",d.CUES[j],"-> estimated effect, 1 and 3 min:",e.mean(0)[:2].round(1),"cell found",(np.abs(zz[:,:2])>1.96).mean(0).round(2),"map-level found",(np.abs(zz[:,:2])>crit).mean(0).round(2))
