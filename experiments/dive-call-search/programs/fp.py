"""FastScan print of rhythm and sound: 32 bands x 32 steps, Haar, strongest signs, 2,048 bits."""
from lib import *
G=ctypes.CDLL(str(H/'libfp.dylib'));B=np.geomspace(2000,16000,33);HOP=.0025;ptr=lambda a:a.ctypes.data_as(V) if a is not None else None
for n in('prints','coef','images','scan'):getattr(G,n).restype=None
def prints(img,keep=200,sc=None):
    img=np.ascontiguousarray(img,np.float32);n=len(img);o=np.zeros((n,32),np.uint64);p=np.zeros((n,32),np.float32);G.prints(ptr(img),N(n),ptr(sc[0]) if sc else None,ptr(sc[1]) if sc else None,I(keep),ptr(o),ptr(p));return o,p
def coef(img):img=np.ascontiguousarray(img,np.float32);o=np.zeros((len(img),1024),np.float32);G.coef(ptr(img),N(len(img)),ptr(o));return o
def levels(x,sr):
    """dB over the background, 32 bands, every 2.5 ms (5 ms window); background = median of each band over 10 s"""
    hop=round(sr*HOP);w=2*hop;nf=max(256,1<<int(np.ceil(np.log2(sr*.0055))));F=(len(x)-w)//hop+1;win=np.hanning(w).astype(np.float32);f=np.fft.rfftfreq(nf,1/sr);M=np.zeros((len(f),32),np.float32)
    for b in range(32):
        k=(f>=B[b])&(f<B[b+1])
        if not k.any():k=np.arange(len(f))==np.abs(f-np.sqrt(B[b]*B[b+1])).argmin()
        M[k,b]=1/k.sum()
    from scipy.fft import rfft;E=np.empty((F,32),np.float32);v=np.lib.stride_tricks.sliding_window_view(x,w)[::hop]
    q=max(500,min(20000,5000000//nf))
    for a in range(0,F,q):z=rfft(v[a:a+q]*win,nf,axis=1);E[a:a+q]=10*np.log10((z.real**2+z.imag**2)@M+1e-14)
    n=4000
    for a in range(0,F,n):
        s=slice(a if F-a>=n//2 or a==0 else F-n,a+n);E[a:a+n]-=np.median(E[max(0,min(a,F-n)):max(0,min(a,F-n))+n:5],0)
    return E
def draw(clicks,spec_db,win):
    """picture from click times (s, first = 0) and a level per band for every click"""
    st=win/32;im=np.zeros((32,32),np.float32)
    for t,s in zip(clicks,spec_db):
        c=int(t/st+1)
        if c<32:v=np.clip((s-spec_db[0].max()+20)/20,0,1);im[:,c]=np.maximum(im[:,c],v)
    return im
def jac(a,b):
    P=lambda u:np.unpackbits(u.view(np.uint8).reshape(len(u),-1),axis=1).astype(np.float32);x,y=P(a),P(b);k=x@y.T;return k/(x.sum(1)[:,None]+y.sum(1)[None]-k)
def scan(E,at,win,ref,keep,sc,T,Q,sets):
    at=np.ascontiguousarray(at,np.int64);n=len(at);each=len(T)//sets;a=np.empty((n,sets),np.float32);b=np.empty((n,sets),np.int32);c=np.empty((n,sets),np.float32);d=np.empty((n,sets),np.int32);E=np.ascontiguousarray(E,np.float32)
    G.scan(ptr(E),N(len(E)),ptr(at),N(n),I(round(win/32/HOP)),I(ref),ptr(sc[0]) if sc else None,ptr(sc[1]) if sc else None,I(keep),ptr(np.ascontiguousarray(T)),ptr(np.ascontiguousarray(Q,np.float32)),I(sets),I(each),ptr(a),ptr(b),ptr(c),ptr(d));return a,b,c,d
def tags():
    """wearers' calls with movement: table, click times, level per band and click"""
    p=H/'tagcalls.pkl'
    if not p.exists():
        os.chdir(H.parent/'sound-adds');sys.path.insert(0,'.');import test as t;d,_=t.load();s=pd.read_csv(t.V+'clickspec.csv');f=np.array([float(c) for c in s.columns[2:]]);x=np.log10(s.iloc[:,2:].to_numpy(float)+1e-30)*10;c=np.sqrt(B[1:]*B[:-1]);L=np.stack([np.interp(c,f,l) for l in x]).astype(np.float32);by={k:g.index.to_numpy() for k,g in s.sort_values(['codanum','clicknum']).groupby('codanum')}
        C=[np.r_[0,np.cumsum([float(r[f'ICI{k}']) for k in range(1,int(r.nClicks))])] for _,r in d.iterrows()];S=[L[by[n]] for n in d.num];d=d[['whale','tag','TsTo','depth_m','vertical_ms','guy_coda_type','nClicks']].copy();import pickle;pickle.dump((d,C,S),open(p,'wb'));os.chdir(H)
    import pickle;return pickle.load(open(p,'rb'))
