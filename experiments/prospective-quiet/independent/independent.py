"""Independent recount from plan 218a7f6f..., no producer code or outcomes used.
Population: forward-filter early observations, integrate late C,Y analytically.
Runs: exact integer path CDF per prereg; NumPy batches float64 t-values.
CLI: python3 independent.py [--mc] ; cwd outputs population.json, [studies.json]."""
import sys,json,random,itertools,math
from fractions import Fraction as F
from collections import defaultdict
from bisect import bisect_right
from pathlib import Path
from itertools import product
def bitprob(bit,p): return p if bit else 1-p
def sensor(x,z): return F(4 if x==z else 1,5)
def cue(z,B): return (1+2*z)/F(4) if B else F(1,2)
def outc(z,c,D): return 1-((3-z)/F(4))**(1+c*D)
def sel(y,r): return F(1,2)+r*(y-F(1,2))
def early(z,x,c,y,B,D): return F(1,2)*sensor(x,z)*bitprob(c,cue(z,B))*bitprob(y,outc(z,c,D))
def nextprior(z2,z1):return F(4 if z2==z1 else 1,5)
def posterior1(x1):
    return [sensor(x1,a) for a in range(2)]
def posterior2(x,c,y,u,B,D):
    # H observed but cancels after Y1; transition before emission of X2.
    v=[sensor(u,b)*sum(early(a,x,c,y,B,D)*nextprior(b,a) for a in range(2)) for b in range(2)]
    return [v[0]/sum(v),v[1]/sum(v)]
def predcue(zposter,B):return sum(p*cue(z,B) for z,p in enumerate(zposter))
def proxy1(x,B):return predcue(posterior1(x),B)
def proxy2(x,c,y,u,B,D):return predcue(posterior2(x,c,y,u,B,D),B)
def pop(B,r,D):
    a=defaultdict(F)
    # exact coarse paths; analytically integrate over H,C2,Y2:
    for z,x,c,y,b,u in product(range(2),repeat=6):
        w=early(z,x,c,y,B,D)*nextprior(b,z)*sensor(u,b)
        wh=w*sel(y,r)
        m1,m0=outc(b,1,D),outc(b,0,D)
        e=cue(b,B)
        a['full_mass']+=w
        a['qual']+=w+wh
        a['cue']+=w*c+wh*e
        a['T_num']+=w*(outc(z,1,D)-outc(z,0,D))+wh*(m1-m0)
        if c==0:
            k=wh*e
            a['pairs']+=k
            a['R_num']+=k*(m1-y)
        for k,eps in [('P',(F(1,2),F(1,2))),('X',(proxy1(x,B),proxy2(x,c,y,u,B,D))),('Z',(cue(z,B),e))]:
            e0,e1=eps
            a[k+'_num']+=w*y*(1/e0 if c else -1/(1-e0))+wh*(m1*e/e1-m0*(1-e)/(1-e1))
    a['no_cue']=a['qual']-a['cue']
    for k in ('T','R','P','X','Z'):a[k]=a[k+'_num']/a['pairs' if k=='R' else 'qual']
    a['prospective_slots_fraction']=a['qual']/2
    a['prospective_exp']=15*a['qual']
    a['retro_slots_fraction']=a['pairs']
    a['retro_exp']=30*a['pairs']
    assert a['full_mass']==1 and a['T']==a['Z'] and (D or not a['T'])
    assert B or len({a[k] for k in 'PXZT'})==1
    if not B and not D and not r:assert a['R']==0
    return dict(a)
def full(B,r,D):
    # Separate output for simulation: all paths via factor chain in original order.
    pr=[];scores=[];pos=[];neg=[]; xcache={}
    for z,x,c,y,h,b,u,d,v in product(range(2),repeat=9):
        prob=early(z,x,c,y,B,D)*bitprob(h,sel(y,r))*nextprior(b,z)*sensor(u,b)*bitprob(d,cue(b,B))*bitprob(v,outc(b,d,D))
        pr.append(prob)
        k=h*(not c)*d
        C=c+h*d; V=1-c+h*(1-d)
        pos.append([k,C,C,C]);neg.append([k,V,V,V])
        def wgt(obs,tr,ep):return obs*(1/ep if tr else -1/(1-ep))
        key=x,c,y,u
        if key not in xcache:xcache[key]=proxy2(x,c,y,u,B,D)
        scores.append([k*(v-y)]+[wgt(y,c,e1)+(h*wgt(v,d,e2) if h else 0) for e1,e2 in [(F(1,2),F(1,2)),(proxy1(x,B),xcache[key]),(cue(z,B),cue(b,B))]])
    return pr,scores,pos,neg
def simulate(B,r,ri,D,N):
    import numpy as np
    pr,vals,pos,neg=full(B,r,D)
    M=math.lcm(*[p.denominator for p in pr]);cdf=list(itertools.accumulate(int(M*p) for p in pr))
    assert cdf[-1]==M
    rng=random.Random(54990000+100000*B+10000*ri+1000*D+N)
    ids=np.searchsorted(np.array(cdf),np.fromiter((rng.randrange(M) for _ in range(2000*N)),int).reshape(2000,N),side='right')
    vals=np.asarray(vals,dtype=float);pos=np.asarray(pos,dtype=int);neg=np.asarray(neg,dtype=int)
    ss=vals[ids];total=ss.sum(axis=1)
    # equivalent t: >=1.96 iff 625*(N-1)*sum^2>=2401*(N*sumSquares-sum^2);
    # explicit constant detection before whitening to avoid tiny roundoff at zero.
    denom=(ss**2).sum(axis=1)*N-total**2
    valid=(ss.max(axis=1)!=ss.min(axis=1))&(pos[ids].sum(axis=1)>0)&(neg[ids].sum(axis=1)>0)
    reject=625*(N-1)*total**2 >= 2401*denom
    return {k:[int(x) for x in ( ((valid&reject&(total>0))[:,i]).sum(),((valid&reject&(total<0))[:,i]).sum(),((~valid)[:,i]).sum())] for i,k in enumerate('RPXZ')}
def main():
    rows=[];studies=[]
    for B,ri,D in product(range(2),range(3),range(2)):
        r=F(ri-1,2);a=pop(B,r,D)
        rows.append(dict(B=B,r=str(r),D=D,**{k:str(v) for k,v in a.items()}))
        print(B,str(r),D,*[str(a[k]) for k in ['pairs','qual','cue','R','P','X','Z','T']],flush=True)
        if '--mc' in sys.argv:
            for N in [96,384]:
                m=simulate(B,r,ri,D,N);studies.append(dict(B=B,r=str(r),D=D,N=N,**m))
                print('mc',B,str(r),D,N,m,flush=True)
    Path('population.json').write_text(json.dumps(rows,indent=2)+'\n')
    if studies:Path('studies.json').write_text(json.dumps(studies,indent=2)+'\n')
if __name__=='__main__':main()
