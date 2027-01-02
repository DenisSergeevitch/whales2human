"""Five questions for the closed part, before any echo in it is opened. Uses places and sound BEFORE each click only."""
from whale_fast import *;from whale_truth import tracks
SP=__import__('os').environ.get('ECHO_DATA','data')+'/';NS=60
def share(ok,tr,use):
    v=[ok[use&(tr==i)].mean() for i in np.unique(tr) if (use&(tr==i)).sum()>=1];return float(np.mean(v)) if v else 0.
def rule(g,s,mk,d,tr):
    use=s>mk;ok=np.abs(g/d-1)<.2;n=len(np.unique(tr));c=max(share(np.abs(k/d-1)<.2,tr,np.ones(len(d),bool)) for k in np.geomspace(300,4000,150));a=share(ok,tr,use);nt=len(np.unique(tr[use]))
    lo=min([share(ok,tr,use&(tr!=i)) for i in np.unique(tr[use])] or [0]);return a,c,use.mean(),nt,lo,(a>=.6)&(a>=c+.15)&(use.mean()>=1/3)&(nt>=4)&(lo>=.5)
if __name__=='__main__':
    R=pickle.load(open(SP+'truth.pkl','rb'));T=[t for t in tracks(R) if len(t)>=2];lab={(e[0],e[1]):i for i,t in enumerate(T) for e in t};J=[c for c in cases(R) if (c[0],c[1]) in lab]
    with ProcessPoolExecutor(8) as p:X=[x for x in p.map(prep,[(c,False) for c in J]) if x]
    d=np.array([x['d'] for x in X]);r=np.array([x['r'] for x in X]);tr=np.array([lab[x['w'],x['k']] for x in X]);print('cases',len(X),'per track',np.bincount(tr).tolist(),'distances',np.quantile(d,[0,.5,1]).round())
    A={v:np.zeros((2,NS,len(X),2)) for v in('map','dir')};g=np.random.default_rng(1)
    for q in range(4):
        Tm=templates(DEP[q])
        for i in np.flatnonzero(r==q):
            x=X[i];b=ans(vol(x['t'],x['m'],Tm),x['B'],x['q'])
            for v in A:A[v][0,:,i]=b[v][0],b[v][2]
            for s in range(NS):
                f=ans(vol(x['t'],plant(x,g),Tm),x['B'],x['q'])
                for v in A:A[v][1,s,i]=f[v][0],f[v][2]
        del Tm
    for v in A:
        mk=np.quantile(A[v][0,0,:,1],.95);Z=[rule(*A[v][1,s].T,mk,d,tr) for s in range(NS)];o=np.random.default_rng(2);N=[]
        for s in range(400):                      # nothing there: a score from the mirror, distances of other cases
            i=o.integers(len(d),size=len(d));N.append(rule(A[v][0,0,i,0],A[v][0,0,i,1],mk,d,tr)[5])
            # and with every answer forced
            N[-1]=(N[-1],rule(A[v][0,0,i,0],np.full(len(d),9.),mk,d,tr)[5])
        a=np.array([[float(y) for y in z] for z in Z]);print(v,'mark',mk.round(3),'| 1 perfect answer passes',rule(d,np.full(len(d),9.),mk,d,tr)[5],'| 2 nothing there passes',np.mean(N,0),'| 3 made-up echoes pass',a[:,5].mean().round(2),'share right',a[:,0].mean().round(2),'answered',a[:,2].mean().round(2),'lowest without one track',a[:,4].mean().round(2),'| 4 best constant',Z[0][1])
