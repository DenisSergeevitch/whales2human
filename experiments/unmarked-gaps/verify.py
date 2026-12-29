"""Independent check of the T-4102 plans, using only the two texts."""
from fractions import Fraction as R
from itertools import product

I = tuple(map(R,(1,0,0,1)))
J = lambda p: (p,1-p,1-p,p)
sum2 = lambda A,B: tuple(a+b for a,b in zip(A,B))
had = lambda A,B: tuple(a*b for a,b in zip(A,B))
scale = lambda s,A: tuple(s*x for x in A)
det = lambda A:A[0]*A[3]-A[1]*A[2]
inv = lambda A: scale(1/det(A),(A[3],-A[1],-A[2],A[0]))
dot = lambda A,B:tuple(A[i]*B[j]+A[i+1]*B[j+2] for i,j in product((0,2),(0,1)))
def power(Q,n):
    x=I
    for _ in range(n):
        x=dot(x,Q)
    return x

def regime(lam,exp,asym=False):
    P=J((1+lam)/2)
    D=had(P,(R(1,2),1,R(1,2),1)) if not asym else P
    F=sum2(P,scale(-1,D))
    occupation=inv(sum2(I,scale(-1,F)))
    Q=dot(occupation,D)
    k=det(Q)
    p=Q[2]/(Q[1]+Q[2])
    w=lambda M:p*(M[0]+M[1])+(1-p)*(M[2]+M[3])
    d=(3,1,5,3) if asym else (3,)*4
    if exp:
        factors=tuple(R(1,2**x) for x in d)
        K=dot(inv(sum2(I,scale(-1,had(F,factors)))),had(D,factors))
        K=scale(R(25,16) if not asym else R(1),K)
    else:
        K=dot(occupation,sum2(had(D,d),dot(had(F,d),Q)))
    Z=sum2(dot(K,Q),scale(-1,dot(Q,K)))
    g=w(dot(K,K))-w(K)**2
    m=[g*(1-k)**2*k**j for j in range(1,5)]
    s=[(g*(1-k)**2*k)**2*k**j for j in range(5)]
    for mid in (3,5):
        for j in range(5):
            direct=R(0)
            for pick in product((0,1),repeat=4):
                t=[a+b for a,b in zip((0,3,3+mid,6+mid+j),pick)]
                T=K
                for a,b in zip(t,t[1:]):
                    T=dot(dot(T,power(Q,b-a-1)),K)
                direct+=(-1)**sum(pick)*w(T)
            T=Z
            for n in (1,mid-2,1+j):
                T=dot(dot(T,power(Q,n)),Z)
            assert direct==w(T)==s[j]
    return k,g,m,s

def audit(exp):
    results=[]
    for lam,asym in ((R(-1,2),False),(R(1,2),False),(R(1,2),True)):
        k,g,m,s=regime(lam,exp,asym)
        print('exp regime k g m1 s0',exp,lam,asym,k,g,m[0],s[0])
        results.append((m,s))
    for neg in (0,2):
        m=[(a+3*b)/4 for a,b in zip(results[neg][0],results[1][0])]
        s=[(a+3*b)/4 for a,b in zip(results[neg][1],results[1][1])]
        print('mixture',neg,'det m and s',det((m[0],m[1],m[1],m[2])),det((s[1],s[2],s[2],s[3])))
        print('s',*s)
        for t in (R(-5,2),R(7,2)):
            print('witness',t,s[1]+2*t*s[2]+t*t*s[3])
        if neg==0:
            den=s[0]*s[2]-s[1]*s[1]
            a,b=(s[1]*s[3]-s[2]*s[2])/den,(s[1]*s[2]-s[0]*s[3])/den
            assert s[4]+a*s[2]+b*s[3]==0
            print('support polynomial',a,b)
            for k,other in ((R(-2,7),R(2,5)),(R(2,5),R(-2,7))):
                assert a+b*k+k*k==0
                mass=(s[1]-other*s[0])/(k-other)
                if exp:
                    print('weight, share lower',mass,16*mass/(k**2*(1-k)**4))

if __name__=='__main__':
    audit(True)
    audit(False)
