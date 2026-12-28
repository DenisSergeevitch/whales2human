"""Outcome-free synthetic comparison of sequential, bounded mean-gain tests."""
import argparse, json, math
from pathlib import Path
import numpy as np

H=(12,24,48,96,192,384)
F=np.array([1/16,1/8,1/4,1/2,3/4,1.])
BOUNDS=(.19,1.)
MARGINS=(0.,.01)
N=12000
SEED=20261228
def key(B,mu):return f"B={B:g},mu={mu:g}"
def threshold(n,k,B,mu):
    plus=1+F*(.06-mu)/(B+mu)
    minus=1+F*(-.06-mu)/(B+mu)
    return (plus[None,:]**k[:,None]*minus[None,:]**(n-k[:,None])).mean(axis=1)>=20
def naive_threshold(n):
    # Exact upper-tail numerator / 2**n, reject if <= 1/20.
    tail=0; out=np.zeros(n+1,dtype=bool)
    for k in range(n,-1,-1):
        tail+=math.comb(n,k);out[k]=(20*tail<=2**n)
    return out
def exact(p,B,mu,horizons=H,naive=False):
    mass=np.array([1.]);live=mass.copy();out={}
    for n in range(1,max(horizons)+1):
        mass=np.convolve(mass,[1-p,p]);live=np.convolve(live,[1-p,p])
        decisions=(naive_threshold(n) if naive else threshold(n,np.arange(n+1),B,mu)) if n>=8 else np.zeros(n+1,bool)
        live[decisions]=0
        if n in horizons:
            out[str(n)]={"crossing":max(0.,float(1-live.sum())),"final_only":float(mass[decisions].sum())}
    return out
def exact_table():
    out={}
    for B in BOUNDS:
        for mu in MARGINS:
            ps=[.5,.55,.60,.65,.70] if mu==0 else [7/12,.65,.70]
            out[key(B,mu)]={str(p):exact(p,B,mu) for p in ps}
    out["naive_repeated_sign"]={str(p):exact(p,1,0,naive=True) for p in [.5,.55,.60,.65,.70]}
    return out
def interval(k,n):
    z=1.959963984540054; p=k/n; v=1+z*z/n
    c=(p+z*z/(2*n))/v; r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/v
    return [max(0,c-r),min(1,c+r)]
def summary_mask(mask):
    k=int(np.count_nonzero(mask));return {"count":k,"probability":k/len(mask),"wilson95":interval(k,len(mask))}
def simulate_tests(g,cover):
    assert np.isfinite(g).all() and np.max(np.abs(g))<=.19
    assert np.all(g[~cover]==0)
    nrep,ndates=g.shape
    allout={}
    for B in BOUNDS:
        for mu in MARGINS:
            bet=F/(B+mu); w=np.ones((nrep,len(F)))
            crossed=np.zeros(nrep,bool)
            covered=np.zeros(nrep,dtype=int); rows={}
            for i in range(ndates):
                n=i+1
                w*=1+(g[:,i,None]-mu)*bet[None,:]
                covered+=cover[:,i]
                # exact integer arithmetic for >=80% coverage
                enough=(5*covered>=4*n)&(n>=8)
                now=enough&(w.mean(axis=1)>=20)
                crossed|=now
                if n in H:
                    rows[str(n)]={"crossing":summary_mask(crossed),"final_only":summary_mask(now),"coverage":summary_mask(enough),"mean_score":float(g[:,:n].mean())}
            allout[key(B,mu)]=rows
    return allout
def beta_world(rng,q,kappa,covermode="all"):
    latent=rng.beta(q*kappa,(1-q)*kappa,size=(N,max(H)))
    counts=rng.binomial(20,latent);g=.2*(counts/20)-.11
    if covermode=="all": cover=np.ones(g.shape,bool)
    elif covermode=="random80":cover=rng.random(g.shape)<.8
    elif covermode=="only_nonnegative":cover=g>=0
    elif covermode=="censor30negative":cover=(g>=0)|(rng.random(g.shape)>=.30)
    else:raise ValueError(covermode)
    return np.where(cover,g,0.),cover
def sim_table():
    rng=np.random.default_rng(SEED);out={}
    for q in [.55,.575,.60,.65]:
        for kappa in [2,20]:
            name=f"q={q:g},kappa={kappa},all";g,c=beta_world(rng,q,kappa)
            print(name,flush=True);out[name]=simulate_tests(g,c)
    for q in [.55,.65]:
        name=f"q={q:g},kappa=2,random80";g,c=beta_world(rng,q,2,"random80")
        print(name,flush=True);out[name]=simulate_tests(g,c)
    q=rng.choice([.35,.75],size=(N,1))
    count=rng.binomial(20,np.broadcast_to(q,(N,max(H))))
    g=.2*(count/20)-.11;c=np.ones(g.shape,bool);name="invalid_shared_q"
    print(name,flush=True);out[name]=simulate_tests(g,c)
    for mode in ["only_nonnegative","censor30negative"]:
        name="invalid_"+mode;g,c=beta_world(rng,.55,2,mode)
        print(name,flush=True);out[name]=simulate_tests(g,c)
    return out
def run():
    ex=exact_table()
    x=ex[key(.19,0.)]["0.65"]["192"]["crossing"]
    y=ex[key(1.,0.)]["0.65"]["192"]["crossing"]
    gates={"tight_null_risk_le_005":ex[key(.19,0.)]["0.5"]["384"]["crossing"]<=.05,
           "broad_null_risk_le_005":ex[key(1.,0.)]["0.5"]["384"]["crossing"]<=.05,
           "power":x>=.8 and (y<.8 or x-y>=.2)}
    print("exact primary",x,y,gates,flush=True)
    return {"config":{"horizons":H,"bet_fractions":F.tolist(),"replicates":N,"seed":SEED,"cap":.1,"alpha":.05,"coverage":.8,"minimum_groups":8},
            "exact":ex,"simulated":sim_table(),"primary_gates":gates}
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args()
    Path(args.output).write_text(json.dumps(run(),indent=2,sort_keys=True,allow_nan=False)+"\n")
