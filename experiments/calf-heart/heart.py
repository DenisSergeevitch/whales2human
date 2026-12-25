"""Does the body of a whale that hangs still under water jolt at a steady beat? One tag at a time.
usage: heart.py FOLDER TAG [--everywhere]   FOLDER holds the .npz files written by stream.py; --everywhere drops the depth rule (controls only)"""
import sys,glob,json; import numpy as np,scipy.signal as sg
from math import gcd
FS=200; E=20                       # samples a second: movement, envelope
BAND=(3.,12.); WIN=30; STEP=30     # Hz; s; s (windows do not overlap)
DEEP=12; BASE=20                   # counts below the running surface level; minutes over which that level is taken
STILL=1.2                          # log units above the quietest 2% of the submerged time
LO,HI=.8,5.; HEART=(1.3,4.); TALL=.30; NSH=999
def load(f):
    z=np.load(f); x=z['x'].view('u2').reshape(-1,10,8); t=z['t'][:,0]; n=10*len(x); r=n/(np.median(np.diff(t))*len(t)); R=min((200,250,625),key=lambda v:abs(v-r)); assert abs(r/R-1)<.01,(f,r)
    a=x[:,:,2:5].reshape(-1,3).astype(float)-32768; p=x[:,:,0].reshape(-1).astype(float); s=np.linalg.norm(a,axis=1); m=np.median(s)
    bad=np.convolve((abs(s/m-1)>.6)|(abs(p-np.median(p))>4000),np.ones(5),'same')>0; i=np.arange(n)
    for c in range(3): a[bad,c]=np.interp(i[bad],i[~bad],a[~bad,c])
    p=np.interp(i,i[~bad],p[~bad]); a/=m
    if R!=FS: q=gcd(FS,R); a=sg.resample_poly(a,FS//q,R//q,axis=0,padtype='line'); p=sg.resample_poly(p,FS//q,R//q,padtype='line')
    return a,p,R
def envelope(a):
    y=sg.sosfiltfilt(sg.butter(3,BAND,'band',fs=FS,output='sos'),a,axis=0); q=FS//E; n=len(y)//q*q; e=np.log((y[:n]**2).sum(1).reshape(-1,q).mean(1)+1e-12); return sg.sosfiltfilt(sg.butter(2,2.5,fs=E,output='sos'),e)
def depth(p,n):
    P=sg.sosfiltfilt(sg.butter(2,.5,fs=FS,output='sos'),p)[::FS//E][:n]; s=P[::E]; h=BASE*30; b=np.array([np.quantile(s[max(0,i-h):i+h],.05) for i in range(0,len(s),30)]); return P-np.interp(np.arange(len(P))/E,np.arange(len(b))*30,b)
def likeness(w,mx=HI+.5):
    w=sg.detrend(w); n=len(w); f=np.fft.rfft(w,2*n); c=np.fft.irfft(abs(f)**2)[:int(mx*E)+2]; return c/np.arange(n,n-len(c),-1)/(c[0]/n)
def beat(w):
    """height and lag of the first peak that reaches 70% of the tallest one between LO and HI seconds"""
    c=likeness(np.clip(w,*np.quantile(w,[.02,.95]))); i=np.arange(int(LO*E),int(HI*E)); k=i[(c[i]>=c[i-1])&(c[i]>c[i+1])]
    if not len(k) or c[k].max()<=0: return 0.,np.nan
    j=k[c[k]>=.7*c[k].max()][0]; d=(c[j-1]-c[j+1])/(2*(c[j-1]-2*c[j]+c[j+1])-1e-12); return float(c[j]),float((j+d)/E)
def deal(w,rng):
    i=0; P=[]
    while i<len(w): n=int(rng.uniform(1,3)*E); P.append(w[i:i+n]); i+=n
    return np.concatenate([P[k] for k in rng.permutation(len(P))])
is_heart=lambda h,l: h>=TALL and HEART[0]<=l<=HEART[1]
def run(folder,tag,everywhere=False):
    F=sorted(glob.glob(folder+'/'+tag+'*.npz')); D=[]; rng=np.random.default_rng(20261226)
    for f in F: a,p,R=load(f); e=envelope(a); d=depth(p,len(e)); D.append((f.split('/')[-1][:-4],e,d,R))
    sm=lambda e:np.convolve(e,np.ones(5*E)/(5*E),'same'); under=np.concatenate([sm(e)[(d>DEEP)|everywhere] for _,e,d,_ in D])
    if len(under)<600*E*.5: return dict(tag=tag,windows=0,submerged_min=len(under)/E/60)
    floor=np.quantile(under,.02); W=[]
    for name,e,d,R in D:
        ok=((d>DEEP)|everywhere)&(sm(e)<floor+STILL); i=0; n=WIN*E
        while i+n<=len(ok):
            z=np.flatnonzero(~ok[i:i+n])
            if len(z): i+=z[-1]+1; continue
            W.append((name,i/E,e[i:i+n],float(d[i:i+n].mean()))); i+=STEP*E
    B=[(n,s,*beat(w),d) for n,s,w,d in W]; H=[b for b in B if is_heart(b[2],b[3])]; obs=len(H)
    sh=np.array([sum(is_heart(*beat(deal(w,rng))) for _,_,w,_ in W) for _ in range(NSH)]) if W else np.array([0]); per=np.array([b[3] for b in H]); q=np.quantile(per,[.25,.5,.75]) if obs else [np.nan]*3
    return dict(tag=tag,files=len(F),rate=[x[3] for x in D],submerged_min=round(len(under)/E/60,1),floor=round(float(floor),2),windows=len(W),beating=obs,dealt_mean=round(float(sh.mean()),2),dealt_max=int(sh.max()),p=float((1+(sh>=obs).sum())/(1+NSH)),period=[round(float(v),2) for v in q],per_minute=round(60/float(q[1]),1),spread=round(float((q[2]-q[0])/q[1]),3),W=[(b[0],round(b[1],1),round(b[2],3),round(b[3],3) if b[3]==b[3] else None,round(b[4],1)) for b in B])
if __name__=='__main__':
    r=run(sys.argv[1],sys.argv[2],'--everywhere' in sys.argv); json.dump(r,open('out_'+sys.argv[2]+('_all' if '--everywhere' in sys.argv else '')+'.json','w')); r.pop('W',None); print(r)
