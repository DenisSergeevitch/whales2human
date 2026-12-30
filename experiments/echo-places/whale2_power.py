"""How often does a made-up study pass, by weight of the echoes and by way of counting tracks? Never opens the sound after a click.
whale2_power.py prep | draw SEED N | sum"""
import sys,pickle,glob,os;from whale2 import *;from whale2_merge import groups
LAM=(1,.5,.3)
def load2():return pickle.load(open(CD+'jan11_pairs.pkl','rb')),pickle.load(open(CD+'jan11_back.pkl','rb'))
def study(L,X,HE,TM,fn):
    o={l:[] for l in LAM}
    for i,l in enumerate(L):
        s=(l['a'],l['b']);E=[]
        for j,r in enumerate(s):
            x=X[2*i+j]
            if x is None:break
            E.append(late_early(x['t'],fn(x),TM[r],buoys(l['w']+15)[r],r,HE[r,300*round((l['w']+15)/300)]))
        if len(E)<2:continue
        D=direct(l['T'],buoys(l['w']+15),s)+prior();b=region(D,l['xy']);e=sum(B1*q[0]+B2*q[1] for q in E)
        for m in LAM:o[m].append((l['tr'],P2.index(s))+b+region(D+m*e,l['xy']))
    return {m:np.array(v,float) for m,v in o.items()}
if __name__=='__main__':
    if sys.argv[1]=='prep':
        L=pickle.load(open(CD+'jan11_pairs.pkl','rb'))
        with ProcessPoolExecutor(8) as p:
            X=list(p.map(prep,[((l['w'],l['k'],r,dict(T=l['T'],q=l['q'])),False) for l in L for r in(l['a'],l['b'])],chunksize=4));HE=dict(p.map(geo,sorted({(r,300*round((l['w']+15)/300)) for l in L for r in(l['a'],l['b'])})))
        pickle.dump((X,HE),open(CD+'jan11_back.pkl','wb'))
    elif sys.argv[1]=='draw':
        L,(X,HE)=load2();sd,n=int(sys.argv[2]),int(sys.argv[3]);g=np.random.default_rng(1000+sd);TM=[templates(DEP[q]) for q in range(4)]
        out=[study(L,X,HE,TM,lambda x:plant(x,g)) for _ in range(n)]
        if sd==0:pickle.dump(study(L,X,HE,TM,lambda x:x['m']),open(CD+'pw_back.pkl','wb'))
        pickle.dump(out,open(CD+f'pw_{sd}.pkl','wb'))
    else:
        g=groups(pickle.load(open(CD+'jan11_truth.pkl','rb'))['Tr']);S=[s for f in sorted(glob.glob(CD+'pw_[0-9]*.pkl')) for s in pickle.load(open(f,'rb'))];Bk=pickle.load(open(CD+'pw_back.pkl','rb'))
        def st(o):T=np.unique(o[:,0]);m=lambda f:np.mean([f(o[o[:,0]==t]) for t in T]);return m(lambda q:np.exp(np.median(np.log(q[:,6]/q[:,2])))),m(lambda q:q[:,7].mean()),m(lambda q:(q[:,8]-q[:,4]).mean())
        def mg(o):o=o.copy();o[:,0]=g[o[:,0].astype(int)];return o
        for nm,f in(('tracks as locked',lambda o:o),('tracks merged',mg)):
            for m in LAM:
                a=np.array([st(f(s[m])) for s in S]);print(nm,'weight',m,'| made-up studies pass',f'{sum(rule(f(s[m])) for s in S)} of {len(S)}','area %.2f holds %.2f gain %.2f'%tuple(a.mean(0)),'| before the click passes',bool(rule(f(Bk[m]))),'area %.2f holds %.2f gain %.2f'%st(f(Bk[m])))
