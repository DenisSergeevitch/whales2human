"""Three microphones, sorting clicks by themselves; the fourth only helps to check. NORWAY_FILE, NORWAY_MID set.
whale3.py sort NAME | score NAME LAM kinds... (NAME_truth.pkl from whale2.py truth)"""
from whale2 import *;from whale2_merge import groups
from scipy.ndimage import maximum_filter1d
P3=list(itertools.combinations(range(4),3));TOL=.002
def pk(x,y,mx=.8):
    d=(y[:,1][None]-x[:,1][:,None]).ravel();q=np.minimum(np.log(x[:,2])[:,None],np.log(y[:,2])[None]).ravel();k=np.abs(d)<mx;h=np.convolve(np.bincount(((d[k]+mx)/.001).astype(int),q[k],1601),np.ones(3),'same')[:1601];m=np.median(h);return np.minimum((h-m)/(1.48*np.median(np.abs(h-m))+1e-9),25)
def triples(X,s,d1,d2,tol):
    """clicks of a that have a partner at b and at c at these differences; each click once, louder first"""
    a,b,c=[X[i] for i in s]
    if min(map(len,(a,b,c)))<8:return np.zeros((0,3),int)
    M=[]
    def near(v,t):
        i=np.searchsorted(v[:,1],t);o=np.full(len(t),-1);best=np.full(len(t),-1.)
        for k in(-2,-1,0,1,2):
            j=np.clip(i+k,0,len(v)-1);g=(np.abs(v[j,1]-t)<tol)&(v[j,2]>best);o[g]=j[g];best[g]=v[j,2][g]
        return o
    j=near(b,a[:,1]+d1);k=near(c,a[:,1]+d2);ok=np.flatnonzero((j>=0)&(k>=0));u=set();w=set()
    for i in ok[np.argsort(-a[ok,2])]:
        if j[i] in u or k[i] in w:continue
        u.add(j[i]);w.add(k[i]);M.append((i,j[i],k[i]))
    return np.array(sorted(M)).reshape(-1,3)
def sort3(a_):
    w,X,s,B=a_;X=[x[np.argsort(x[:,1])].copy() for x in X];g=np.arange(-3000,3001,50);m=B.mean(0);G=np.stack(np.meshgrid(m[0]+g,m[1]+g,(20,120,250),indexing='ij'),-1).reshape(-1,3);T=tt(G,B);d1,d2=T[:,s[1]]-T[:,s[0]],T[:,s[2]]-T[:,s[0]];ix=lambda d:np.clip(((d+.8)/.001).round().astype(int),0,1600);out=[]
    for _ in range(6):
        H=[maximum_filter1d(pk(X[p],X[q]),15) for p,q in((s[0],s[1]),(s[0],s[2]),(s[1],s[2]))];v=np.minimum(H[0][ix(d1)],12)+np.minimum(H[1][ix(d2)],12)+np.minimum(H[2][ix(d2-d1)],12);o=int(v.argmax());c1,c2=d1[o],d2[o]
        for tol in(.012,.006,.003,TOL):
            M=triples(X,s,c1,c2,tol)
            if len(M)<8:break
            c1=np.median(X[s[1]][M[:,1],1]-X[s[0]][M[:,0],1]);c2=np.median(X[s[2]][M[:,2],1]-X[s[0]][M[:,0],1])
        if len(M)<12:break
        Y=np.full((len(M),4),np.nan)
        for n in range(3):Y[:,s[n]]=X[s[n]][M[:,n],1];X[s[n]]=np.delete(X[s[n]],M[:,n],0)
        out.append(dict(w=w,s=s,T=Y,d=(c1,c2),v=float(v[o])))
    return out
