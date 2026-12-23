"""False links that wrong click counts alone would make in T-1650, errors aimed at the last gap included.

  python -s -E experiments/count-rhythm-audit/wrong_counts.py pacific_coda_data.csv
"""
import sys,math,collections as C,numpy as np,recount as O
from multiprocessing import Pool
from recount import centre,r_,last
def damage(g,kind,rng):
    k=len(g)
    if kind=='first missed':return g[1:]
    if kind=='last missed':return g[:-1]
    if kind=='inner missed':j=rng.integers(k-1)
    if kind=='click before last missed':j=k-2
    if 'missed' in kind:return np.r_[g[:j],g[j]+g[j+1],g[j+2:]]
    if kind=='extra click anywhere':j=rng.integers(k)
    if kind=='extra click in last gap':j=k-1
    if kind=='extra click in longest gap':j=int(np.argmax(g))
    if kind=='echo after the last click':return np.r_[g,g[-1]*rng.uniform(.5,1)]
    u=rng.uniform(.2,.8);return np.r_[g[:j],g[j]*u,g[j]*(1-u),g[j+1:]]

R=[r for r in O.load(sys.argv[1],'date+gaps') if 3<=r['n']<=10 and r['d'] and min(r['g'])>0]
O.encounters(R);E,x,y,loc,*_=O.means(R);c=C.Counter(e[0] for e in E);E=[e for e in E if c[e[0]]>=3];cl=[e[0] for e in E]
GA=C.defaultdict(lambda:C.defaultdict(list))
for r in R:GA[r['e']][r['n']].append(r['g'])
KIND=['first missed','last missed','inner missed','click before last missed','extra click anywhere','extra click in last gap','extra click in longest gap','echo after the last click']
idx=[np.array([i for i,q in enumerate(cl) if q==k]) for k in sorted(set(cl))]
OWN={n:[np.array([last(g) for g in GA[e][n]]) for e in E] for n in(5,6)}
def run(a):
    kind,W=a;rng=np.random.default_rng(7+KIND.index(kind));D={}
    for n in(5,6):
        s=n+1 if 'missed' in kind else n-1;D[n]=[np.array([[last(damage(g,kind,rng)) for _ in range(8)] for g in GA[e][s]]).reshape(-1,8) for e in E]
    out=[]
    for flow in(0,1):
        for rate in(.05,.1,.2,.4):
            v=[]
            for _ in range(W):
                p={}
                for n in(4,5,6,7):
                    o=np.arange(len(E))
                    for i in idx:o[i]=rng.permutation(i)
                    p[n]=o
                z=[]
                for n in(5,6):
                    s=n+1 if 'missed' in kind else n-1;q=np.zeros(len(E))
                    for i in range(len(E)):
                        A=OWN[n][p[n][i]];B=D[n][p[s][i]]
                        if len(B)==0:q[i]=A.mean();continue
                        if flow:A2=A;m=rng.binomial(len(B),rate);pick=rng.permutation(len(B))[:m]
                        else:m=rng.binomial(len(A),rate);A2=A[rng.permutation(len(A))[m:]];pick=rng.integers(len(B),size=m)
                        t=B[pick,rng.integers(8,size=m)];q[i]=(A2.sum()+t.sum())/max(1,len(A2)+m)
                    z.append(centre(q,cl))
                v.append(r_(*z))
            v=np.array(v);out.append((flow,rate,v.mean(),np.quantile(v,.975),(1+(v>=.6155).sum())/(W+1)))
    return kind,out
if __name__=='__main__':
    with Pool(4) as p:Z=p.map(run,[(k,2000) for k in KIND],1)
    for flow in(0,1):
        print('share of the SOURCE count goes wrong and is added' if flow else 'share of each count is wrong, as on the page','; mean false link, 97.5th percentile, share of worlds at +.616 or more')
        for k,o in Z:print(f'  {k:27}'+' |'.join(f' {r:.0%} {m:+.2f} {h:+.2f} {q:.4f}' for f,r,m,h,q in o if f==flow))
