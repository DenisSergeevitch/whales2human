"""click files -> array shape, upright, whales by direction, pairs. Rules as in plan.md. usage: chain.py outstem [recording prefix or list file]"""
import sys,os,glob,itertools; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,calib,track,beams
turn=lambda a:(np.asarray(a,float)+180)%360-180
def clicks_of(z,S,snr=0.):
    g=(z['res']<25e-6)&(z['snr']>snr); u,nn=track.direc(z['d'][g],S); return z['t'][g],u,nn
def array(Z):
    """shape from the loud clicks of all recordings of a recorder, upright = normal of the plane in which most clicks arrive"""
    S,sh,n=calib.shape([(0,z) for z in Z]); U=[]
    for z in Z: _,u,nn=clicks_of(z,S,15.); u=u[np.abs(nn-1)<.1]; U.append(u[np.random.default_rng(0).permutation(len(u))[:2000]])
    U=np.concatenate(U); up=beams.ring(U); return S,up,dict(share=float(sh),loud=n,arms=(150000/np.sqrt(np.diag(S))).round(1).tolist(),lean=float(np.degrees(np.arccos(up[0]))),U=U)
def tilt(up,deg,way):
    """the upright moved by deg degrees towards way (0-360)"""
    F=track.frame(up); a=np.radians(way); h=np.cos(a)*F[0]+np.sin(a)*F[1]; r=np.radians(deg); return np.cos(r)*up+np.sin(r)*h
def whales(z,S,up,need=10,width=6.):
    """table of windows (whale, second, bearing, n) and the click times and bearings within 3 degrees of each track"""
    t,u,nn=clicks_of(z,S); k=np.abs(nn-1)<.15; t,u=t[k],u[k]; az,el=track.angles(u,up); R=[];C={}
    if len(t)<10: return R,C
    for w,q in enumerate(beams.whales(t,az,el,u,float(z['dur']),width=width,need=need)):
        R+=[(w,int(c),float(b),n) for c,b,n in q]; s=np.array([c for c,_,_ in q],float); b=np.degrees(np.unwrap(np.radians([b for _,b,_ in q]))); m=(t>=s[0]-30)&(t<=s[-1]+30); m[m]=np.abs(turn(az[m]-np.interp(t[m],s,b)))<=3; C[w]=np.c_[t[m],az[m],el[m]]
    return R,C
def drift(s,b):
    """slope in degrees a minute, its error (variance doubled, since windows share half their clicks; scatter at least 0.05 degrees), mean bearing, rests"""
    y=np.degrees(np.unwrap(np.radians(b))); x=(s-s.mean())/60.; k=(x*(y-y.mean())).sum()/(x**2).sum(); r=y-y.mean()-k*x; sd=max(np.sqrt((r**2).sum()/max(len(y)-2,1)),.05); return k,sd*np.sqrt(2/(x**2).sum()),y.mean(),r
def pairs(T,over=120.,sep=12.,least=4):
    """two tracks of one recording: 120 s or more together, at least 4 windows each in that time, 12 degrees apart or more. drifts over the common time"""
    R=[]
    for (rec,day),g in T.groupby(['recording','station_day']):
        W={w:(h.second.values.astype(float),h.bearing.values) for w,h in g.sort_values('second').groupby('whale')}
        for a,b in itertools.combinations(W,2):
            (s,x),(t,y)=W[a],W[b]; lo,hi=max(s[0],t[0]),min(s[-1],t[-1])
            if hi-lo<over: continue
            i=(s>=lo)&(s<=hi); j=(t>=lo)&(t<=hi)
            if min(i.sum(),j.sum())<least: continue
            ka,ea,ma,ra=drift(s[i],x[i]); kb,eb,mb,rb=drift(t[j],y[j]); d=float(turn(ma-mb))
            if abs(d)<sep: continue
            _,p,q=np.intersect1d(s[i],t[j],return_indices=True); u,v=ra[p],rb[q]; R.append((rec,day,a,b,lo,hi,int(min(i.sum(),j.sum())),d,float(turn(ma)),float(turn(mb)),ka,ea,kb,eb,len(p),float((u*v).sum()),float((u*u).sum()),float((v*v).sum())))
    P=pd.DataFrame(R,columns='recording day a b lo hi windows apart ba bb ka ea kb eb both ruv ruu rvv'.split()); P['za'],P['zb']=(P.ka/P.ea).clip(-3,3),(P.kb/P.eb).clip(-3,3); P['v']=np.cos(np.radians(P.apart))*P.za*P.zb; return P
def day_of(rec): return 'hat'+rec.split('.')[1][:8]
if __name__=='__main__':
    stem=sys.argv[1]; F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); want=set(open(sys.argv[2]).read().split()) if len(sys.argv)>2 and sys.argv[2][:2]!='--' else set(F.recording); T=[];C={}; up2={}
    import json
    for dep in sorted(F.recording.str[:7].unique()):
        L=[r for r in F.recording if r[:7]==dep and os.path.exists(f'data/clk/{r}.npz') and ('--fit-here' not in sys.argv or r in want)]
        if not L: continue
        Z={r:dict(np.load(f'data/clk/{r}.npz')) for r in L}; S,up,i=array(list(Z.values())); U=i.pop('U'); u2=beams.ring(U[::2]),beams.ring(U[1::2]); print(dep,len(L),'recordings',i,'halves of the clicks give uprights',round(float(np.degrees(np.arccos(np.clip(u2[0]@u2[1],-1,1)))),2),'degrees apart',flush=True); up2[dep]=dict(S=S.tolist(),up=up.tolist(),**i)
        for r in sorted(want&set(L)):
            for name,V in [('0',up)]+[(str(w),tilt(up,10.,w)) for w in range(0,360,60)] if '--tilt' in sys.argv else [('main',up)]:
                R,c=whales(Z[r],S,V); T+=[(r,day_of(r),name,*x) for x in R]
                if name=='main':
                    for w,x in c.items(): C[f'{r}|{w}']=x
    T=pd.DataFrame(T,columns='recording station_day tilt whale second bearing n'.split()); T.to_csv(stem+'-tracks.csv.gz',index=False); json.dump(up2,open(stem+'-array.json','w')); np.savez(stem+'-trains.npz',**C); print(len(T),'windows',T.groupby(['recording','tilt','whale']).ngroups,'whales in',T.recording.nunique(),'recordings')
