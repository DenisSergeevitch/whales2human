#!/usr/bin/env python3
"""Independent plan-only recount. Ordering: arm 1 (cue), then arm 0."""
import hashlib, struct
from collections import defaultdict
from itertools import product
from math import exp, isclose, log, sqrt
from statistics import NormalDist
from pathlib import Path
import json
import numpy as np
from scipy.integrate import quad

D = 30.
RATES = np.array([.008,.060])
OUT = {'off':[[0,0],[0,0]],'flat':[[.050,.050],[.010,.010]],
       'high':[[.012,.090],[.010,.010]],'low':[[.090,.012],[.010,.010]]}
arms=(1,0)
def close(a,b):
    assert abs(a-b)<=1e-10, (a,b)
def py(x):
    return float(x)
def probabilities(rates):
    # Independent quadrature, not exponential race CDF implementation
    total=sum(rates)
    survival=lambda t: exp(-t*total)
    avg=quad(survival,0,D,epsabs=1e-13,epsrel=1e-13)[0]
    outcomes=[quad(lambda t: r*survival(t),0,D,epsabs=1e-13,epsrel=1e-13)[0] for r in rates]
    outcomes.append(survival(D))
    close(sum(outcomes),1)
    return avg,outcomes

def cell(k,b,law):
    joint=np.zeros(5); own=np.zeros((2,3)); grow=np.zeros(2); t=np.zeros(3)
    risk_time=defaultdict(float); wins=defaultdict(float)
    for z in product((0,1),repeat=2):
        wt=(k if z[0]==z[1] else 1-k)/2
        r=[b*RATES[z[0]],RATES[z[1]]]
        x=[OUT[law][ai][z[ai]] for ai in (0,1)]
        h,q=probabilities(r+x); joint+=wt*np.array(q); t[0]+=wt*h
        for ai in (0,1):
            hr,qr=probabilities([r[ai],x[ai]])
            t[ai+1]+=wt*hr
            own[ai]+=wt*np.array(qr)
            _,qg=probabilities([r[ai]])
            grow[ai]+=wt*qg[0]
            key=(ai,z[ai]); risk_time[key]+=wt*h; wins[key]+=wt*q[ai]
    j1,j0,x1,x0,horizon=joint
    joint_bounds=[-(j0+x1+x0),j1+x1+x0]
    c_bounds=[own[0,0]-(own[1,0]+own[1,1]),(own[0,0]+own[0,1])-own[1,0]]
    oracle=sum((wins[(0,z)]/risk_time[(0,z)]-wins[(1,z)]/risk_time[(1,z)])*.5 for z in (0,1))
    row=dict(k=k,b=b,law=law,J_events=joint.tolist(),C_1=own[0].tolist(),C_0=own[1].tolist(),
             J_seconds=t[0],C_own_seconds=t[1:].tolist(),extra_seconds=t[1]+t[2]-2*t[0],
             J_early=1-horizon,J_rate_diff=(j1-j0)/t[0],oracle=oracle,
             F_diff=own[0,0]-own[1,0],G_diff=grow[0]-grow[1],G=grow.tolist(),
             J=joint_bounds,C=c_bounds,
             J_width=joint_bounds[1]-joint_bounds[0],C_width=c_bounds[1]-c_bounds[0])
    row['narrowing']=row['J_width']-row['C_width']
    close(sum(joint),1)
    for o in own: close(sum(o),1)
    close(oracle,(b-1)*sum(RATES)/2)
    close(row['C_width'],sum(own[:,1]))
    assert joint_bounds[0]-1e-10<=c_bounds[0]<=row['G_diff']+1e-10 and row['G_diff']-1e-10<=c_bounds[1]<=joint_bounds[1]+1e-10
    if law=='off':
        close(c_bounds[0],row['G_diff']);close(c_bounds[1],row['G_diff'])
    if b==1 and (law in ('off','flat') or k==1):close(row['J_rate_diff'],0.)
    return row

def wilson99(m,N):
    g=NormalDist().inv_cdf(.995); c=m/N; d=1+g*g/N
    cm=(c+.5*g*g/N)/d
    hw=(g/d)*sqrt(c*(1-c)/N+g*g/(4*N*N))
    return [max(0.,cm-hw), min(1.,cm+hw)]