def main():
    nm=sys.argv[2];tr=pickle.load(open(CD+nm+'_truth.pkl','rb'))
    if sys.argv[1]=='sort':
        J=[(w,X,s,buoys(w+15)) for w,X in tr['J'] if w%30==0 for s in P3]
        with ProcessPoolExecutor(8) as p:S=[x for v in p.map(sort3,J,chunksize=4) for x in v]
        lab={(e[0],e[1]):i for i,t in enumerate(tr['Tr']) for e in t};R={w:O for w,_,O in tr['R']};L=[]
        for x in S:
            b=None;a=x['s'][0]
            for k,o in enumerate(R[x['w']]):
                if (x['w'],k) not in lab or o['n']<8:continue
                e=max(abs(np.median(o['T'][:,x['s'][n]]-o['T'][:,a])-x['d'][n-1]) for n in(1,2));n=(np.abs(x['T'][:,a][:,None]-o['T'][:,a][None]).min(1)<5e-4).sum()
                if e<.003 and n>=8 and(b is None or n>b[0]):b=(n,k,o)
            if b:L.append(dict(w=x['w'],k=b[1],s=x['s'],T=x['T'],q=b[2]['q'],xy=b[2]['q'][:2]-M0,tr=lab[x['w'],b[1]],share=b[0]/len(x['T'])))
        g=groups(tr['Tr']) if tr['Tr'] else [];pickle.dump(L,open(CD+nm+'_three.pkl','wb'));print('picks by three microphones',len(S),'| checkable',len(L),'| clicks shared with the four-buoy place, median over picks',round(float(np.median([l['share'] for l in L])),2),'| merged tracks',dict(zip(*[v.tolist() for v in np.unique([g[l['tr']] for l in L],return_counts=True)])),'| four-buoy places to find',sum(1 for (w,k) in lab if w%30==0 and R[w][k]['n']>=8),'found by a triple',len({(l['w'],l['k']) for l in L}))
        return
    LAM=[float(v) for v in sys.argv[3].split(',')];kinds=sys.argv[4:];L=pickle.load(open(CD+nm+'_three.pkl','rb'));g=groups(tr['Tr']);rg=np.random.default_rng(int(os.environ.get('SEED',5)))
    J=[(i,r,b) for i,l in enumerate(L) for r in l['s'] for b in sorted({'back' if k in('back','plant') else 'fwd' for k in kinds})]
    with ProcessPoolExecutor(8) as p:
        X=dict(zip(J,p.map(prep,[((L[i]['w'],L[i]['k'],r,dict(T=L[i]['T'],q=L[i]['q'])),b=='fwd') for i,r,b in J],chunksize=8)));HE=dict(p.map(geo,sorted({(r,300*round((l['w']+15)/300)) for l in L for r in l['s']})))
    E={}
    for q in range(4):
        Tm=templates(DEP[q])
        for i,l in enumerate(L):
            if q not in l['s']:continue
            for k in kinds:
                x=X[i,q,'fwd' if k=='fwd' else 'back']
                if x is None:continue
                a=late_early(x['t'],plant(x,rg) if k=='plant' else x['m'],Tm,buoys(l['w']+15)[q],q,HE[q,300*round((l['w']+15)/300)]);E[i,k]=E.get((i,k),0)+B1*a[0]+B2*a[1];E[i,k,'n']=E.get((i,k,'n'),0)+1
        del Tm
    O=[]
    if 'plant' in kinds:                                   # good echoes, but of another whale at the same three microphones
        for i,l in enumerate(L):
            c=[j for j,m in enumerate(L) if m['s']==l['s'] and g[m['tr']]!=g[l['tr']] and E.get((j,'plant','n'))==3]
            if c:E[i,'other']=E[c[int(rg.integers(len(c)))],'plant'];E[i,'other','n']=3
        kinds=kinds+['other']
    for i,l in enumerate(L):
        if any(E.get((i,k,'n'))!=3 for k in kinds if k!='other'):continue
        D=direct(l['T'],buoys(l['w']+15),l['s'])+prior();b=region(D,l['xy'])
        for lam in LAM:
            for k in kinds:
                if (i,k) in E:O.append((lam,k,int(g[l['tr']]),l['tr'],P3.index(l['s']),i)+b+region(D+lam*E[i,k],l['xy']))
    f=CD+f'{nm}_three_{"_".join(k for k in kinds if k!="other")}_{os.environ.get("SEED",5)}.pkl';pickle.dump(O,open(f,'wb'));show(O)
def show(O):
    for lam,k in sorted({(o[0],o[1]) for o in O}):
        q=np.array([o[2:] for o in O if o[:2]==(lam,k)],float);T=np.unique(q[:,0]);m=lambda f:np.mean([f(q[q[:,0]==t]) for t in T])
        print(f'{k:6} weight {lam} cases {len(q)} tracks {len(T)} | within 200 m: alone {m(lambda v:(v[:,7]<200).mean()):.2f} with {m(lambda v:(v[:,11]<200).mean()):.2f} | miss {m(lambda v:np.median(v[:,7])):.0f} -> {m(lambda v:np.median(v[:,11])):.0f} | area {m(lambda v:np.median(v[:,4])):.3f} -> {m(lambda v:np.median(v[:,8])):.3f} | holds {m(lambda v:v[:,5].mean()):.2f} -> {m(lambda v:v[:,9].mean()):.2f} | logp {m(lambda v:(v[:,10]-v[:,6]).mean()):+.2f}')
if __name__=='__main__':main()
