"""after3.py PART PARTS | after3.py read : exploratory, after the score. Whose clicks make the tracks of no whale?
For every mix with a track of no whale: the click tables of the host and of the planted whale before mixing are put together (as in crowds.py: of two clicks within 8 ms the louder stays), the author's finder measures them, and each click of a track of no whale is counted for the table it came from.
Then: how often does an interval come back by chance (the tracks of the same host, against those of another host of the same group with as many tracks)?"""
import csv,glob,os,pickle,sys,time
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
def share_of(t,x):
    i=np.searchsorted(x,t); return float((np.minimum(abs(t-x[np.clip(i-1,0,len(x)-1)]),abs(t-x[np.clip(i,0,len(x)-1)]))<=.002).mean()) if len(x) else 0.
def mixes(r): return [m for m in pickle.load(open(f'mixes2-{r}.pkl','rb')) if any(t['which']=='none' for t in m['tracks'])]
def run(a,b):
    import chain
    out=[]; t0=time.time(); box=f'after3.{a}.box'; os.makedirs(box,exist_ok=True)
    for r in ('384','705'):
        u=pickle.load(open(f'{r}-all.pkl','rb')); cal,R=u['cal'],u['rec']
        for m in mixes(r)[a::b]:
            Z=[]
            for n in (m['lone'],m['host']):
                p=next((q for q in (f'c{r}/{n}.npz',f'c{r}one/{n}.npz') if os.path.exists(q)),None)
                if p is None: break
                with np.load(p) as z: Z.append((z['d'],z['noise']))
            if len(Z)<2: out.append(dict(mix=(r,m['mix']),missing=True)); continue
            sec=min(len(z[1]) for z in Z); d=np.concatenate([z[0] for z in Z]); o=np.repeat([0,1],[len(z[0]) for z in Z]); k=d[:,0]<sec; d,o=d[k],o[k]; s=np.argsort(d[:,0],kind='stable'); d,o=d[s],o[s]
            while True:
                q=np.flatnonzero(np.diff(d[:,0].astype(float))<.008)
                if not len(q): break
                loud=d[:,1]+d[:,5]; bad=np.unique(np.where(loud[q]<loud[q+1],q,q+1)); d=np.delete(d,bad,0); o=np.delete(o,bad)
            t=d[:,0].astype(float); T=[]
            for w in chain.found(d,Z[0][1][:sec],cal,m['lone'],box):
                P=[share_of(w['clicks'],v['all']) for v in R[m['lone']]['whales']]; H=[share_of(w['clicks'],v['all']) for v in R[m['host']]['whales']]
                i=np.clip(np.searchsorted(t,w['clicks']),0,len(t)-1); j=np.clip(i-1,0,None); i=np.where(abs(t[j]-w['clicks'])<abs(t[i]-w['clicks']),j,i)
                T.append(dict(interval=w['interval'],none=max(P+[0])<.5 and max(H+[0])<.5,of_host=float(o[i].mean())))
            out.append(dict(mix=(r,m['mix']),missing=False,tracks=T))
    os.rmdir(box); pickle.dump(out,open(f'after3.{a}.pkl','wb')); print(len(out),'mixes',round(time.time()-t0),'s')
def read():
    got={o['mix']:o for f in glob.glob('after3.*.pkl') for o in pickle.load(open(f,'rb'))}; M=[(r,m) for r in ('384','705') for m in mixes(r)]; n=[(r,m,t) for r,m in M for t in m['tracks'] if t['which']=='none']
    print(f'{len(M)} mixes with {len(n)} tracks of no whale; without a click table: {sum(o["missing"] for o in got.values())}'); again=[]; S=[]
    for r,m,t in n:
        q=[x for x in got[r,m['mix']].get('tracks',[]) if x['none'] and abs(np.log(x['interval']/t['interval']))<.03]; again.append(bool(q)); S+= [min(q,key=lambda x:abs(np.log(x['interval']/t['interval'])))['of_host']] if q else []
    S=np.array(S); print(f'found again from the click tables (no whale, interval within 3%): {sum(again)}; their clicks come from the host: over 90% in {(S>.9).sum()}, 50 to 90% in {((S>.5)&(S<=.9)).sum()}, less in {(S<=.5).sum()}; median {np.median(S):.1%}')
    A=np.array([x['of_host'] for o in got.values() for x in o.get('tracks',[]) if x['none']]); print(f'all tracks of no whale in the joined tables: {len(A)}; from the host over 90% in {(A>.9).sum()}, 50 to 90% in {((A>.5)&(A<=.9)).sum()}, less in {(A<=.5).sum()}')
    # by chance
    H={}
    for r,m,t in n: H.setdefault((r,m['host'],m['group']),[]).append((np.log(t['interval']),m['lone']))
    rng=np.random.default_rng(20261225); back=lambda y,l,Y,L:np.array([len({b for x,b in zip(Y,L) if abs(x-v)<.03 and b!=a})>=2 for v,a in zip(y,l)])
    real=sum(back(*zip(*v),*zip(*v)).sum() for v in H.values()); ch=[]
    for _ in range(200):
        c=0
        for k,v in H.items():
            o=[q for q in H if q[0]==k[0] and q[2]==k[2] and q[1]!=k[1]]; w=np.array([min(len(H[q]),len(v))/max(len(H[q]),len(v)) for q in o]); q=o[rng.choice(len(o),p=w**4/(w**4).sum())]; Y,L=zip(*H[q]); c+=back(*zip(*v),Y,[('x',l) for l in L]).sum()
        ch.append(c)
    print(f'interval comes back with at least two other planted whales: {real} of {len(n)} in the same host, {np.mean(ch):.0f} against another host of the same group with about as many tracks (200 draws, {min(ch)} to {max(ch)})')
read() if sys.argv[1]=='read' else run(int(sys.argv[1]),int(sys.argv[2]))
