"""Independent finite audit of T-4281 for K=3 and r=2. Synthetic only.
Generate gate, transcript and joint probabilities using rational arithmetic.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb,prod
from functools import lru_cache

one=F(1)
X=(F(1,20),F(1,4),F(3,4))
U,V,W=X
def probs(t):
    # Three-node family with E[U] fixed: solve the low-node conditional
    # mixture directly from two linear equations. E[U] at centre = 3/5.
    middle=(F(3,5)-U-t*(W-U))/(V-U)
    return 1-t-middle,middle,t

def binom(x,a,b):
    return x**a*(1-x)**b

def evaluate(ps,xs,a,b):
    return sum(v*binom(x,a,b) for v,x in zip(ps,xs,strict=True))

def constx(a,b):
    y=evaluate(probs(0),X,a,b)
    z=evaluate(probs(1),X,a,b)
    return y,z

def assign(t):
    assert min(probs(t))>0 and max(probs(t))<1
    assert sum(probs(t))==1 and evaluate(probs(t),X,1,0)==F(3,5)

# Nonconstant, coupled true flags in a stationary window. The same Q, two
# signed true transition eigenvalues, nonzero visibility. First true row
# conditioned on current state includes misses via the geometric operator.
def arrays(index):
    misses=[((13,11),(12,14)),((12,14),(14,12))][index]
    yes=[((26,25),(24,24)),((24,25),(24,26))][index]
    M={};D={}
    for x,i,j in product(range(2),repeat=3):
        M[x,i,j]=F(yes[i][j] if x else 50-yes[i][j],100)
    for x,i,j in product(range(2),repeat=3):
        D[x,i,j]=M[x,i,j]-sum(F(misses[i][k],100)*M[x,k,j] for k in range(2))
        assign(D[x,i,j]/M[x,i,j])
    P={(i,j):F(misses[i][j],100)+D[1,i,j]+D[0,i,j] for i,j in product(range(2),repeat=2)}
    assert all(sum(P[i,j] for j in range(2))==1 for i in range(2))
    z=sum(M[1,i,j] for i,j in product(range(2),repeat=2))/2
    h=sum(M[1,i,j]*M[1,j,k]/2 for i,j,k in product(range(2),repeat=3))-z*z
    assert h
    return M,D,P[0,0]+P[1,1]-1,h

AB=[arrays(i) for i in [0,1]]
print("regimes",[(str(v[2]),str(v[3])) for v in AB])
paths=list(product(range(2),repeat=5))
marks=list(product(range(2),repeat=4))
flags=list(product(range(2),repeat=3))
def transitions(word,path):
    return list(zip(word,path[:-1],path[1:],strict=True))
@lru_cache(None)
def law(word):
    table=Counter()
    for M,D,_,_ in AB:
        for path in paths:
            start,*rest=transitions(word,path)
            for mask in flags:
                table[mask]+=M[start]/4*prod(D[c] if a else M[c]-D[c] for a,c in zip(mask,rest))
    return table

def cov(z):
    p=z.total()
    return (sum(v for k,v in z.items() if k[0] and k[1])/p
            -sum(v for k,v in z.items() if k[0])/p*sum(v for k,v in z.items() if k[1])/p)
assert sum(law(w).total() for w in marks)==1
print("covariances within words nonzero",sum(bool(cov(law(w)))for w in marks),"/16",
      "word0000 analytic covariance",str(cov(law((0,0,0,0)))))

@lru_cache(None)
def weight(index,t,a,b):
    M,D,_,_=AB[index]
    p=D[t]/M[t]
    return evaluate(probs(p),X,a,b)*M[t]

@lru_cache(None)
def through(index,rules):
    M,D,_,_=AB[index]
    if len(rules)==1:
        x=rules[0]
        return tuple(sum(M[x,i,j] for i in range(2))/4 for j in range(2))
    prev=through(index,rules[:-1])
    x,a,b=rules[-1]
    return tuple(sum(prev[i]*weight(index,(x,i,j),a,b) for i in range(2))for j in range(2))

def check_transfer():
    count=0
    answer_words=0
    for v in product(range(6),repeat=6):
        if sum(v)>6 or max(v[0]+v[1],v[2]+v[3],v[4]+v[5])>5:continue
        sizes=list(zip(v[::2],v[1::2]))
        coefs=[constx(a,b) for a,b in sizes]
        assert all(lo==hi for (lo,hi),(a,b) in zip(coefs,sizes)if a+b<2)
        signed={z:prod(coefs[k][f] for k,f in enumerate(z))for z in flags}
        for w in marks:
            rules=(w[0],)+tuple((w[i+1],a,b) for i,(a,b) in enumerate(sizes))
            direct=sum(sum(through(idx,rules))for idx in range(2))
            indirect=sum(v*signed[f]for f,v in law(w).items())
            assert direct==indirect
            count+=1
            answer_words+=prod(comb(a+b,a)for a,b in sizes)
    print("affine transfer tested shapes, ordered probabilities",count,answer_words)

def determinant(M):
    if len(M)==1:return M[0][0]
    return sum((-1)**i*x*determinant([r[:i]+r[i+1:] for r in M[1:]])for i,x in enumerate(M[0]))

def solve(A,y):
    return [determinant([r[:i]+[t]+r[i+1:]for r,t in zip(A,y)])/determinant(A)for i in range(len(y))]

def channel(w,z):
    # All low rates depend on the flag pattern and the entire word.
    k=(sum(w)+sum(z))%2
    return tuple(W if yes else X[k]for yes in z)

def check_correlated():
    masses=Counter()
    for w in marks:
        for z,v in law(w).items():
            for x in channel(w,z):masses[x]+=v/3
    assert masses.total()==1 and len(masses)==3
    mu=[sum(w*x**j for x,w in masses.items()) for j in range(6)]
    coeff=solve([mu[k:k+3] for k in range(3)],[-mu[k+3]for k in range(3)])+[one]
    assert all(sum(a*x**i for i,a in enumerate(coeff))==0 for x in X)
    print("correlated support polynomial",[str(c)for c in coeff])
    c=solve([[1,x,x*x]for x in X],[F(0),F(0),one])
    print("scores",[str(v)for v in c])
    outcomes=list(product(range(2),repeat=6))
    sn={}
    for y in outcomes:
        q=[c[0]+c[1]*u+c[2]*u*v for u,v in zip(y[::2],y[1::2])]
        sn[y]={z:prod(s if yes else 1-s for s,yes in zip(q,z))for z in flags}
    maximum=0
    witness=None
    for w in marks:
        obs=Counter()
        for z,v in law(w).items():
            for y in outcomes:
                obs[y]+=v*prod(binom(x,a+b,2-a-b)for x,a,b in zip(channel(w,z),y[::2],y[1::2]))
        assert obs.total()==law(w).total()
        for k in flags:
            diff=abs(sum(obs[y]*sn[y][k]for y in outcomes)-law(w)[k])
            maximum=max(maximum,diff)
        # Counterfactual outside the model: one shared uniform per repeat,
        # independent across repeats. Single-gap calibration is unchanged.
        bad=Counter()
        boxes=list(zip([F(0),*X],[*X,one]))
        for z,v in law(w).items():
            for (a,b),(d,e) in product(boxes,repeat=2):
                y=tuple(int(t<x)for x in channel(w,z)for t in [a,d])
                bad[y]+=v*(b-a)*(e-d)
        assert bad.total()==obs.total()
        for j in range(3):
            assert all(sum(v for y,v in bad.items()if y[2*j:2*j+2]==p)==
                       sum(v for y,v in obs.items()if y[2*j:2*j+2]==p)for p in product(range(2),repeat=2))
        diff=sum(v*sn[y][1,1,1]for y,v in bad.items())-law(w)[1,1,1]
        if w==(0,0,0,0):witness=diff
    assert not maximum and witness
    print("128 joint-flag atoms, maximum absolute reconstruction error",maximum,
          "shared uniform failure w0000 A111",str(witness),float(witness))
    # Single answers can reveal nonlocal context in an unrestricted channel.
    print("single low review probability at first gap changes with remote flag",
          *map(str,[channel((0,0,0,0),z)[0]for z in [(0,0,0),(0,0,1)]]))

def total_budget():
    nodes=[F(1,10),F(1,4),F(4,5)]
    def f(i,a,b):
        t=F(2,3)*(1-F(2*i-1,200))
        v=F(1,6)-(t-F(2,3))*(nodes[2]-nodes[0])/(nodes[1]-nodes[0])
        assert min(t,v,1-t-v)>0
        return evaluate([1-t-v,v,t],nodes,a,b)
    def prob(parity,words):
        return sum(F(comb(3,i),4)*prod(f(i,sum(w),len(w)-sum(w))for w in words)
                   for i in range(parity,4,2))
    count=0
    for n in range(1,6):
        for marks in product(range(2),repeat=n):
            for cut in product([0,1],repeat=n-1):
                parts=[0]+[k+1 for k,v in enumerate(cut)if v]+[n]
                words=[marks[a:b]for a,b in zip(parts[:-1],parts[1:])]
                assert prob(0,words)==prob(1,words)
                count+=1
    ex=[(1,1)]*3
    gap=prob(0,ex)-prob(1,ex)
    assert gap
    print("total budget transcripts <=5",count,"6-vote difference",str(gap),float(gap))

def repeats():
    pts=[F(1,50),F(1,10),F(1,5),F(3,10),F(4,5),F(8001,10000)]
    A=[[x**j for x in pts[:5]]for j in range(5)]
    z=solve(A,[-pts[-1]**j for j in range(5)])+[one]
    sides=[[abs(k)if (k>0)==sign else 0 for k in z]for sign in [False,True]]
    sides=[[v/sum(a)for v in a]for a in sides]
    assert all(sum(bool(v)for v in q)==3 for q in sides)
    t0,t1=sorted(sum(q[-2:])for q in sides)
    assert F(1,2)<t0<t1<1
    gaps=[evaluate(sides[0],pts,j,0)-evaluate(sides[1],pts,j,0)for j in range(6)]
    assert not any(gaps[:5])and gaps[-1]
    s=[(t0+t1)/2,(1+t1)/2]
    grid=[[1-t/u for u in s]for t in (t0,t1)]
    assert min(grid[0])>0 and min(grid[1])<0<max(grid[1])
    print("single gap t",float(t0),float(t1),"5-yes difference",str(gaps[-1]),float(gaps[-1]))
    print("true lambda grid",[[float(z)for z in g]for g in grid])

if __name__=="__main__":
    check_transfer()
    check_correlated()
    total_budget()
    repeats()
