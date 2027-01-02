"""the finder of coda.py (find3), where "alike" is a weighed sum of: the click itself, what the ground sends back, what the surface sends back. Weights from pairs.py"""
import numpy as np, coda, echo, pickle
w=coda.w
def prep(z,L,lo=14.):
    k=z["s"]>=lo; z={a:z[a][k] for a in"tswk"}; t,s,W=z["t"],z["s"].astype("f8"),z["w"].astype("f4")
    if len(t)<3: return None
    C=coda.pairs(t,s,W,w._pulses(W)); G,S=echo.grid(z,L); A,B=echo.pairs2(t,s,G,S,C.shape[1]); return z,C,A,B
def mix(C,A,B,use):
    """probability that two clicks are of one caller, as alikeness 0 to 1; a pair that was not compared stays 0"""
    b=use["w"]; v=b[0]+b[1]*C+b[2]*C*C+b[3]*A+b[4]*B; p=1/(1+np.exp(-v)); return np.where(C>0,p,0.).astype("f4")
def find(pr,use=None,low=.1,gap=.9,bonus=.1,slow=.45,inner=.3,margin=0.,most=10,share=.5):
    z,C,A,B=pr; t,s=z["t"],z["s"].astype("f8"); X=C if use is None else mix(C,A,B,use); O={}
    if use is None: low,inner=.3,.45
    for i in range(len(t)):
        S,b,a,u=coda.grow3(i,t,s,X,low,gap,most,bonus,share,0,.1)
        if len(S): S=tuple(sorted(S)); O.setdefault(S,[b,a,u,0])[3]+=1
    R=coda.pick(O,t,s,z["k"],X,slow,inner,margin)
    for r in R:
        S=r["i"]; r["clickalike"]=coda.within(C,S); r["ground"]=coda.within(A,S); r["surface"]=coda.within(B,S)
    return R

def prep_dealt(z,L,lo=14.):
    """the same times, but the clicks with all that follows them dealt out anew among clicks as loud (4 dB)"""
    k=z["s"]>=lo; z={a:z[a][k] for a in"tswk"}; n=len(z["t"])
    if n<3: return None
    G,S=echo.grid(z,L); g=np.random.default_rng(n); i=np.lexsort((g.random(n),z["s"]//4)); order=np.lexsort((np.arange(n),z["s"]//4)); q={a:z[a].copy() for a in"tswk"}; G2,S2=G.copy(),S.copy()
    for a in"swk": q[a][order]=z[a][i]
    G2[order]=G[i]; S2[order]=S[i]; t,s,W=q["t"],q["s"].astype("f8"),q["w"].astype("f4"); C=coda.pairs(t,s,W,w._pulses(W)); A,B=echo.pairs2(t,s,G2,S2,C.shape[1]); return q,C,A,B
