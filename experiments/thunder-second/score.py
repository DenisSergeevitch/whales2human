"""score.py FOLDER_HOURS FOLDER_FLASHES positions.csv [--heard | --clicks | --plant X]: the votes of plan.md
FOLDER_HOURS holds dep01_s6__20180822_151609Z.npz from hour.py, FOLDER_FLASHES holds 20180822_15.npy from glmfull.py"""
import sys,glob,os,csv,numpy as np,datetime as D
hd,fd,pc=sys.argv[1:4]; P={r['deployment']:(float(r['latitude']),float(r['longitude'])) for r in csv.DictReader(open(pc))}; rng=np.random.default_rng(16); NEAR=15.
P['dep02_s7']=(P['dep02_s7'][0],-89.258)   # the table's -82.257 is a slip, the other S7 deployments stand at -89.258
def flashes(t0,n,la,lo):
    out=[]; h=int(t0//3600)
    for k in range(h-1,h+3):
        f=fd+'/'+D.datetime.fromtimestamp(k*3600,D.timezone.utc).strftime('%Y%m%d_%H.npy')
        if os.path.exists(f): out.append(np.load(f))
    if not out: return np.zeros((0,2))
    a=np.concatenate(out); r=111.2*np.hypot(a[:,1]-la,(a[:,2]-lo)*np.cos(np.radians(la))); return np.c_[a[:,0]-t0,r,a[:,3]][np.argsort(a[:,0])]
H=[]
for f in sorted(glob.glob(hd+'/dep*__*.npz')):
    dep,nm=os.path.basename(f)[:-4].split('__'); z=np.load(f); t0=D.datetime.strptime(nm,'%Y%m%d_%H%M%SZ').replace(tzinfo=D.timezone.utc).timestamp(); n=len(z['sperm'])*float(z['block'])/100; a=flashes(t0,n,*P[dep]); H.append(dict(dep=dep,nm=nm,t0=t0,n=n,step=float(z['block'])/100,c=z['clicks'],low=z['low'],mid=z['mid'],sperm=z['sperm'],fl=a))
def times(h,lo=0,hi=NEAR,pad=60.): a=h['fl']; m=(a[:,1]>=lo)&(a[:,1]<hi)&(a[:,0]>pad)&(a[:,0]<h['n']-pad); return a[m,0]
def count(c,t,a,b): return np.searchsorted(c,t+b)-np.searchsorted(c,t+a)
def lev(x,step,t,a,b):
    s=np.r_[0,np.cumsum(10*np.log10(x+1e-30))]; i=lambda q:np.clip((q/step).astype(int),0,len(x)); u,v=i(t+a),i(t+b); return (s[v]-s[u])/np.maximum(v-u,1)
def turn(h,t,k):
    """all flash times of an hour moved round the hour together"""
    w=h['n']-120; return 60+(t-60+k)%w
if __name__=='__main__':
    print('hours',len(H),'near flashes',sum(len(times(h)) for h in H),'flashes at 25 to 60 km',sum(len(times(h,25,60)) for h in H)); K=2000
    if '--heard' in sys.argv:
        for lo,hi in ((0,NEAR),(0,5),(5,10),(10,15),(25,60)):
            for b in ('low','mid','sperm'):
                T=[(h,times(h,lo,hi)) for h in H]; T=[(h,t) for h,t in T if len(t)]; N=sum(len(t) for _,t in T)
                f=lambda S:sum((lev(h[b],h['step'],t,0,15)-lev(h[b],h['step'],t,-15,0)).sum() for h,t in S)/N; o=f(T); q=np.array([f([(h,turn(h,t,rng.uniform(60,h['n']-180))) for h,t in T]) for _ in range(300)]); print('%2d to %2d km %-6s %+.3f dB (error %.3f) p %.4f, %d flashes'%(lo,hi,b,o,q.std(),(1+(q>=o).sum())/301,N))
    if '--clicks' in sys.argv or '--plant' in sys.argv:
        X=float(sys.argv[sys.argv.index('--plant')+1]) if '--plant' in sys.argv else 0; G=[h for h in H if len(h['c']) and len(times(h))]
        if '--plant' in sys.argv:   # false flash times, a share X of the clicks removed for 20 s after them
            for h in G:
                t=turn(h,times(h),rng.uniform(300,h['n']-420)); h['fl']=np.c_[t,np.ones(len(t)),t]; i=np.searchsorted(np.sort(t),h['c'])-1; d=h['c']-np.sort(t)[np.maximum(i,0)]; h['c']=h['c'][~((i>=0)&(d<20)&(rng.random(len(d))<X))]
        def vote(nm,G,lo=0,hi=NEAR,pick=lambda h,t:t):
            T=[(h,pick(h,times(h,lo,hi))) for h in G]; T=[(h,t) for h,t in T if len(t)]
            if not T: return
            f=lambda S:np.sum([(count(h['c'],t,0,20).sum(),count(h['c'],t,-20,0).sum()) for h,t in S],0); a,b=f(T); q=np.array([f([(h,turn(h,t,rng.uniform(60,h['n']-180))) for h,t in T]) for _ in range(K)]); o=a/max(b,1)-1; q=q[:,0]/np.maximum(q[:,1],1)-1; print('%-34s %+.1f%% (chance %+.1f to %+.1f) one-sided p %.4f, %d flashes, %d hours, %d clicks before'%(nm,100*o,*100*np.percentile(q,[2.5,97.5]),(1+(q<=o).sum())/(K+1),sum(len(t) for _,t in T),len(T),b))
        vote('VOTE within 15 km' if not X else 'planted %.0f%%'%(100*X),G)
        if '--clicks' in sys.argv:
            loud=lambda h,t:t[(lev(h['low'],h['step'],t,0,15)-lev(h['low'],h['step'],t,-15,0))>=Q]; Q=np.quantile(np.concatenate([lev(h['low'],h['step'],times(h),0,15)-lev(h['low'],h['step'],times(h),-15,0) for h in G]),.75)
            vote('upper quarter by level',G,pick=loud); vote('after two quiet minutes',G,pick=lambda h,t:np.array([x for x in t if not ((h['fl'][:,1]<NEAR)&(h['fl'][:,0]<x)&(h['fl'][:,0]>x-120)).any()])); vote('CONTROL 25 to 60 km',G,25,60)
            for d in sorted({h['nm'][:8] for h in G}): vote('storm of '+d,[h for h in G if h['nm'][:8]==d])
            T=[(h['c'],times(h),h) for h in G]; print('course, clicks per flash in 5 s:',' '.join('%+d:%.2f'%(a,sum(count(c,t,a,a+5).sum() for c,t,_ in T)/sum(len(t) for _,t,_ in T)) for a in range(-60,60,5)))
            for b in ('low','mid','sperm'): print('level',b,' '.join('%+d:%.2f'%(a,sum(lev(h[b],h['step'],t,a,a+5).sum() for c,t,h in T)/sum(len(t) for _,t,_ in T)) for a in range(-30,30,5)))
