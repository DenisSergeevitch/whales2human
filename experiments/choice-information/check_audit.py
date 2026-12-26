"""Independent floating checks. Integer bounds in blind.py and quarter.cpp decide."""
from math import log
import numpy as np
from scipy.special import bdtr
from scipy.stats import binom


def support_bound(n):
    """Condition on the mask counts, compute two binomial tail probabilities.
    Include the entire admissible domain except negligible numerical tails.
    """
    h0,h1,rate,price = {677:(.047,.056,.5,2.75),800:(.044,.059,.25,2.72)}[n]
    m,a,j=np.broadcast_arrays(np.arange(0,190)[:,None,None],
                              np.arange(0,100)[None,:,None],np.arange(0,100)[None,None,:])
    ok=(a<=m) & (j<=a)
    m,a,j=m[ok],a[ok],j[ok]
    lprob=binom.logpmf(m,n,.1)+binom.logpmf(a,m,rate)
    keep=lprob > -60
    m,a,j,p=m[keep],a[keep],j[keep],np.exp(lprob[keep])
    v=n-m
    pr0,pr1=(.5-h0)/.9,(.55-h1)/.9
    left=log((1-pr1)/(1-pr0))
    slope=log(pr1/pr0)-left
    boundary=(log(price)-v*left-j*log(h1/h0)-(a-j)*log((.1-h1)/(.1-h0)))/slope
    cut=np.floor(boundary).astype(int)
    assert (cut>=0).all() and (cut<v).all()
    p0=p*binom.pmf(j,a,h0*10)
    p1=p*binom.pmf(j,a,h1*10)
    assert abs(p0.sum()-1)<1e-10 and abs(p1.sum()-1)<1e-10
    loss=p1@bdtr(cut,v,pr1)
    risk=p0@binom.sf(cut,v,pr0)
    return float(1+price*(.05-risk)-loss)


def fourier(n,q):
    """Roots-of-unity filter. Unclipped for n=678, including its tie moments."""
    assert n in (678,801)
    shift,rate,D=([1,-1,2,-2,0],.5,4096) if n==678 else ([138,-138,543,-560,7],.25,1<<20)
    assert n*max(map(abs,shift)) < D//2
    s=np.arange(D)
    s[s>=D//2]-=D
    weight=.1*rate
    z=np.exp(2j*np.pi*np.arange(D//2+1)/D)
    c=.1-weight
    a=q*z**shift[0]+(.9-q)*z**shift[1]+weight*z**shift[3]+c*z**shift[4]
    b=(q-.1)*z**shift[0]+(1-q)*z**shift[1]+weight*z**shift[2]+c*z**shift[4]
    live=np.maximum(abs(a),abs(b))**(n-1)>1e-17
    pref=np.full(len(live),2./D)
    pref[0]=pref[-1]=1./D
    if n==801:
        rule=np.minimum(1,np.maximum(0,(s-7573+41)/81.))
    else:
        rule=(s>45)+1.077864*(s==45)
    coeff=(np.fft.rfft(rule)*pref)[live]
    a,b,z=a[live],b[live],z[live]
    assert np.all(abs(a)>.7) and np.all(abs(b)>.7)
    if n==678:
        spike=(np.fft.rfft((s==45).astype(float))*pref)[live]
        minus=.014245*weight*spike*z**(-2)/a
        plus=.015275*weight*spike*z**2/b
    # Propagate from the dominant side, so no underflowed value is scaled up.
    g=abs(a)>=abs(b)
    ar=a[g]**n
    br=b[~g]**n
    r=b[g]/a[g]
    t=a[~g]/b[~g]
    totals=np.zeros(n+1)
    for j in range(n+1):
        ca=cb=coeff
        if n==678:
            ca=coeff-j*plus-(n-j)*minus
            cb=coeff-(n-j)*plus-j*minus
        totals[j]+=np.real(ca[g]@ar)
        totals[n-j]+=np.real(cb[~g]@br)
        ar*=r
        br*=t
    return dict(n=n,q=q,modes=int(live.sum()),count=len(totals),upper=float(totals.max()),
                lower=float(totals.min()),high_index=int(totals.argmax()),low_index=int(totals.argmin()))


def bin_check(n,d):
    k=int(binom.isf(.05,n,.5))
    tie=(.05-binom.sf(k,n,.5))/binom.pmf(k,n,.5)
    return float(binom.sf(k,n,.5+d)+tie*binom.pmf(k,n,.5+d))
