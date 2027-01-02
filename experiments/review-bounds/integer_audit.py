"""T-4306. Read only the printed certificates. No Lagrange interpolation."""
from fractions import Fraction as F
from pathlib import Path
import re

N=3109
R=F(1,10**18)


def solve(A):
    a=[[F(x) for x in row] for row in A]
    n=len(a)
    for i in range(n):
        p=next(j for j in range(i,n) if a[j][i])
        a[p],a[i]=a[i],a[p]
        a[i]=[x/a[i][i] for x in a[i]]
        for j in range(n):
            if j!=i:
                a[j]=[x-a[j][i]*y for x,y in zip(a[j],a[i])]
    assert all(row[:n]==[int(i==j) for j in range(n)] for i,row in enumerate(a))
    return [row[n:] for row in a]


def certify(k,x,w,locked,cut=6,mirror=False):
    ix=[i for i in range(len(x)) if i not in locked]
    # Use raw moments, no division by order.
    degrees=range(1,k+1,2 if mirror else 1)
    assert len(ix)==len(degrees) and len(x)==len(w)
    assert sum(w)==int(mirror)
    lo=[t-R*(i in ix) for i,t in enumerate(x)]
    hi=[t+R*(i in ix) for i,t in enumerate(x)]
    assert all(0<=l<=h<=1 for l,h in zip(lo,hi))
    assert all(a<b for a,b in zip(hi,lo[1:]))
    if mirror:
        assert min(lo)>=F(3,5)
    else:
        assert hi[cut-1]<=F(1,5) and lo[cut]>=F(4,5)
    laws=[]
    for sign in (-1,1):
        m=[abs(t) if mirror else max(0,t*sign) for t in w]
        y=[(1+(1 if sign*t>0 else -1)*z)/2 for t,z in zip(w,x)] if mirror else x
        laws.append((sum(m),sum(a for a,v in zip(m,y) if v>F(1,2))))
    (n,a),(other,b)=laws
    assert n==other<=N and b==a+1
    J=[[d*w[i]*x[i]**(d-1) for i in ix] for d in degrees]
    target=[sum(t*v**d for t,v in zip(w,x)) for d in degrees]
    rows=solve([j+[y]+[int(u==v) for v in degrees] for u,j,y in zip(degrees,J,target)])
    for i,(delta,*row) in enumerate(rows):
        assert abs(delta)<R/2
        total=F()
        for col,l in enumerate(ix):
            assert sum(p*j[col] for p,j in zip(row,J))==int(i==col)
            total+=sum(abs(p*d*w[l])*(hi[l]**(d-1)-lo[l]**(d-1))
                       for p,d in zip(row,degrees))
        assert total<F(1,2)
    print('k',k,'constraints',len(rows),'unresolved thresholds',b,'through',b+N-n)
    return b,b+N-n


def read(name):
    return Path(__file__).with_name(name+'.txt').read_text(encoding='utf-8')


def certs():
    def numbers(s):
        return [F(int(v),10**40) for v in re.findall(r'(?m)^(0|[0-9]{28,41})$',s)]
    q={9:certify(9,[F(0)]+numbers(read('collision'))+[F(1)],
                [293,-619,707,-867,1204,-719,90,-134,67,-33,11],(0,10))}
    for part in re.split(r'(?m)^k ',read('extra'))[1:]:
        def after(prefix):
            return list(map(int,next(line for line in part.splitlines()
                                     if line.startswith(prefix))[len(prefix):].split()))
        k=int(part.split()[0])
        q[k]=certify(k,numbers(part),after('signed counts'),after('fixed coordinate positions (zero-based)'),mirror=k==10)
    assert q=={7:(26,1602),8:(80,80),9:(168,905),10:(1016,2094)}


    return q


def refine(k,x,w,locked,split):
    # Independently solve the raw-moment equations by direct elimination.
    ix=[i for i in range(len(x)) if i not in locked]
    assert len(ix)==k
    for _ in range(5):
        aug=[[d*w[i]*x[i]**(d-1) for i in ix]+[sum(a*y**d for a,y in zip(w,x))]
             for d in range(1,k+1)]
        step=solve(aug)
        for i,(z,) in zip(ix,step):
            x[i]=F(round((x[i]-z)*10**40),10**40)
    return certify(k,x,w,locked,split)


def small():
    x=[F(v,20) for v in (0,1,3,4,16)]
    w=[195,-416,480,-260,1]
    assert sum(v for v in w if v>0)==676
    assert all(not sum(a*b**j for a,b in zip(w,x)) for j in range(4))
    assert x[-1]==F(4,5) and max(x[:-1])==F(1,5)
    print('k 3 exact integer example, threshold 1')
    yield 3,(1,1)
    for k,w,seed in [
      (5,(-467,1000,-1199,1463,-798,2,-1),
       (100,29308,100104,170600,199902,800100,903008)),
      (6,(-171,377,-489,648,-366,4,-4,1),
       (100,29294,100214,170563,199924,800100,893666,999353))]:
        yield k,refine(k,[F(t,10**6) for t in seed],w,(0,5),5)


def verify_frontier():
    # The only extra input is a literal tuple of seeds. Do not execute its program.
    import ast
    tree=ast.parse(Path(__file__).with_name('bridge.py').read_text(encoding="utf-8"))
    data=next(ast.literal_eval(stmt.value) for stmt in tree.body
              if isinstance(stmt,ast.Assign) and stmt.targets[0].id=='CASES')
    intervals=list(certs().items())+list(small())
    for k,cut,lock,w,seed in data:
        fixed={0,len(seed)-1,lock}
        ab=refine(k,[F(t,10**6) for t in seed],w,fixed,cut)
        intervals.append((k,ab))
    for T in range(1,N+1):
        a=min(T,N+1-T)
        need=next(k for k,last in [(4,1),(6,4),(7,22),(8,77),(9,121),(10,905),(11,N)]
                  if a<=last)
        assert any(k==need-1 and s<=a<=t for k,(s,t) in intervals)
        assert not any(k>=need and (s<=T<=t or s<=N+1-T<=t) for k,(s,t) in intervals)
    print('lower bounds checked for',N,'thresholds')


if __name__=='__main__':
    verify_frontier()
