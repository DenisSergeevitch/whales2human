"""Fourth products on disjoint timestamps, exact checks including controls."""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import contrast as c
from contrast import R, I, mul, add, sub, inv, scale, each, power, mean, witness


def moment(sample, j):
    """One fourth product from consecutive gap scores, offsets j = 0,...,4."""
    if len(sample) < 15 or j not in range(5):
        raise ValueError('need 15 gap scores per complete block and 0 <= j <= 4')
    z = [sample[i]-sample[i+1] for i in (0,3,6,9+j)]
    return z[0]*z[1]*z[2]*z[3]


def assess(s):
    """Sufficient signs, plus a polynomial residual for a two-root support.

    For exact population inputs only. The method assumes a valid process.
    """
    s0,s1,s2,s3,s4 = map(R,s)
    if min(s0,s2,s4)<0 or not s0>=s2>=s4:
        raise ValueError('inconsistent even moments')
    gram = s0*s2-s1*s1
    if gram<0:
        raise ValueError('negative Gram determinant')
    both = s1*s3 < s2*s2
    if not gram:
        return both, None
    a = (s1*s3-s2*s2)/gram
    b = (s1*s2-s0*s3)/gram
    residual = s4+a*s2+b*s3
    if residual<0:
        raise ValueError('negative square')
    return both, (a,b,residual)


def matrices(lam, rates, times, mode, jitter):
    stay = (1+lam)/2
    p = stay,1-stay,1-stay,stay
    d = each(p,rates*2)
    f = sub(p,d)
    u = inv(sub(I,f))
    q = mul(u,d)
    w = tuple(r/sum(rates) for r in rates)
    if mode=='time':
        b = mul(u,add(each(d,times),mul(each(f,times),q)))
    else:
        z = tuple(R(1,2)**n for n in times)
        b = mul(inv(sub(I,each(f,z))),each(d,z))
        if jitter:
            b = scale(R(25,16),b)
    return q,b,w


def expanded(q,b,w,pos):
    """Expand sixteen terms before cancelling any dependence."""
    ans = 0
    for bit in product((0,1), repeat=4):
        chosen = set(x+y for x,y in zip(pos,bit))
        u = I
        for i in range(pos[-1]+2):
            u = mul(u,b if i in chosen else q)
        ans += (-1)**sum(bit)*mean(u,w)
    return ans


def blocks(q,b,w,pos):
    z = sub(mul(b,q),mul(q,b))
    u = z
    for x,y in zip(pos,pos[1:]):
        assert y>=x+3
        u = mul(mul(u,power(q,y-x-2)),z)
    return mean(u,w)


def sequence(lam, rates, times, mode, jitter):
    q,b,w = matrices(lam,rates,times,mode,jitter)
    k = q[0]+q[3]-1
    g = mean(mul(b,b),w)-mean(b,w)**2
    if mode=='bounded':
        assert abs(g)<=R(1,4)
    out = []
    for j in range(5):
        value = g*g*(1-k)**4*k**(j+2)
        for sep in (3,5):
            pos=(0,3,3+sep,6+sep+j)
            assert expanded(q,b,w,pos)==blocks(q,b,w,pos)==value
        out.append(value)
    return tuple(out)


def check_mixture():
    rates = R(1,2),R(1)
    km,kp = R(-2,7), R(2,5)
    for mode in ('time','bounded'):
        for jitter in (False,True):
            a,p = (sequence(lam,rates,(3,)*4,mode,jitter)
                   for lam in (R(-1,2),R(1,2)))
            assert not assess(a)[0] and not assess(p)[0]
            m = add(scale(R(1,4),a),scale(R(3,4),p))
            both, poly = assess(m)
            assert both and poly==(km*kp,-km-kp,0)
            vm = (m[1]-kp*m[0])/(km-kp)
            vp = m[0]-vm
            assert vm==a[0]/4 and vp==3*p[0]/4
            print(mode, 'jitter', int(jitter), 'masses',vm,vp,
                  'mixed polynomial',*poly)
            if mode=='bounded':
                for root,v in ((km,vm),(kp,vp)):
                    lb = 16*v/(root**2*(1-root)**4)
                    print('regime share at least',root,lb,float(lb))
                for t in (R(-5,2),R(7,2)):
                    val = witness(m[1:],t)
                    n = (R(487,100)*(1+abs(t))**2/abs(val))**2
                    print('witness',t,val,'sufficient windows',int(n)+1)
            for lam,rs in ((R(-1),rates),(R(0),rates),(R(1,2),(R(1,2),)*2)):
                s = sequence(lam,rs,(3,)*4,mode,jitter)
                assert not assess(s)[0] and (s[0]>0)==(lam==-1)
        directed=sequence(R(1,2),(R(1),R(1)),(3,1,5,3),mode,False)
        normal=sequence(R(1,2),rates,(3,)*4,mode,False)
        mixed=scale(R(1,2),add(directed,normal))
        both,poly=assess(mixed)
        assert not both and poly==(R(1,5),R(-9,10),0)
        print(mode,'directed + symmetric',both,*poly)


def three_moments():
    # Physical realizations in the first, two-factor design.
    for mode in ('time','bounded'):
        eps=R(1) if mode=='time' else R(1,1000)
        for r in (R(1,4),R(1,2)):
            moments = [0]*4
            for k in (-r,r):
                lam = 3*k/(2+k)
                assert -1<=lam<1
                diff = eps/(k*(1-k))
                if mode=='time':
                    step = 1/(k*k*(1-k))
                    km,_,m=c.arrival(lam,(R(1,2),R(1)),(step,)*4,mode,False)
                    assert km==k and m[0]==R(2,9)*diff**2*(1-k)**2*k
                else:
                    # At z=0 the contrast is zero. At z=1/2 it overshoots.
                    z = R(1,2)
                    end = lam*z*(1-z)/(2*(1-z*(1+lam)/4))
                    assert 0<diff/end<1
                for j in range(4):
                    moments[j]+=R(1,9)*diff**2*(1-k)**2*k**(j+1)
            assert moments==[0,2*eps**2/9,0,2*eps**2*r**2/9]
            print(mode,'radius',r,'pair moments',*moments)


if __name__=='__main__':
    check_mixture()
    three_moments()
