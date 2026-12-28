import sys,os,ctypes,json,re,glob;from pathlib import Path
import numpy as np,pandas as pd,soundfile as sf;from scipy import signal
H=Path(__file__).resolve().parent;R=H.parent.parent;L=ctypes.CDLL(str(H/'libpeaks.dylib'));L.peaks.restype=L.match.restype=ctypes.c_long;V=ctypes.c_void_p;I=ctypes.c_int;F=ctypes.c_float;N=ctypes.c_long
L.peaks.argtypes=[V,N,V,I,I,F,N,V,V];L.match.argtypes=[V,V,N,V,I,I,F,F,F,F,I,I,N,V,V];FR=.0005
def peaks(x,sr,thr=9.):
    hop=round(sr*FR);s=signal.butter(4,[2000,min(20000,.45*sr)],'band',fs=sr,output='sos');s=np.ascontiguousarray(np.delete(s,3,1));x=np.ascontiguousarray(x,np.float32);c=len(x)//hop//8+10;T=np.empty(c,np.int32);D=np.empty(c,np.float32);n=L.peaks(x.ctypes.data,len(x),s.ctypes.data,len(s),hop,thr,c,T.ctypes.data,D.ctypes.data);return T[:n].copy(),D[:n].copy()
def match(T,D,tm,tol=.008,thr=12.,spread=12.,under=4.,quiet=.2,echo=.012):
    k=D>=min(thr,9);T=T[k];D=D[k];tm=np.ascontiguousarray(np.asarray(tm)/1000/FR,np.float32);nc=tm.shape[1]+1;cap=200000;O=np.empty((cap,nc),np.int32);Q=np.empty((cap,3),np.float32);T=np.ascontiguousarray(T);D=np.ascontiguousarray(D);n=L.match(T.ctypes.data,D.ctypes.data,len(T),tm.ctypes.data,len(tm),nc,tol/FR,spread,under,thr,round(quiet/FR),round(echo/FR),cap,O.ctypes.data,Q.ctypes.data);O=O[:n]*FR;Q=Q[:n].copy();j=Q[:,1]>=thr;O=O[j];Q=Q[j]
    # one hit per moment: best level
    keep=[];occ=np.zeros(int(O.max()/.05)+3 if len(O) else 1,bool)
    for i in np.argsort(-Q[:,1]):
        a,b=int(O[i,0]/.05),int(O[i,-1]/.05)+1
        if not occ[a:b+1].any():keep.append(i);occ[a:b+1]=True
    keep=sorted(keep,key=lambda i:O[i,0]);return O[keep],Q[keep]
def templates():
    p=H/'templates.json'
    if not p.exists():
        os.chdir(H.parent/'deep-fives');sys.path[:0]=[str(H.parent/'deep-fives'),str(H.parent/'sound-adds')];from calib import tagdata,rule
        d,_=tagdata();o=[]
        for _,r in d.iterrows():
            g=[1000*float(r[f'ICI{k}']) for k in range(1,int(r.nClicks))]
            if rule(g) and r.vertical_ms>.2:o.append(dict(gaps=g,whale=r.whale,tag=str(r.tag),depth=float(r.depth_m)))
        json.dump(o,open(p,'w'))
    return json.load(open(p))
def sets(T=None):
    g=np.array([t['gaps'] for t in (T or templates())]);m=g.mean(1,keepdims=True);return dict(five=g,uneven1=g*[1.35,.65,1.35,.65],uneven2=g*[.65,1.35,.65,1.35],uneven3=g*[.65,.65,1.35,1.35],uneven4=g*[1.35,1.35,.65,.65],four=g[:,:3],six=np.c_[g,g[:,3]*1.0])
