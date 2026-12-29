"""Exact lag checks for unmarked gaps. Standard library only."""
from fractions import Fraction as R


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def scale(t,a):
    return tuple(t*x for x in a)


def mul(a,b):
    return tuple(a[2*i]*b[j]+a[2*i+1]*b[2+j] for i in range(2) for j in range(2))


def inv(a):
    x,y,z,t=a
    return scale(R(1)/(x*t-y*z),(t,-y,-z,x))


def each(a,b):
    return tuple(x*y for x,y in zip(a,b))


I = (R(1),R(0),R(0),R(1))
all_ones = (R(1),)*4


def power(q,n):
    t = I
    for _ in range(n):
        t = mul(t,q)
    return t


def mean(a,w):
    return w[0]*(a[0]+a[1])+w[1]*(a[2]+a[3])


def arrival(lam, rates, durations, mode, jitter):
    """Transform of a retained interval, lag covariances and contrasts."""
    p = scale(R(1,2),(1+lam,1-lam,1-lam,1+lam))
    d = each(p,rates*2)
    f = sub(p,d)
    u = inv(sub(I,f))
    q = mul(u,d)
    total = sum(rates)
    w = tuple(r/total for r in rates)
    assert mean(q,w) == 1 and w[0]*q[1] == w[1]*q[2]
    k = q[0]+q[3]-1
    assert (k>0)-(k<0) == (lam>0)-(lam<0)
    if mode=='time':
        b = mul(u,add(each(d,durations),mul(each(f,durations),q)))
        noise_correction = R(1)
    else:
        z = tuple(R(1,2)**n for n in durations)
        b = mul(inv(sub(I,each(f,z))),each(d,z))
        noise_correction = R(25,16) if jitter else R(1)
    baseline = mean(b,w)**2
    cov = [mean(mul(mul(b,power(q,i)),b),w)-baseline for i in range(7)]
    assert all(v==cov[0]*k**i for i,v in enumerate(cov))
    if mode=='time':
        if jitter:
            cov[0] -= 1
    else:
        cov = [x*noise_correction**(1 if i==0 else 2) for i,x in enumerate(cov)]
    m = tuple(cov[j]-2*cov[j+1]+cov[j+2] for j in range(1,5))
    assert m == tuple(cov[1]*(1-k)**2*k**(j-1) for j in range(1,5))
    return k, cov, m


def matrix(m):
    a,b,c = m[:3]
    return a*c-b*b


def witness(m,t):
    return m[0]+2*t*m[1]+t*t*m[2]


def recover(m):
    """The quadratic giving the two nonzero components, if the model fits."""
    h = matrix(m)
    if h==0:
        raise ValueError('singular two-component system')
    a,b,c,d = m
    s = (a*d-b*c)/h
    p = (b*d-c*c)/h
    return s,p


def compare():
    time = (3,)*4
    rates = (R(1,2),R(1))
    alt = R(-1,2)
    repeat = R(1,2)
    for mode in ('time','bounded'):
        for jitter in (False,True):
            for r in (rates, (R(1,2),)*2):
                for lam in (alt, repeat, R(-1), R(0)):
                    k, cov, m = arrival(lam,r,time,mode,jitter)
                    assert (not any(m)) == (r[0]==r[1] or lam==0)
                    if m[0]:
                        assert m[0]*lam>0 and m[1]/m[0]==k
                    print(mode, int(jitter), 'unequal' if r==rates else 'equal',
                          'lambda k cov1 cov2 m1',lam,k,cov[0],cov[1],m[0])
            km,_,minus = arrival(alt,rates,time,mode,jitter)
            kp,_,plus = arrival(repeat,rates,time,mode,jitter)
            m = add(scale(R(1,4),minus),scale(R(3,4),plus))
            print('mixture', *m)
            print('determinant', matrix(m))
            s,p = recover(m)
            assert (s,p)==(km+kp,km*kp)
            wm = (m[1]-kp*m[0])/(km*(km-kp))
            wp = (m[1]-km*m[0])/(kp*(kp-km))
            assert wm==minus[0]/(4*km) and wp==3*plus[0]/(4*kp)
            print('roots and masses',km,kp,wm,wp)
            for t in (R(-5,2),R(7,2)):
                v = witness(m,t)
                print('witness', t, v, float(v))
                if mode=='bounded':
                    # Fixed design. sqrt(2 log 40) <= 2.72, sqrt(2 log 10) <= 2.15.
                    # Strictly exceed a conservative 4.87 standard range factors.
                    cost=(R(487,100)*(1+abs(t))**2/abs(v))**2
                    print('sufficient windows',cost.numerator//cost.denominator+1)
        k,c,m = arrival(repeat,(R(1),R(1)),(3,1,5,3),mode,False)
        print('directed durations',k,c[0],m[0],m[1])
        _,_,positive = arrival(repeat,rates,time,mode,False)
        fake = scale(R(1,2),add(m,positive))
        print('same true sign, mixed timing determinant',matrix(fake))
        assert m[0]<0 and matrix(fake)<0
    return True


if __name__ == '__main__':
    compare()
