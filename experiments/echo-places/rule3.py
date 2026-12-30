"""Pass rules for the three-microphone test, tried on used sound: resampled tracks with the real effect, and with echoes and control swapped at random per track (nothing there)."""
import pickle,numpy as np,sys
CD=__import__('os').environ.get('ECHO_DATA','data')+'/';r=np.random.default_rng(0)
def load(f,lam,k):
    o=np.array([x[2:] for x in pickle.load(open(CD+f,'rb')) if x[:2]==(lam,k)],float);return o
def tab(o):
    """per merged track: near alone, near with, log median miss alone, with, holds"""
    T=np.unique(o[:,0]);return np.array([[(q[:,7]<200).mean(),(q[:,11]<200).mean(),np.log(np.median(np.maximum(q[:,7],25))),np.log(np.median(np.maximum(q[:,11],25))),q[:,9].mean()] for q in(o[o[:,0]==t] for t in T)])
def near(F,K,g=.10):
    a=F[:,1]-F[:,0];c=F[:,1]-K[:,1];n=len(a);lo=lambda v:(v.sum()-v.max())/(n-1);return a.mean()>=g and c.mean()>=g and lo(a)>0 and lo(c)>0 and F[:,4].mean()>=.8
def miss(F,K,g=.80):
    a=F[:,3]-F[:,2];c=F[:,3]-K[:,3];n=len(a);hi=lambda v:(v.sum()-v.min())/(n-1);return a.mean()<=np.log(g) and c.mean()<=np.log(g) and hi(a)<0 and hi(c)<0 and F[:,4].mean()>=.8
if __name__=='__main__':
    nm,mode=sys.argv[1:3];lam=.3;import glob
    if mode=='five':
        K=load(f'{nm}_three_back_5.pkl',lam,'back');z=[];y=[];S=sorted(glob.glob(CD+f'{nm}_three_plant_*.pkl'))
        for f in S:
            f=f.split('/')[-1]
            for k,v in(('plant',z),('other',y)):
                F=load(f,lam,k);ids=set(F[:,3])&set(K[:,3]);a,b=[tab(q[np.isin(q[:,3],list(ids))]) for q in(F,K)];v.append((near(a,b),(a[:,1]-a[:,0]).mean(),(a[:,1]-b[:,1]).mean(),a[:,4].mean()))
        T,c=np.unique(K[:,0],return_counts=True);P=tab(K).copy();P[:,1]=1;P[:,4]=1;print('merged tracks',dict(zip(T.astype(int).tolist(),c.tolist())),'largest share %.2f'%(c.max()/c.sum()),'alone within 200 m %.2f'%tab(K)[:,0].mean(),'| 1 perfect passes',bool(near(P,tab(K))),'| 2 control passes',bool(near(tab(K),tab(K))),'| echoes of another whale pass',sum(v[0] for v in y),'of',len(y),'| 3 made-up echoes pass',sum(v[0] for v in z),'of',len(z),'mean gain',np.mean(z,0)[1:].round(2))
    else:
        F,K=load(f'{nm}_three_fwd_5.pkl',lam,'fwd'),load(f'{nm}_three_back_5.pkl',lam,'back');ids=set(F[:,3])&set(K[:,3]);F,K=[tab(q[np.isin(q[:,3],list(ids))]) for q in(F,K)];n=len(F)
        print('NO VERDICT' if n<6 or F[:,0].mean()>=.9 else 'PASS' if near(F,K) else 'NOT PASSED','| within 200 m: alone %.2f before click %.2f echoes %.2f | holds %.2f | cases %d tracks %d'%(F[:,0].mean(),K[:,1].mean(),F[:,1].mean(),F[:,4].mean(),len(ids),n),'| miss per track, geometric: alone %.0f before %.0f echoes %.0f m'%tuple(np.exp(v.mean()) for v in(F[:,2],K[:,3],F[:,3])))
        for w,v in(('gain over alone',F[:,1]-F[:,0]),('gain over control',F[:,1]-K[:,1])):b=[v[r.integers(n,size=n)].mean() for _ in range(5000)];print('  ',w,'%.2f'%v.mean(),'95%',np.quantile(b,[.025,.975]).round(2),'better/same/worse',(v>0).sum(),(v==0).sum(),(v<0).sum(),'lowest without one %.2f'%min(np.delete(v,i).mean() for i in range(n)))
