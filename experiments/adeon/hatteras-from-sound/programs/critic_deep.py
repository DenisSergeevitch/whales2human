"""critic: from the sound itself (own click finder, own delays, own array fit) to bearings; then: do clicks stand on the tracks of the page and of ours? And the noise of 3 October."""
import numpy as np,pandas as pd,soundfile as sf,sys
from scipy.signal import butter,sosfiltfilt,find_peaks
D='$ROOT/leads/2969/'; fs=8000; PR=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
wrap=lambda a:(np.asarray(a,float)+180)%360-180
def sound(r): X=[sf.read(D+f'data/snd/{r}.{c}.flac',dtype='float64')[0] for c in (1,2,3,4)]; n=min(map(len,X)); return np.stack([x[:n] for x in X],1)
def gcc(seg,up=16):
    n=256; F=np.fft.rfft(seg,n,axis=1); o=[]
    for a,b in PR:
        c=np.fft.irfft(F[:,:,a]*np.conj(F[:,:,b]),n*up,axis=1); c=np.concatenate([c[:,-80:],c[:,:81]],1); i=np.clip(c.argmax(1),1,159); q=np.arange(len(c)); l,m,h=c[q,i-1],c[q,i],c[q,i+1]; o.append((i-80+.5*(l-h)/(l-2*m+h+1e-30))/(fs*up))
    return np.array(o).T
A=np.array([[1,-1,0,0],[1,0,-1,0],[1,0,0,-1],[0,1,-1,0],[0,1,0,-1],[0,0,1,-1]],float)
def clicks(x):
    y=sosfiltfilt(butter(4,(1400,3700),'band',fs=fs,output='sos'),x,axis=0); e=np.convolve((y**2).sum(1),np.ones(8)/8,'same'); m=len(e)//4000; med=np.median(e[:m*4000].reshape(m,-1),1); base=np.interp(np.arange(len(e)),np.arange(m)*4000+2000,med); s=e/base
    p,_=find_peaks(s,height=15,distance=80); p=p[(p>40)&(p<len(e)-40)]; d=gcc(y[p[:,None]+np.arange(-32,32)]*np.hanning(64)[None,:,None]); tau=d@np.linalg.pinv(A).T; ok=np.sqrt(((d-tau@A.T)**2).mean(1))<30e-6
    return p[ok]/fs,(tau[:,[0,1,3]]-tau[:,[2]])[ok]
def quad(D3):
    Q=np.c_[D3**2,2*D3[:,0]*D3[:,1],2*D3[:,0]*D3[:,2],2*D3[:,1]*D3[:,2]]*9e6; p=np.array([1.,1,1,0,0,0])
    for k in range(25): r=Q@p-1; w=1/(1+(r/.1)**2); G=(Q*w[:,None]).T@Q+3*np.eye(6)*len(Q)*1e-4; p=np.linalg.solve(G,(Q*w[:,None]).sum(0)+3e-4*len(Q)*np.array([1.,1,1,0,0,0]))
    S=np.array([[p[0],p[3],p[4]],[p[3],p[1],p[5]],[p[4],p[5],p[2]]]); w,V=np.linalg.eigh(S); return V@np.diag(np.sqrt(np.abs(w)))@V.T*3000
def bearings(C):
    M=quad(np.concatenate([d[np.random.default_rng(0).permutation(len(d))[:3000]] for _,d in C.values()])); U={}
    allu=[]
    for r,(t,d) in C.items(): u=-d@M; n=np.linalg.norm(u,axis=1); g=np.abs(n-1)<.15; U[r]=(t[g],u[g]/n[g,None]); allu.append(U[r][1][:3000])
    a=np.concatenate(allu); w=np.ones(len(a)); up=np.array([1.,0,0])
    for _ in range(60): z=np.linalg.eigh((a*w[:,None]).T@a)[1][:,0]; w=1/(1+((a@z)/.12)**2)
    z=z*np.sign(z@up); x=np.array([0,1.,0]); x-=z*(x@z); x/=np.linalg.norm(x); y=np.cross(z,x); return {r:(t,np.degrees(np.arctan2(u@y,u@x)),np.degrees(np.arcsin(np.clip(u@z,-1,1)))) for r,(t,u) in U.items()}
if __name__=='__main__':
    recs=sys.argv[1:]; C={r:clicks(sound(r)) for r in recs}; B=bearings(C); H=pd.read_csv(D+'data/theirs/far-first-test.csv.gz'); H=H[H.tilt==0]
    for n,f in (('planned','out/first/h-tracks.csv.gz'),('page',None)):
        T=pd.read_csv(D+f) if f else H; T=T[T.recording.isin(recs)]
        best=max(((sum((np.abs(wrap(B[r][1][(B[r][0]>=s-15)&(B[r][0]<s+15)]-m*b-rot))<2).sum() for r,s,b in T[['recording','second','bearing']].values[::4]),m,rot) for m in (1,-1) for rot in range(-180,180,2)))
        _,m,rot=best; fine=[]
        for r,s,b in T[['recording','second','bearing']].values: e=wrap(B[r][1][np.abs(B[r][0]-s)<=30]-m*b-rot); fine.append(np.median(e[np.abs(e)<4]) if (np.abs(e)<4).sum()>5 else np.nan)
        rot+=np.nanmedian(fine); print('==',n,'mirror',m,'turn %.1f'%rot)
        for (r,w),g in T.groupby(['recording','whale']):
            g=g.sort_values('second'); L=[]
            for s,b in g[['second','bearing']].values:
                k=np.abs(B[r][0]-s)<=30; e=wrap(B[r][1][k]-m*b-rot); on=np.abs(e)<=3; bg=(np.abs(np.abs(e)-14)<=3).sum()/2; q=np.sort(B[r][0][k][on]); q=q[np.r_[True,np.diff(q)>.12]] if len(q) else q; i=np.diff(q); st=int(((i[1:]>.35)&(i[1:]<2)&(i[:-1]>.35)&(i[:-1]<2)&(np.abs(np.diff(i))<.2*i[1:])).sum()) if len(i)>1 else 0; L.append((on.sum(),bg,np.median(e[on]) if on.any() else np.nan,st))
            L=np.array(L,float); x=g.second.values; y=np.degrees(np.unwrap(np.radians(wrap(m*g.bearing.values+rot+np.nan_to_num(L[:,2]))))); print(f'{r} w{w} {x[0]}-{x[-1]}s bearing {wrap(y.mean()):+.0f}: clicks/min on it {np.median(L[:,0]):.0f}, 11-17 deg beside {np.median(L[:,1]):.0f}, offset {np.nanmedian(L[:,2]):+.1f}; consecutive steady {np.median(L[:,3]):.0f}; drift table {m*np.polyfit(x/60,np.degrees(np.unwrap(np.radians(g.bearing))),1)[0]:+.2f} mine {np.polyfit(x/60,y,1)[0]:+.2f}')