def direct_bounds(t,kind,done):
    # kind=True if restart was earlier than own outsider; done=False means opposite
    # arm closed window while unfinished. Horizon is a third observable event.
    r=done & (t<D) & kind
    remained=done & (t>=D)
    lo=r.astype(np.int8); hi=1-remained.astype(np.int8)
    return (lo[:,:,0]-hi[:,:,1]).mean(axis=1),(hi[:,:,0]-lo[:,:,1]).mean(axis=1)
def studyset(k,b,law,n,population):
    seed=2027010200+100*int(law=='low')+10*int(b==2)+int(n==768)
    rng=np.random.Generator(np.random.PCG64(seed))
    pad=sqrt(2*log(2/.05)/n)
    N=2000
    # Totals across independently drawn studies; chunks of 25 preserve the study-order stream
    tallies={d:{m:0 for m in ['both_id','generator','positive','negative']} for d in ('J','C')}
    digest=hashlib.sha256(); first5=[]; last=None
    for start in range(0,N,25):
        u=rng.random((25,n,6))
        z=(u[:,:,:2]<.5).astype(np.int8)
        r_lambda=RATES[z]*np.array([b,1])
        x_lambda=np.stack([np.asarray(OUT[law][i])[z[:,:,i]] for i in [0,1]],axis=2)
        r=(-np.log1p(-u[:,:,2:4]))/r_lambda
        x=(-np.log1p(-u[:,:,4:6]))/x_lambda
        # Create actual record first. These times/kinds for own-first observations suffice;
        # no oracle restart after outside is consulted by either ledger.
        evt=np.minimum(np.minimum(r,x),D)
        kind=(r<x) & (r<D)
        jointly_seen=evt==evt.min(axis=2)[:,:,None]
        C=direct_bounds(evt,kind,np.ones_like(jointly_seen))
        J=direct_bounds(evt,kind,jointly_seen)
        assert np.all(J[0]<=C[0]) and np.all(C[1]<=J[1])
        raw=np.rint(np.array([*J,*C]).T*n).astype('<i4')
        digest.update(raw.tobytes(order='C'))
        if start==0:first5=raw[:5].tolist()
        last=raw[-1].tolist()
        for ledger,(l,h) in [('J',J),('C',C)]:
            l=np.maximum(l-pad,-1.);h=np.minimum(h+pad,1.)
            idlo,idhi=population[ledger]
            g=population['G_diff']
            for name,boolean in [('both_id',(l<=idlo)&(h>=idhi)),('generator',(l<=g)&(h>=g)),('positive',l>0),('negative',h<0)]:
                tallies[ledger][name]+=int(boolean.sum())
    return dict(k=k,b=b,law=law,n=n,pad=pad,seed=seed,
                exact_int32_endpoint_sums_hash=digest.hexdigest(),first5=first5,last=last,
                tallies={d:{m:{'count':v,'total':N,'fraction':v/N,'wilson99':wilson99(v,N)} for m,v in rec.items()} for d,rec in tallies.items()})
def main():
    out=Path(__file__).parent
    pop=[cell(k,b,law) for k,b,law in product((.5,1.),(1,2),OUT.keys())]
    finite=[studyset(.5,r['b'],r['law'],n,r) for r in pop if r['k']==.5 and r['law'] in ('high','low') for n in (192,768)]
    gates={}
    for r in pop:
        if r['k']==.5 and r['law'] in ('high','low'):
            if r['b']==1:
                gates[f"primary_{r['law']}"]=(r['J_rate_diff']*(-1 if r['law']=='high' else 1)>.00025 and r['F_diff']<0 and abs(r['G_diff'])<1e-10)
                gates[f"narrow_{r['law']}"]=r['narrowing']>=.20
            if r['b']==2:gates[f"direction_{r['law']}"]=r['C'][0]>0
    (out/'recount.json').write_text(json.dumps({'plan_sha256':'896ef0791d4241bc395274770b9a8e0eff431515a8625605d22d2dcaaa3dcfd7','pop':pop,'finite':finite,'gates':{k:bool(v) for k,v in gates.items()}},indent=2,allow_nan=False)+'\n')
    print(gates)
    for r in pop:
        if r['k']==.5 and r['law'] in ['high','low']:print(r['law'],r['b'],[(x,r[x]) for x in ['J_rate_diff','F_diff','G_diff','J','C','narrowing','extra_seconds']])
    for f in finite:print(f['law'],f['b'],f['n'],[(d,[v['count'] for v in m.values()]) for d,m in f['tallies'].items()])
if __name__=='__main__':main()
