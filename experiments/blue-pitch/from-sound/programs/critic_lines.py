# A third call search, written by a critic of this work before the critic opened the other programs. Kept as written, only the paths changed and the summary added at the end.
# usage: critic_lines.py SHARD SHARDS (writes data/lines_SHARD.csv), then critic_lines.py sum
#  Straight falling lines of 8 s, any start 38..53 Hz, any fall 0.05..0.75 Hz/s, no template, no year-dependent setting.
import numpy as np,glob,os,sys
from numba import njit
from scipy.signal import stft
fs=250; HOP=125; NW=500; NF=2048; df=fs/NF
@njit(cache=True)
def hough(L,nb,offs,npre,best,bi,bs):
    # L: bins x frames ; offs slopes x (npre+n) offsets in bins
    B,T=L.shape; S,N=offs.shape; n=N-npre
    for t in range(npre,T-n):
        for b in range(nb[0],nb[1]):
            for s in range(S):
                a=0.;c=0.
                for k in range(n): a+=L[b+offs[s,npre+k],t+k]
                for k in range(npre): c+=L[b+offs[s,k],t-npre+k]
                a/=n;c/=npre
                v=a-0.35*max(c,0.)
                if v>best[t]: best[t]=v;bi[t]=b;bs[t]=s
def run(f):
    d=np.load(f); x=d['x'].astype(float)
    if len(x)<60*fs or np.std(x)==0: return []
    fr,tt,S=stft(x,fs,nperseg=NW,noverlap=NW-HOP,nfft=NF,window='hann',boundary=None,padded=False)
    P=np.abs(S)**2+1e-12
    lo,hi=int(34/df),int(57/df); P=P[lo:hi]; fr=fr[lo:hi]
    # noise: running median in time (per bin, 5-min blocks) 
    T=P.shape[1]; nb=max(1,T//600); L=np.empty_like(P)
    for a in np.array_split(np.arange(T),nb): L[:,a]=10*np.log10(P[:,a]/(np.median(P[:,a],1)[:,None]/np.log(2)))
    # remove broad-band clicks: subtract positive median over the band per frame
    L-=np.maximum(np.median(L,0)+1.6,0); L=np.clip(L,-10,28)
    sl=np.arange(-0.75,-0.04,0.05); npre=6; n=16; k=np.arange(-npre,n)
    offs=np.round(sl[:,None]*k[None]*0.5/df).astype(np.int64)
    m=offs.max(); 
    nbr=np.array([max(-offs.min(),int((38-fr[0])/df)),min(P.shape[0]-1-m,int((53-fr[0])/df))])
    best=np.full(T,-99.);bi=np.zeros(T,np.int64);bs=np.zeros(T,np.int64)
    hough(L,nbr,offs,npre,best,bi,bs)
    out=[]; o=best.copy()
    while True:
        t=int(o.argmax())
        if o[t]<6: break
        o[max(0,t-16):t+17]=-99
        # ridge: strongest bin within +-0.6 Hz of the line, smoothed over 1.5 s
        r=[]
        for kk in range(n):
            c=bi[t]+offs[bs[t],npre+kk]; w=np.arange(max(0,c-5),min(P.shape[0],c+6)); 
            p=P[w,t+kk]; j=p.argmax(); r.append((fr[w[j]],L[w[j],t+kk]))
        r=np.array(r)
        out.append((tt[t]+float(d['t0']),best[t],fr[bi[t]],sl[bs[t]],np.median(r[1:4,0]),np.median(r[5:8,0]),np.median(r[11:16,0]),np.median(r[:,1])))
    return out
def summary():
    import pandas as pd,sys;sys.path.insert(0,'work');from line_fit import ols,s
    d=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('data/lines_*.csv'))]);d['year']=d.file.str[:4].astype(int)
    def show(q,name):
        for c,n in(('f0','start of the line'),('f1','about 1 s in'),('f3','about 3 s in'),('f6','about 6 s in')):
            h=q.groupby(['year','file'])[c].agg(['median','size']).reset_index();h=h[h['size']>=3];y=h.groupby('year')['median'].median();u=q.groupby(['year','file'])[c].agg(['mean','size']).reset_index();u=u[u['size']>=3].groupby('year')['mean'].mean();print(f'  {n:18s} {s(ols(y.index.values,y.values))} | {len(h)} hours |',y.round(2).to_dict(),'| with means in place of medians',s(ols(u.index.values,u.values)))
    q=d[(d.score>=10)&(d.slope>=-.7)&(d.slope<=-.2)];print('score 10 and more, falling 0.2 to 0.7 Hz a second:',len(q),'lines; yearly value: median of hour medians, hours with 3 or more');show(q,'')
    H=pd.read_csv('data/my_hours.csv');u=set(H[H.used==1].date+'_'+H[H.used==1].hour.map('{:02d}'.format));h=q.file.str[-2:].astype(int)*3600;k=q[q.file.isin(u)&(q.t>=h)&(q.t<h+3600)];print('the same, only lines that start inside the sampled hour and only hours this page uses:',len(k),'lines');show(k,'')
    for m in(8,10,12,15):q=d[(d.score>=m)&(d.slope<=-.1)];print(f'score {m} and more, falling 0.1 Hz a second or more: {len(q)} lines');show(q,'')
if __name__=='__main__':
    if sys.argv[1]=='sum':summary();sys.exit()
    k,m=int(sys.argv[1]),int(sys.argv[2]);F=sorted(glob.glob('data/sample/*.npz'))[k::m]
    with open(f'data/lines_{k}.csv','w') as g:
        g.write('file,t,score,f0,slope,f1,f3,f6,lvl\n')
        for f in F:
            for r in run(f):g.write(os.path.basename(f)[:-4]+','+','.join(f'{v:.3f}' for v in r)+'\n')
