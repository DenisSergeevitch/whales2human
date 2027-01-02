"""Matched-pair design calculation. Every response is synthetic."""
from math import comb, sqrt
import numpy as np

N=10000
SIZES=(8,17,32,64,128,256,512)
SCHEDULE=((1.,1.,0.),(.75,.75,.10),(.50,.75,.10))
QUESTIONS=((.5,.20),(.5,.20),(.15,.10),(.35,.15))


def distribution(mu,delta,retention,visible,flip):
    # Paired outcomes ordered as missing, neither, high only, low only, both.
    def both(d):
        a,b=mu-d/2,mu+d/2
        return np.array([(1-a)*(1-b),b*(1-a),a*(1-b),a*b])
    z=(1-visible)*both(0)+visible*((1-flip)*both(delta)+flip*both(-delta))
    assert abs(z.sum()-1)<1e-12 and min(z)>=0
    assert abs(z[1]-z[2]-visible*(1-2*flip)*delta)<1e-12
    return np.r_[1-retention,retention*z]


def wilson(x):
    z=1.959963984540054
    p=x/N
    mid=(p+z*z/(2*N))/(1+z*z/N)
    rad=z*sqrt(p*(1-p)/N+z*z/(4*N*N))/(1+z*z/N)
    return (mid-rad,mid+rad)


def holm(p):
    order=np.argsort(p,axis=0)
    sorted_p=np.take_along_axis(p,order,axis=0)
    accept=np.logical_and.accumulate(sorted_p<=np.array([.0125,.05/3,.025,.05])[:,None,None,None],axis=0)
    return np.take_along_axis(accept,np.argsort(order,axis=0),axis=0)


def sign_table():
    t=np.ones((513,513))
    for n in range(1,513):
        mass=2.**(-n)
        tail=0
        for j in range(n,-1,-1):
            tail+=mass
            t[n,j]=min(1.,tail)
            mass*=j/(n-j+1)
        assert abs(t[n,n]-2.**(-n))<1e-12
    for i in range(1,15):
        for j in range(i+1):
            assert abs(t[i,j]-sum(comb(i,k) for k in range(j,i+1))*2.**-i)<1e-12
    return t


def simulate(s,e,c,t):
    rng=np.random.default_rng(14000+100*s+10*e+c)
    u,d=QUESTIONS[e]
    off=distribution(u,0,*SCHEDULE[s])
    on=distribution(u,2*d,*SCHEDULE[s])
    samples=np.ones((N,len(SIZES),2))
    for begin in range(0,N,250):
        shape=(250,532)
        if c==1:
            typ=rng.integers(0,2,shape,dtype=np.int8)
            draws=np.empty((*shape,5),dtype=np.int16)
            for k,dist in enumerate((off,on)):
                sel=typ==k
                draws[sel]=rng.multinomial(8,dist,size=sel.sum())
        else:
            draws=rng.multinomial(8,off if c==0 else (on+off)/2,size=shape)
        n=8-draws[:,:,0]
        low=draws[:,:,3]+draws[:,:,4]
        high=draws[:,:,2]+draws[:,:,4]
        valid=n>=3
        def train(x):
            return np.sum(x[:,:20]*valid[:,:20],axis=1,keepdims=True)
        m,a,b=map(train,(n,low,high))
        base=(a+b+1)/(2*m+2)
        pl,ph=(a+1)/(m+2),(b+1)/(m+2)
        pl,ph=np.where(b>a,pl,base),np.where(b>a,ph,base)
        def improvement(y,p):
            if e in (0,3):
                return y*np.log(p/base)+(n-y)*np.log((1-p)/(1-base))
            factor=2500 if e==1 else 1
            return factor*(y*((1-base)**2-(1-p)**2)+(n-y)*(base**2-p**2))
        gain=(improvement(low,pl)+improvement(high,ph))/(2*np.maximum(1,n))
        diff=high-low
        valid=valid[:,20:]
        y=(gain[:,20:]*valid)
        pos=(diff[:,20:]>0)&valid
        nonzero=(diff[:,20:]!=0)&valid
        idx=np.arange(250)
        cum=[v.cumsum(axis=1) for v in (y,pos,nonzero)]
        for i,size in enumerate(SIZES):
            rich=n[:,20:20+size].argmax(axis=1)
            for j in (0,1):
                g,w,l=[q[:,size-1]-j*v[idx,rich] for q,v in zip(cum,(y,pos,nonzero))]
                samples[begin:begin+250,i,j]=np.where((g>0)&(b[:,0]>a[:,0])&(l>0),t[l,w],1.)
    return samples


def main():
    t=sign_table()
    print("minimum untied all-positive dates",next(i for i in range(1,513) if t[i,i]<=.0125))
    print("Each cell represents ordinary and richest-date-removed estimates, with Wilson limits.")
    def fmt(x):
        lo,hi=wilson(x)
        return f"{x/N:.4f}[{lo:.4f},{hi:.4f}]"
    for s,settings in enumerate(SCHEDULE):
        null=np.array([simulate(s,e,0,t) for e in range(4)])
        alarms=holm(null).any(axis=0)
        assert np.array_equal(alarms,null.min(axis=0)<=.0125)
        alarms=alarms.sum(axis=0)
        print("scenario",s,"retention availability swap",*settings)
        for size,row in zip(SIZES,alarms):
            print("null",size,*map(fmt,row))
        for e in range(4):
            rates=np.array([(simulate(s,e,c,t)<=.0125).sum(axis=0) for c in (1,2)])
            passed=[]
            for j,size in enumerate(SIZES):
                power=rates[:,j,:].ravel()
                ok=wilson(max(alarms[j]))[1]<=.05 and wilson(min(power))[0]>=.80
                print(143+e,size,*map(fmt,power),int(ok))
                if ok:
                    passed.append(size)
            print("first qualifying",s,143+e,passed[0] if passed else "none")


if __name__=="__main__":
    main()
