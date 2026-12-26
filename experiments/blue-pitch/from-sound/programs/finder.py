"""Find blue whale B calls as a free falling ridge and measure their pitch. No list of pitches and no given shape.
usage: finder.py INDIR OUT.csv [--reverse] [--shard=i/n]      INDIR: npz of fetch.py (250 Hz sound of one hour plus 64 s either side)"""
import sys,os,glob,csv,numpy as np
from numba import njit
from scipy.signal import firwin
FS=250;NW=512;HOP=64;NFFT=2048            # 2.05 s Hann windows every 0.256 s, bins of 0.122 Hz
DT=HOP/FS;DF=FS/NFFT
LO,HI=34.,54.                              # band of the ridge, the same in every year
L=30                                       # ridge length: 30 steps = 7.7 s
UP,DN=1,3                                  # one step may rise 1 bin or fall 3 bins: +0.48 to -1.43 Hz a second
SOFT=25.                                   # dB: levels are squeezed as 25 tanh(dB/25), so one loud moment cannot make a call but the top stays the top
NB=8                                       # steps looked at before a start, 2.0 s
CUT=float(os.environ.get('CUT','9'))       # calls are listed from here; the count and the pitch use score >= 12 (plan v2). Least mean level of the ridge above the noise, dB
STEP=5.0                                   # least rise of the level at the start, dB
SOLID=0.75;LEAD=5.0;TAIL=3.0               # share of the ridge at least 3 dB above the noise; least level of its first and of its last 2 s, dB
DROP=(1.5,6.0);RMS=0.45                    # total fall of the fitted curve in 7.4 s and scatter around it, Hz
def spec(x):
    n=(len(x)-NW)//HOP+1;w=np.hanning(NW+1)[:-1]
    k0,k1=int(np.floor(12/DF)),int(np.ceil(62/DF));P=np.empty((n,k1-k0),np.float32)
    ix=np.arange(NW)[None]+HOP*np.arange(n)[:,None]
    for a in range(0,n,2000):P[a:a+2000]=np.abs(np.fft.rfft(x[ix[a:a+2000]]*w,NFFT,axis=1)[:,k0:k1])**2
    return P,np.arange(k0,k1)*DF,(np.arange(n)*HOP+NW/2)/FS     # power, Hz, centre time in s
