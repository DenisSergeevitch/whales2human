"""strangers put into one recording: for each pair one whale stays (the side by chance), the other is replaced by the clicks of a whale the same recorder heard on another day, moved in time over the common time and turned to the bearing of the whale it replaces (any stranger, whatever its own bearing).
Then the finder and the pair rule run again, so that whatever they prefer among close whales is in the chance level too. usage: overlay.py stem reps seed"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,track,score
from chain import turn
UP=np.array([1.,0,0]); FR=track.frame(UP)
def asz(c): b=np.radians(c[:,1:3]); u=np.stack([np.cos(b[:,1])*np.cos(b[:,0]),np.cos(b[:,1])*np.sin(b[:,0]),np.sin(b[:,1])],1)@FR; return dict(t=c[:,0],d=-u/3000.,res=np.zeros(len(c)),snr=np.full(len(c),30.),dur=1139.)
def mid(c): return float(np.degrees(np.angle(np.exp(1j*np.radians(c[:,1])).mean())))
def run(P,C,reps,seed):
    rng=np.random.default_rng(seed); K=[(k,k.split('|')[0]) for k in C]; info=pd.DataFrame([(k,r[:7],chain.day_of(r),C[k][0,0],C[k][-1,0]) for k,r in K],columns='k dep day a b'.split()); info['len']=info.b-info.a; out=[]
    for rep in range(reps):
        V=[]
        for i,r in enumerate(P.itertuples()):
            keep,gone=(r.a,r.b) if rng.random()<.5 else (r.b,r.a); A=C[f'{r.recording}|{keep}']; B=C[f'{r.recording}|{gone}']; lo,hi=r.lo-30,r.hi+30; m=np.flatnonzero((info.dep==r.recording[:7])&(info.day!=r.day)&(info.len>=.8*(hi-lo)))
            if not len(m): continue
            x=info.iloc[rng.choice(m)]; S=C[x.k]; L=hi-lo; st=rng.uniform(x.a,max(x.a,x.b-L)); S=S[(S[:,0]>=st)&(S[:,0]<st+L)].copy(); b=B[(B[:,0]>=lo)&(B[:,0]<=hi)]
            if len(S)<30 or len(b)<30: continue
            S[:,1]+=mid(b)-mid(S); S[:,0]+=lo-st; a=A[(A[:,0]>=lo)&(A[:,0]<=hi)]; c=np.concatenate([a,S]); c=c[np.argsort(c[:,0])]; q,_=chain.whales(asz(c),track.S0,UP); T=pd.DataFrame([(i,i,*y) for y in q],columns='recording station_day whale second bearing n'.split())
            if len(T): p=chain.pairs(T); V+=[(rep,i,float(v),float(ap)) for v,ap in zip(p.v,p.apart)]
        out+=V
    return pd.DataFrame(out,columns='rep pair v apart'.split())
def tell(O,real,name):
    g=O.groupby('rep').v.agg(s='sum',w=lambda x:x.abs().sum()); s=g.s/g.w; print(f'{name}: ours {real:+.3f}; strangers put into the recording: middle {s.mean():+.3f}, 95% below {s.quantile(.95):+.3f}, as high in {(1+(s>=real).sum())/(len(s)+1):.4f} of {len(s)}; {len(O)/len(g):.0f} pairs each')
if __name__=='__main__':
    stem,reps,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=pd.read_csv(stem+'-tracks.csv.gz'); T=T[T.station_day!=score.DEV]; P=chain.pairs(T); Z=np.load(stem+'-trains.npz'); C={k:Z[k] for k in Z.files if len(Z[k])>=30 and chain.day_of(k.split('|')[0])!=score.DEV}; O=run(P,C,reps,seed); O.to_csv(f'{stem}-overlay-{seed}.csv',index=False); tell(O,score.value(P),'all'); a=P.apart.abs(); o=O.apart.abs(); tell(O[o<20],score.value(P[a<20]),'12 to 20'); tell(O[o>=20],score.value(P[a>=20]),'20 or more')
