"""Distance from three signed lags, and a conservative test with bounded errors."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt


def exact_range(L,p,q,z):
    """Scalar seconds on fixed straight array. Return range in metres.

    Singular data need an explicit ambiguity analysis. Inconsistent lags
    are rejected, including extraneous solutions introduced by squaring.
    """
    D=p+3*q-z
    if D==0:
        raise ValueError('singular or inconsistent')
    W=(z*z-p*p-3*q*q)/D
    den=p*p+q*q+(p+q)*W
    if W<0 or den<=0:
        raise ValueError('inconsistent')
    c=L*sqrt(2/den)
    r=c*W/2
    x=(L*L-c*c*q*q-2*c*r*q)/(2*L)
    if abs(x)>r+1e-8 or any(r+c*lag < -1e-8 for lag in (p,q,z)):
        raise ValueError('extraneous squared solution')
    for t,lag in ((-L,p),(L,q),(2*L,z)):
        if abs(sqrt(max(0.,r*r+t*t-2*x*t))-r-c*lag)>1e-5:
            raise ValueError('direct range check failed')
    return r


def upper(L,p,q,z,error):
    """A positive-lag test. Missing return means abstention."""
    p,q,z=p-2*error,q-2*error,z+2*error
    D=p+3*q-z
    if min(p,q,z-4*error,D)<=0:
        return None
    U=(z*z-p*p-3*q*q)/D
    if U<0:
        return None
    P=(p+q)/2
    return L*U/(2*sqrt(P*(P+U)))


def uniform(a,b,L,w,error):
    """Check sufficiency with exact rational arithmetic up to the displayed root."""
    f=Q(a,L)
    eta=4*w*error/L
    K=2-4*f-5*eta
    if 1-2*f<=eta or K<=0:
        return None,False
    W=2*f+((12+10*f)*eta+eta*eta)/K
    S=1-f-eta
    bound2=(L*W)**2/(4*S*(S+W))
    return bound2,bound2<b*b


def main():
    print('L, timestamp error in ms, uniform upper in m, guaranteed exclusion')
    for L,ms in product((31,50,100,200,500),map(Q,('0','.25','.5','1','5'))):
        bound,passed=uniform(15,30,L,1600,ms/1000)
        print(L,float(ms),f'{sqrt(bound):.7f}' if bound is not None else '-',passed)
        if L==100 and ms==Q(1,2):
            print('primary exact squared bound',bound,'vs 900')
    print('0.5 ms at L=100. position error in m, upper in m, guaranteed exclusion')
    for d in map(Q,('.25','1','5')):
        bound,passed=uniform(15,30,100,1600,Q(1,2000)+d/1400)
        print(float(d),f'{sqrt(bound):.7f}' if bound is not None else '-',passed)


if __name__=='__main__':
    main()
