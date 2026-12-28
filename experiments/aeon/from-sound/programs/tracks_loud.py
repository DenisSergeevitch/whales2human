import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../depth'))
import numpy as np,pandas as pd,glob,calib,track,beams
def run(out,files):
    D=pd.read_csv(files); R=[]
    for dep,h in D.groupby('deployment'):
        L=[(r.file,r.recording,np.load(f'{out}/{dep}-{r.file}.npz')) for r in h.itertuples() if os.path.exists(f'{out}/{dep}-{r.file}.npz')]
        if not L: continue
        S,sh,n=calib.shape([(a,z) for a,_,z in L]); U=[]
        for _,_,z in L:
            g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>15); u,nn=track.direc(z['d'][g],S); u=u[np.abs(nn-1)<.1]; U.append(u[np.random.default_rng(0).permutation(len(u))[:2000]])
        up=beams.ring(np.concatenate(U)); print(dep,len(L),'recordings, clicks',n,'on ellipsoid %.3f'%sh,'spacing cm',np.round(150000/np.sqrt(np.diag(S)),1),'vertical',np.round(up,3),'tilt %.1f'%np.degrees(np.arccos(up[0])))
        for f,rec,z in L:
            g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>15.1); u,nn=track.direc(z['d'][g],S); k=np.abs(nn-1)<.15; t,u=z['t'][g][k],u[k]; az,el=track.angles(u,up)
            for w,q in enumerate(beams.whales(t,az,el,u,float(z['dur']))): R+=[(dep,rec,w,int(c),b,m) for c,b,m in q]
    return pd.DataFrame(R,columns='deployment recording whale second bearing n'.split())
if __name__=='__main__':
    T=run(sys.argv[1],sys.argv[2]); T.to_csv(sys.argv[3],index=False); print(len(T),'steps',T.groupby(['recording','whale']).ngroups,'whales in',T.recording.nunique(),'recordings')
