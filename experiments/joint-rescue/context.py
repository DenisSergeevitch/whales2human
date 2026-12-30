"""Paired synthetic histories. No animal recordings or external inputs."""
import numpy as np
from scipy.signal import lfilter
from scipy.fft import rfft, ifft
from scipy.ndimage import maximum_filter1d
from instrument import RATE,MICS,SCALE,LEVEL,unit
from legacy import features
from beam import detector
N=32768
L=4096
FFT=33000
FR=np.arange(FFT//2+1,dtype=float)*RATE/FFT
F=np.where((FR>=1600)&(FR<=5500))[0]
W=(2*np.pi*FR[F]/RATE).astype('f')
PASS=np.minimum(np.minimum((FR[F]-1600)/800,(5500-FR[F])/800),1).astype('f')
MODES=['clean','echo','rival','combined']
SEED={'E':54720733,'Q':41973826,'W':59748133}
def scene(tag,m,i):
    rng=np.random.default_rng([SEED[tag],m,i])
    r=rng.uniform
    u=unit(rng.standard_normal(3))
    v=unit(np.cross(u,rng.standard_normal(3)))
    tau=MICS@u*SCALE
    change=tag=='W'
    noise=rng.standard_normal((4,N),dtype=np.float32)
    a=r(.10,.47)
    level=r(.85,1.15)*(1.55 if m==3 else 1.)
    base=level*lfilter([np.sqrt(1-a*a)],[1.,-a],noise,axis=1).astype('f')
    gain=r(.78,1.22,4)
    if change:
        base+=r(.12,.25)*rng.standard_normal((1,N))
    if m==3:
        for j in range(36):
            base[rng.integers(4),rng.integers(N)]+=r(-14,14)
    # 0.41-0.64s and 0.8-1.6s. Time of fifth click inside final frame.
    duration=r(.41,.64) if (i//2)%2==0 else r(.80,1.60)
    profile=r(.8,1.2,4)
    if duration>.70:profile*=np.array([3,3,1,1])
    times=np.rint(np.r_[0,np.cumsum(profile)]/profile.sum()*duration*RATE).astype(int)
    times+=N-L+rng.integers(100,L-430)-times[-1]
    # Relocate one earlier pulse and its reflection, keeping the last frame unchanged.
    swapped=int(rng.choice(np.flatnonzero(times<N-L-420)))
    freq=r(2400,4600) if change else r(2750,4060)
    width=r(2.6,4.7);chirp=r(-.016,.016)
    amp=r(1.7,2.7) if i%2==0 else r(3.4,5.)
    drift=r(-1.,1.,4)*(1.5 if change else 1.0) if m==3 else np.zeros(4)
    theta=r(-.20,.20) if change else r(-.06,.06)
    slope=r(-.10,.10) if m==3 else 0
    echo=rng.integers(65,280)
    def pulse(y,time,position,amplitude,phase):
        delta=MICS@position*SCALE+drift*time/N
        t=LEVEL-delta[:,None]
        envelope=np.exp(-.5*(t/(width*np.where(t<=0,.84,1.15)))**2)
        y[:,time+LEVEL]+=gain[:,None]*amplitude*envelope*np.cos(2*np.pi*freq/RATE*t+phase+chirp*t*t)
    if m in (2,3):
        other=unit(-u+r(-.48,.48)*v)
        sh=rng.integers(-65,66)
        for t in times:
            pulse(base,t+sh+rng.integers(-5,6),other,r(2.8,5.3),r(-1,1))
    waves=np.stack([base,base])
    for j,t in enumerate(times):
        vec=unit(u+(theta+(j-2)*slope)*v)
        power=amp*r(.85,1.15)
        phase=r(-.8,.8)
        for k,pos in enumerate(((-vec if j==swapped else vec),vec)):
            pulse(waves[k],t,pos,power,phase)
            if m in (1,3):
                pulse(waves[k],t+echo,pos*np.array([1.,1.,-1.]),-.72*power,phase)
    assert np.array_equal(waves[0,:,-L:],waves[1,:,-L:]) and not np.array_equal(*waves)
    assert times[-1]>=N-L and times[0]>100 and times[-1]-times[0]>L
    return waves,tau,[int(times[-1]-times[0]),int(swapped)]
def history(x,tau):
    f=rfft(x,n=FFT,axis=2,workers=1)
    w=np.exp(1j*tau[:,:,None].astype('f')*W)
    wanted=(f[:,:,F]*w).sum(axis=1)/2.
    opposite=(f[:,:,F]*w.conj()).sum(axis=1)/2.
    cross=(w*w).mean(axis=1)
    scale=np.sqrt(np.maximum(1.-np.abs(cross)**2,.16))
    diff=(wanted-cross*opposite)/scale
    reverse=(opposite-cross.conj()*wanted)/scale
    def env(a):
        buf=np.zeros((len(a),FFT),dtype=np.complex64)
        buf[:,F]=a*PASS
        z=np.abs(ifft(buf,axis=1,workers=1))[:,:N]
        s=z.reshape(len(x),512,64)
        rms=np.sqrt(np.median(np.mean(s*s,axis=2),axis=1))[:,None]
        return z/np.maximum(rms,1e-8)
    a,b,g,h=map(env,(wanted,opposite,diff,reverse))
    def peak(z):
        good=z*(maximum_filter1d(z,801,axis=1)==z)
        v=np.partition(good,-7,axis=1)[:,-7:]
        v=np.sort(v,axis=1)[:,::-1]
        return np.column_stack([v[:,2:6],v[:,3]-v[:,4],v[:,4]-v[:,5],v[:,:4].mean(1),v[:,4]/np.maximum(.05,v[:,3]),
              good[:,-L:].max(1)])
    out=[peak(q) for q in (a,b,g,h)]
    for left,right in [(a,b),(g,h)]:
        other=maximum_filter1d(right,11,axis=1)
        out.extend([peak(left-.60*other),peak(left**2/(1.+other))])
    return np.column_stack(out)
def batch(args):
    tag,m,lo,end=args
    arr,direction,aux=zip(*(scene(tag,m,i) for i in range(lo,end)))
    x=np.concatenate(arr)
    tau=np.repeat(np.array(direction),2,axis=0)
    short=x[:,:,-L:]
    r,_=detector(short,tau)
    a=features(short)
    assert np.array_equal(a[::2],a[1::2]) and np.array_equal(r[::2],r[1::2])
    z=history(x,tau)
    return np.column_stack((a,r,z)),np.array(aux)

def build(tag, mapper):
    n = 600 if tag == 'E' else 500
    work = [(tag,m,i,min(i+6,n)) for m in range(4) for i in range(0,n,6)]
    blocks, metadata = zip(*mapper(batch, work))
    z = np.concatenate(blocks)
    assert z.shape == (8*n,134) and np.isfinite(z).all()
    assert np.array_equal(z[::2,:62], z[1::2,:62])
    return z, np.concatenate(metadata)
