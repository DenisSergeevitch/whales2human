"""Direction and size of clicking animals on NOAA's towed line of six microphones (Hawaii 2017). python -P dirs.py cut HALF
Direction: a click on the rear group is looked for on the front group, 36 m ahead, where its direction across the rear group says it must be. Tracks: clicks from one direction.
Size: the loudness curve after the click, averaged over up to 10 clicks of one track, as in the locked echo rule (three/ECHO_RULE.md), here 5 to 20 kHz."""
import sys,json,pickle; from pathlib import Path; H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path[:0]=[str(H)]
import numpy as np, soundfile as sf; from scipy import signal; from scipy.ndimage import gaussian_filter1d as smooth, convolve1d; import xl
SR=48000; C=1500.; BP=signal.butter(4,[3000,20000],"band",fs=SR,output="sos"); EP=signal.butter(4,[5000,20000],"band",fs=SR,output="sos"); STEP=2; F=SR//STEP; D=np.arange(int(.019*F)+1)/F*1000
def geometry():
    W=xl.read(R/'cache/array/det.xlsx'); import datetime as dt; T=lambda v:dt.datetime(1899,12,30)+dt.timedelta(days=float(v)); return {c:[(T(r['ArrayStart_UTC']),T(r['ArrayEnd_UTC']),np.array([-float(r[f'hp{i}_dist']) for i in range(1,7)])) for r in W[c+'_Array'] if r.get('ArrayStart_UTC') and r['hp4_dist']!='NA'] for c in ('1705','1706')}
def place(G,r):
    import datetime as dt; t=dt.datetime.fromisoformat(r['utc']); return next((p for a,b,p in G[r['cruise']] if a<=t<=b),None)
def load(f):
    x,sr=sf.read(R/f,dtype='float32',always_2d=True); g=np.gcd(sr,SR); return (x if sr==SR else signal.resample_poly(x,SR//g,sr//g,axis=0)).T
def ncc(ref,y):
    e=np.cumsum(np.r_[0.,y.astype(float)**2]); r=np.correlate(y,ref,'valid')/np.sqrt((e[len(ref):]-e[:-len(ref)])*float(ref@ref)+1e-12); k=int(r.argmax()); b=r[k-1]-2*r[k]+r[k+1] if 0<k<len(r)-1 else 0; return (k+(.5*(r[k-1]-r[k+1])/b if b<0 else 0)),float(r[k])
def clicks(x,p):
    """time s, level dB, direction u (1 = ahead along the line, -1 = behind), likeness of front to rear"""
    y=signal.sosfiltfilt(BP,x,axis=1).astype(np.float32); O=[]; e=smooth(y[4]**2,SR*1.5e-4); n=np.interp(np.arange(len(e)),(np.arange(len(e)//SR*2)+.5)*SR/2,[np.median(e[i*SR//2:(i+1)*SR//2]) for i in range(len(e)//SR*2)])+1e-15
    k=signal.find_peaks(e/n,height=10**.9,distance=int(.012*SR))[0]; w=40; k=k[(k>3000)&(k<len(e)-3000)]; k=k[np.sort(np.argsort(-e[k]/n[k])[:1500])]
    for i in k:
        ref=y[4,i-w:i+w]; u=[]
        for j in (3,5):
            m=int(abs(p[j]-p[4])/C*SR*1.1)+3; a,r=ncc(ref,y[j,i-w-m:i+w+m]); u.append(((a-m)/SR*C/(p[j]-p[4]),r))
        if min(r for _,r in u)<.6 or abs(u[0][0]-u[1][0])>.12: continue
        u0=np.mean([a for a,_ in u]); L=(p[1]-p[4])/C; c=int(round(u0*L*SR)); m=int(.0015*SR); f=[]
        for j in (1,2):
            c=int(round(u0*(p[j]-p[4])/C*SR)); s=y[j,i-w+c-m:i+w+c+m]
            if len(s)<2*w+2*m: break
            a,r=ncc(ref,s); f.append(((a-m+c)/SR*C/(p[j]-p[4]),r,i+c+int(round(a-m))))
        if len(f)<2 or max(f[0][1],f[1][1])<.5 or abs(f[0][0]-f[1][0])>.006: continue
        O.append((i/SR,10*np.log10(e[i]/n[i]),(f[0][0]+f[1][0])/2,max(f[0][1],f[1][1]),i,f[0][2]))
    return np.array(O).reshape(-1,6),y
def tracks(c):
    """clicks from one direction: each joins the open track nearest in direction, within .008, last heard at most 4 s ago"""
    T=[]
    for i,(t,_,u,*_) in enumerate(c):
        q=[z for z in T if t-c[z[-1],0]<=4 and abs(np.median(c[z[-5:],2])-u)<=.008]
        if q: min(q,key=lambda z:abs(np.median(c[z[-5:],2])-u)).append(i)
        else: T.append([i])
    return [z for z in T if len(z)>=6]
def curve(b,k):
    """loudness after the click in dB against its loudest moment, 0 to 19 ms"""
    s=b[k-int(.004*SR):k+int(.0215*SR)]
    if len(s)<int(.0255*SR): return None
    q=smooth(np.abs(signal.hilbert(s))**2,SR*1e-4/2.355)[::STEP]; z=int(.004*F); m=int(.0015*F); j=z-m+int(np.argmax(q[z-m:z+m])); n=len(D); v=10*np.log10(q+1e-6*q[j]); v=v[j:j+n]; return np.pad(v,(0,n-len(v)),mode='edge')-10*np.log10(q[j])
_k=np.arange(-int(.8e-3*F),int(.8e-3*F)+1); _h=np.where(np.abs(_k)>=int(.5e-3*F),1.,0); _h/=_h.sum()
def bump(A): Q=A-convolve1d(A,_h,axis=1,mode='nearest'); return Q.mean(0)/(Q.std(0,ddof=1)/np.sqrt(len(Q))+.5)
def job(r):
    from threadpoolctl import threadpool_limits
    with threadpool_limits(1):
        p=place(job.G,r)
        if p is None: return dict(r,error='one group of microphones only')
        x=load(r['file'])
        if len(x)<6: return dict(r,error='channels')
        c,_=clicks(x,p); b=signal.sosfiltfilt(EP,x,axis=1); T=[]
        for z in tracks(c):
            A=[(curve(b[4],int(c[i,4])),curve(b[1],int(c[i,5]))) for i in z]; ok=[a is not None and f is not None for a,f in A]; T.append(dict(c=c[[i for i,o in zip(z,ok) if o]].astype(np.float32),rear=np.array([a for (a,_),o in zip(A,ok) if o],np.float32),front=np.array([f for (_,f),o in zip(A,ok) if o],np.float32)))
        return dict(r,n=len(c),single=[c[:,:4].astype(np.float32)],T=[t for t in T if len(t['c'])>=6])
def init(): job.G=geometry()
if __name__=='__main__':
    from multiprocessing import Pool; half=sys.argv[2]; assert half!='closed' or (H/'RULE.sha256').exists(),'lock the rule first'; J=[r for r in json.load(open(H/'split.json')) if r['half']==half]
    with Pool(2,init) as q: O=q.map(job,J,chunksize=2)
    pickle.dump(O,open(R/f'cache/array/{half}.pkl','wb')); print(len(O),'minutes; errors',[r['key'] for r in O if 'error' in r]); import collections; K=collections.defaultdict(list); [K[r['kind']].append(r) for r in O if 'T' in r]
    for k,v in K.items(): print(k,len(v),'min, clicks with a direction per min',np.median([r['n'] for r in v]),'tracks',sum(len(r['T']) for r in v))
