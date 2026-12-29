"""Independent rational certificate for candidate directions from AB and AC."""
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from corners import R,measure,subsets,solve,build,shifted
from resultants import diff,conv,prod2,res,gcd


def equations(N):
    Z=[solve(N[S],N[()]) for S in subsets[:-1]]
    a,b,c,d,bc,bd=[([x[3],x[1]],[x[2],x[0]]) for x in Z]
    return [[diff(p,q) for p,q in zip(prod2(x,y),prod2(z,w))]
            for x,y,z,w in [(a,bc,b,c),(a,bd,b,d),(c,bd,d,bc)]]


def divide(a,b):
    poly = []
    while len(a)>=len(b):
        c = [R(0)]*(len(a)-len(b))+[a[-1]/b[-1]]
        a = diff(a,conv(c,b))
        poly = diff(poly,[-x for x in c])
    return poly,a


def eval_poly(p,t):
    return p[-1] if t is None else sum((a*t**i for i,a in enumerate(p)),R(0))


def sturm(p):
    rows=[p]
    if len(p)<2:
        return rows
    rows.append([i*x for i,x in enumerate(p) if i])
    while True:
        r = divide(*rows[-2:])[1]
        if not r:
            return rows
        rows.append([-x/abs(r[-1]) for x in r])


def flips(S,t):
    v=[(a>0)-(a<0) for p in S if (a:=eval_poly(p,t))]
    return sum(i!=j for i,j in zip(v,v[1:]))


class Box:
    """Closed rational intervals, refusing uncertain signs."""
    def __init__(self,l,r=None):
        self.l=R(l)
        self.r=R(l if r is None else r)
        assert self.l<=self.r
    def __add__(self,y):
        q=y if isinstance(y,Box) else Box(y)
        return Box(self.l+q.l,self.r+q.r)
    __radd__=__add__
    def __neg__(self):
        return Box(-self.r,-self.l)
    def __sub__(self,y):
        return self+(-y)
    def __mul__(self,y):
        q=y if isinstance(y,Box) else Box(y)
        a=[x*b for x in (self.l,self.r) for b in (q.l,q.r)]
        return Box(min(a),max(a))
    __rmul__=__mul__
    def __truediv__(self,y):
        assert y.l*y.r>0
        return self*Box(1/y.r,1/y.l)
    def positive(self):
        assert self.l*self.r>0
        return self.l>0


def isolates(p):
    cert=sturm(p)
    assert len(cert[-1])==1 and p[0]
    total=flips(cert,0)-flips(cert,None)
    ceiling=R(1)+max(abs(x/p[-1]) for x in p[:-1])
    todo=[(R(0),ceiling)]
    out=[]
    while todo:
        a,b=todo.pop()
        n=flips(cert,a)-flips(cert,b)
        if not n:
            continue
        if n==1 and (b-a)<R(1,10**27):
            out.append(Box(a,b))
        else:
            t=(a+b)/2
            assert eval_poly(p,t)
            todo.extend([(a,t),(t,b)])
    assert total==len(out)
    return out


def column(eq,t):
    def substitute(p):
        v=Box(0)
        for x in reversed(p):
            v=v*t+x
        return v
    (c,b,a),(f,e,d)=([substitute(p) for p in row] for row in eq[:2])
    return (a*f-d*c)/(d*b-a*e)


def value(t,u,M):
    return (u*M[0]+M[1])*t+u*M[2]+M[3]


def count(model):
    n,z,dets,_=measure(model)
    eq=equations(n)
    common=gcd(res(x,y) for x,y in combinations(eq,2))
    physical=[sum(model[1][0][i:i+2])/sum(model[1][1][i:i+2]) for i in (0,2)]
    other, rem = divide(common,conv([-physical[0],1],[-physical[1],1]))
    assert not rem
    assert len(common)==7
    extra=isolates(other)
    candidates=[]
    G=n[()]
    m=G[0]+G[1]
    J=(z,m-z,m-z,1-2*m+z)
    A=solve(G,J)
    for i,t in enumerate(list(map(Box,physical))+extra):
        u=column(eq,t)
        base=t*u+1
        if u.positive():
            continue
        if not all((value(t,u,solve(n[k,],G))/base).positive() for k in range(3)):
            continue
        if (value(t,u,A)/base).positive():
            continue
        candidates.append((i,t,u,base.positive()))
    accepted=[]
    for (i,t,u,s),(j,r,v,h) in combinations(candidates,2):
        if s==h:
            continue
        # Cross the two columns. The diagonal entries must be positive
        # relative to those of I-F, both before and after applying A.
        if not ((value(t,v,A)/(t*v+1)).positive() and (value(r,u,A)/(r*u+1)).positive()):
            continue
        accepted.append((i,j))
    assert (0,1) in accepted
    print("degree",len(common)-1,"positive roots",len(extra)+2,
          "after single filters",len(candidates),"axis pairs left",len(accepted))
    if len(accepted)==1:
        # Exact nonparallelism for the two surviving row directions.
        assert model[2][1][0]*model[2][2][3]!=model[2][2][0]*model[2][1][3]
    return len(accepted)

if __name__=='__main__':
    for name in ('primary','double','fresh1','fresh2'):
        print(name,end=" ")
        result=count(build(name))
        if name=='primary':
            assert result==1
    for k in [-1,0,1]:
        print('boundary',k,end=" ")
        assert count(shifted(R(k,1000)))==1
