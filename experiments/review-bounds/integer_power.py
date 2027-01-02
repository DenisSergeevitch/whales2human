"""An explicit finite experiment. Numbers rounded for this test on purpose."""
from fractions import Fraction as F
from math import comb,isqrt,ceil

N=3109
C=(293,-619,707,-867,1204,-719,90,-134,67,-33,11)
X=tuple(map(F,('0','0.016816701274608','0.061946432254016','0.123188285047124',
           '0.177549123610420','0.195954186861145','0.803871039492612',
           '0.827903123943505','0.894699424628583','0.964080825713749','1')))
assert all(0<=x<=F(1,5) or F(4,5)<=x<=1 for x in X)
assert all(x<y for x,y in zip(X,X[1:]))


def pair(k,a,sign):
    v=[max(0,sign*w) for w in C]
    v[-1]+=a-168
    v[0]+=N-sum(v)
    assert sum(v)==N and min(v)>=0
    assert sum(w for w,x in zip(v,X) if x>F(1,2))==a-int(sign<0)
    q=[sum(F(w*comb(k,j),N)*x**j*(1-x)**(k-j)
           for w,x in zip(v,X)) for j in range(k+1)]
    assert sum(q)==1
    return q


def sample(p,q):
    # log(100/19)>1.66 by truncating the positive series for 2 atanh(81/119).
    y=F(81,119)
    assert 2*sum(y**j/j for j in range(1,39,2))>F(166,100)
    scale=10**36
    r=sum(isqrt(int(a*b*scale**2)) for a,b in zip(p,q))/F(scale)
    assert len(p)==len(q) and 0<r<1
    lower=ceil(F(83,100)*r/(1-r))
    assert 2*(lower-1)*(1-r)/r<F(166,100)
    return lower


if __name__=="__main__":
    for a in (218,322):
        p,q=F(a-1,N),F(a,N)
        best=sample([p,1-p],[q,1-q])
        print('threshold',a,'perfect binary status, necessary independent draws',best)
        for k in (10,11,20):
            b=sample(pair(k,a,-1),pair(k,a,1))
            print('reviews',k,'necessary draws',b,'necessary votes',b*k)
