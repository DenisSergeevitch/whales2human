"""array shape and vertical for one recorder from click files. usage: calib.py outdir dep H"""
import sys,glob,json; sys.path.insert(0,__file__.rsplit('/',1)[0])
import numpy as np,track
def vertical(sets,S,H,up0=(1.,0,0)):
    """axis at right angles to the cross products of click and surface echo. sets: list of (t,d). Coarse axis first from the mast, then robust least squares"""
    up=np.array(up0,float); up/=np.linalg.norm(up); hist=[]
    for tol in (14.,10.,7.,5.,5.,5.):
        M=np.zeros((3,3)); n=0; N=[]
        for t,d in sets:
            u,nn=track.direc(d,S); g=np.abs(nn-1)<.15; t1,u1=t[g],u[g]
            if len(t1)<100: continue
            W,(az,el,sel)=track.whales(t1,u1,up,H,tolaz=tol,tolel=tol)
            for w in W:
                a=np.median(u1[w['i']],0); b=np.median(u1[w['j']],0); x=np.cross(a/np.linalg.norm(a),b/np.linalg.norm(b)); s=np.linalg.norm(x)
                if s>.12: N.append(x/s*min(1,len(w['i'])/100)**.5)   # every track one plane
        if len(N)<3: return None,len(N),hist
        N=np.array(N); w=np.ones(len(N))
        for _ in range(20):
            e,V=np.linalg.eigh((N*w[:,None]).T@N); z=V[:,0]; z*=np.sign(z@up); r=np.degrees(np.arcsin(np.clip(np.abs(N@z)/np.linalg.norm(N,axis=1),0,1))); w=1/(1+(r/3)**2)
        up=z; hist.append((len(N),float(np.median(r)),float(np.degrees(np.arccos(np.clip(z[0],-1,1))))))
    return up,len(N),hist
def load(out,dep):
    L=[]
    for f in sorted(glob.glob(f'{out}/{dep}-*.npz')):
        z=np.load(f); L.append((f.split('-')[-1][:-4],z))
    return L
def shape(L,cmin=.6,smin=15,maxper=3000,seed=1):
    rng=np.random.default_rng(seed); D=[]
    for _,z in L:
        g=np.where((z['res']<25e-6)&(z['cor']>cmin)&(z['snr']>smin))[0]
        if len(g)>maxper: g=rng.choice(g,maxper,replace=False)
        D.append(z['d'][g])
    D=np.concatenate(D); S,sh=track.sym_fit(D,track.S0); return S,sh,len(D)
if __name__=='__main__':
    out,dep,H=sys.argv[1],sys.argv[2],float(sys.argv[3]); L=load(out,dep); S,sh,n=shape(L)
    print(dep,'clicks',n,'on ellipsoid',round(sh,3),'root*0.5m/1500',np.round(track.root(S)*.5/1500*1e0,3).tolist() if 0 else np.round(track.root(S)/3000,3).tolist())
    sets=[(z['t'][z['res']<25e-6],z['d'][z['res']<25e-6]) for _,z in L]; up,k,h=vertical(sets,S,H); print('vertical',None if up is None else np.round(up,3),k,h)
    json.dump(dict(S=S.tolist(),up=None if up is None else up.tolist(),share=float(sh),n=n,tracks=k,hist=h),open(f'{out}/{dep}-calib.json','w'))
