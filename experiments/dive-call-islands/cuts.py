"""The call in public Watkins cuts (S63W): five like clicks at its timing, alone in one of four bands. Needs NumPy, SciPy, SoundFile.
python3 cuts.py FILE.flac ...     controls: all other orders of the same four gaps. 0132, 1023 and 1032 swap near-equal gaps and are the same shape."""
import numpy as np,soundfile as sf,sys,os,glob,json,itertools
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d
from multiprocessing import Pool
M=np.array([.0933,.0901,.0732,.0679]);L=.149   # keeps 75% of the modern calls (close.py)
P=[p for p in itertools.permutations(range(4))];BANDS=((2000,5000),(3500,8000),(5000,9000),(8000,15000))
def det(x,sr,lo,hi,k=8):
    e=uniform_filter1d(np.abs(sosfiltfilt(butter(4,[lo,hi],'band',fs=sr,output='sos'),x)),max(1,int(.0015*sr)));w=int(2*sr);b=int(.012*sr);T=[];A=[]
    for a in range(0,len(e),w):
        z=e[a:a+w]
        if len(z)<100:continue
        m=np.median(z);i=np.flatnonzero((z[1:-1]>m+k*np.median(np.abs(z-m)))&(z[1:-1]>=z[:-2])&(z[1:-1]>z[2:]))+1;free=np.ones(len(z),bool)
        for j in i[np.argsort(-z[i])]:
            if free[j]:T.append(j+a);A.append(z[j]/max(m,1e-12));free[max(0,j-b):j+b]=False
    o=np.argsort(T);return np.array(T)[o]/sr,np.array(A)[o]
def find(t,l,Q):
    o=[]
    for i in range(len(t)):
        q=[i]
        for g in Q:
            lo,hi=np.searchsorted(t,[t[q[-1]]+g*np.exp(-L),t[q[-1]]+g*np.exp(L)]);c=[a for a in range(lo,hi) if l[i]/2<l[a]<l[i]*2]
            if not c:break
            q.append(min(c,key=lambda a:abs(np.log((t[a]-t[q[-1]])/g))))
        if len(q)<5:continue
        m=l[q].mean();v=l>m/2;v[q]=False;s=(t>t[i]-.13)&(t<t[q[-1]]+.13)&v
        if not s.any():o.append((round(float(t[i]),3),*(np.diff(t[q])*1000).round(1).tolist(),round(float(m),1)))   # alone in its band
    return o
def one(f):
    try:
        x,sr=sf.read(f,always_2d=True);x=x[:,0]
    except Exception as e:return os.path.basename(f),0,{},str(e)
    n=os.path.basename(f)[:-5]
    if len(x)<.5*sr or sr<10500:return n,len(x)/sr,{},''
    out={}
    for lo,hi in BANDS:
        if hi>.48*sr:continue
        t,l=det(x-x.mean(),sr,lo,hi)
        out[f'{lo}']=[find(t,l,M[list(p)]) for p in P] if len(t)>4 else [[] for _ in P]
    return n,len(x)/sr,out,''
if __name__=='__main__':
    F=sorted(sys.argv[1:],key=lambda f:-os.path.getsize(f))
    with Pool(8) as p:r=list(p.imap_unordered(one,F))
    print(len(F),'files',round(sum(a[1] for a in r)/60,1),'minutes; unreadable',[a[0] for a in r if a[3]][:5]);c=np.zeros(24,int);H=[]
    for n,d,o,_ in sorted(r):
        for b,v in o.items():
            c+=[len(z) for z in v]
            for h in v[0]:H.append((n,b,*h))
    print('modern order',c[0],'| other 23 orders mean',round(c[1:].mean(),2),'highest',c[1:].max(),'| mirror',c[P.index((3,2,1,0))]);print('all orders',dict(zip([''.join(map(str,p)) for p in P],c.tolist())))
    for h in H:print(*h)