def whiten(P):
    """dB above the mean noise power of each frequency, taken from the 20th percentile of 10 min blocks (0.223 of the mean for noise)"""
    n=len(P);b=min(n,int(600/DT));c=np.arange(0,max(1,n-b+1),b//2)
    q=np.log10(np.array([np.percentile(P[a:a+b],20,axis=0) for a in c])/0.223+1e-12);m=c+b/2
    B=np.empty_like(P)
    for j in range(P.shape[1]):B[:,j]=np.interp(np.arange(n),m,q[:,j])
    return 10*(np.log10(P+1e-12)-B),10*B
@njit(cache=True)
def ridge(E,L,UP,DN):
    n,m=E.shape;S=E.copy();N=np.empty_like(S);B=np.zeros((L,n,m),np.int8)
    for l in range(1,L):
        for t in range(n-l):
            for f in range(m):
                b=-1e9;bi=0
                for d in range(-DN,UP+1):
                    g=f+d
                    if g>=0 and g<m and S[t+1,g]>b:b=S[t+1,g];bi=d
                N[t,f]=E[t,f]+b;B[l,t,f]=bi
        for t in range(n-l,n):
            for f in range(m):N[t,f]=-1e9
        S,N=N,S
    return S,B
@njit(cache=True)
def before(E,NB,DN2):
    """best mean level of a path that would lead into (t,f) from above during the NB steps that end 0.5 s earlier"""
    n,m=E.shape;R=np.zeros_like(E);S=E.copy()
    for l in range(NB-1):
        N=np.full_like(E,-1e9)
        for t in range(1,n):
            for f in range(m):
                b=-1e9
                for d in range(-1,DN2+1):
                    g=f+d
                    if g>=0 and g<m and S[t-1,g]>b:b=S[t-1,g]
                N[t,f]=E[t,f]+b
        S=N
    for t in range(n):
        for f in range(m):
            b=-1e9
            if t>=NB+2:
                for d in range(0,9):
                    if f+d<m and S[t-2,f+d]>b:b=S[t-2,f+d]
            R[t,f]=b/NB if b>-1e8 else 0.
    return R
def path(B,t,f,L):
    p=[f]
    for l in range(L-1,0,-1):
        f=f+B[l,t,f];t+=1;p.append(f)
    return np.array(p)
def refine(E,p,t,F):
    o=np.empty(len(p));e=np.empty(len(p))
    for i,f in enumerate(p):
        a=max(1,f-2);b=min(E.shape[1]-1,f+3);k=a+int(np.argmax(E[t+i,a:b]));k=min(max(k,1),E.shape[1]-2)
        y0,y1,y2=E[t+i,k-1],E[t+i,k],E[t+i,k+1];d=y0-2*y1+y2
        o[i]=F[k]+(0.5*(y0-y2)/d if d<0 else 0)*DF;e[i]=y1
    return o,e
TAU=np.array([1.,1.5,2.,2.5,3.,4.,5.,7.,10.])
def curve(r,e):
    """least squares r(u)=c+A exp(-u/tau), weights by level, two rounds without far points; u in s from the first step"""
    u=np.arange(len(r))*DT;w=np.clip(e,0,15);best=None
    for rnd in range(2):
        b=None
        for tau in TAU:
            X=np.stack([np.ones_like(u),np.exp(-u/tau)],1);W=X*w[:,None];M=X.T@W+1e-9*np.eye(2);c=np.linalg.solve(M,W.T@r)
            q=r-X@c;s=float(np.sqrt((w*q*q).sum()/max(w.sum(),1e-9)))
            if b is None or s<b[0]:b=(s,c[0],c[1],tau,q)
        w=np.where(np.abs(b[4])>max(3*b[0],0.3),0,w);best=b
    return best[:4],float((w>0).mean())
def find(x,cut):
    P,F,T=spec(x);W,N=whiten(P);k=(F>=LO)&(F<=HI)
    E=W[:,k];E=E-np.maximum(0,np.median(E,1,keepdims=True)+1.6);Fk=F[k];N=N[:,(F>=50)&(F<=54)].mean(1);C=np.maximum(-3,SOFT*np.tanh(E/SOFT)).astype(np.float32)
    S,B=ridge(C,L,UP,DN);S=S/L;R=before(C,NB,6);J=np.where(S>=cut,S-0.5*np.maximum(R,0),-1e9)
    j=J.max(1);fi=J.argmax(1);j[len(j)-L:]=-1e9;cand=[]
    for t in np.flatnonzero(j>-1e8):
        if j[t]<j[max(0,t-6):t+7].max():continue               # the best start within 1.5 s
        f=fi[t];p=path(B,t,f,L);r,e=refine(E,p,t,Fk);cv,used=curve(r,e)
        cand.append((t,float(S[t,f]),float(R[t,f]),float(j[t]),r,e,p,cv))
    good=[]
    for t,s_,b_,jj,r,e,p,(s,c,A,tau) in cand:
        drop=A*(1-np.exp(-(L-1)*DT/tau));lead=C[t+np.arange(8),p[:8]].mean();tail=C[t+np.arange(L-8,L),p[-8:]].mean()
        if s_-b_<STEP or (e>=3).mean()<SOLID or lead<max(LEAD,s_-6) or tail<TAIL:continue
        if not(DROP[0]<=drop<=DROP[1]) or s>RMS:continue
        # a B call has a second, lower part 9 to 16 s after its start: it is not a start of its own
        if any(9<=(t-q[0])*DT<=16 and 1.5<=(q[7][1]+q[7][2])-(c+A)<=6 and q[1]>=max(6,s_-8) for q in cand):continue
        good.append((t,s_,b_,r,e,(c,A,tau,s,drop),jj))
    out=[];used=[]
    for g in sorted(good,key=lambda g:-g[6]):                  # two starts within 4 s: keep the clearer one
        if any(abs(g[0]-u)*DT<4 for u in used):continue
        used.append(g[0]);out.append(g[:6])
    return out,T,E,Fk,N
def onset(x,t0,cv):
    """start of the call: the sound is turned by the fitted curve so that the call stands still, then its strength is followed at 1 Hz"""
    c,A,tau=cv;i0=int((t0-4)*FS);i1=int((t0+9)*FS)
    if i0<0 or i1>len(x):return t0,0
    u=np.arange(i0,i1)/FS-t0;f=c+A*np.exp(-np.maximum(u,-1.5)/tau)
    z=np.abs(np.convolve(x[i0:i1]*np.exp(-2j*np.pi*np.cumsum(f)/FS),firwin(201,1.0,fs=FS),'same'))
    ref=np.median(z[(u>1)&(u<7)]);up=z>=0.5*ref
    i=int(np.searchsorted(u,1.0))
    while i>0 and up[i]:i-=1                                  # walk back from 1 s inside the call to where it falls under half
    return (t0+u[i],1) if u[i]>-3 and up[int(np.searchsorted(u,1.0))] else (t0,0)
def chirp(x,a,n,near,wide,rates=np.arange(-3.0,0.61,0.2)):
    """frequency in the middle of x[a:a+n] and rate: greatest coherent sum over free pitch (continuous, within `wide` Hz of the ridge) and rate"""
    s=x[a:a+n]*np.hanning(n);t=(np.arange(n)-(n-1)/2)/FS;f=np.arange(4096)*FS/8192;k=np.abs(f-near)<wide;f=f[k];best=(-1,0,0)
    for r in rates:
        X=np.abs(np.fft.fft(s*np.exp(-1j*np.pi*r*t**2),8192))[:4096][k];j=int(np.argmax(X))
        if X[j]>best[0]:
            q=0
            if 0<j<len(X)-1:
                d=X[j-1]-2*X[j]+X[j+1];q=0.5*(X[j-1]-X[j+1])/d if d<0 else 0
            best=(X[j],f[j]+q*FS/8192,r)
    return best[1],best[2]
FIELDS=['file','start_s','score','before_db','fit_start_hz','chirp_hz','chirp_rate','hz_3s','hz_5s','hz_8s','fall_hz','tau_s','rms_hz','level_db','onset_ok','mid_hz','mid_rate','noise_db']
def measure(x,d,T,N):
    t,S,R,r,e,(c,A,tau,s,drop)=d;t0=T[t];on,ok=onset(x,t0,(c,A,tau));on=min(max(on,t0-1.5),t0+1.5);g=lambda u:c+A*np.exp(-(on+u-t0)/tau)
    n=int(2*FS);a=int(round(on*FS));f0,rate=chirp(x,a,n,g(1),1.5) if 0<=a and a+n<len(x) else (np.nan,np.nan)
    b=int(round((on+3)*FS));mid=chirp(x,b,5*FS,g(5.5),1.0,np.arange(-0.9,0.31,0.05)) if b+5*FS<len(x) else (np.nan,np.nan)   # 3 to 8 s after the start
    return [on,S,R,g(0),f0,rate,g(3),g(5),g(8),drop,tau,s,float(np.median(e)),ok]+list(mid)+[N[t]]
def run(f,cut=CUT,rev=False,x=None):
    if x is None:x=np.load(f)['x'].astype(np.float64)
    if rev:x=x[::-1].copy()
    if x.std()==0:return []
    d,T,E,Fk,N=find(x,cut)
    return sorted([[os.path.basename(f)[:-4]]+[round(float(v),3) for v in measure(x,q,T,N)] for q in d],key=lambda q:q[1])
if __name__=='__main__':
    ind,out=sys.argv[1:3];rev='--reverse' in sys.argv
    fs=sorted(f for f in glob.glob(ind+'/*.npz') if 'tmp' not in f);sh=next((a[8:] for a in sys.argv if a.startswith('--shard=')),None)
    if sh:i,n=map(int,sh.split('/'));fs=fs[i::n]
    w=csv.writer(open(out,'w'));w.writerow(FIELDS)
    for f in fs:w.writerows(run(f,CUT,rev))
