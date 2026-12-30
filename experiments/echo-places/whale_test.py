"""python whale_test.py practice|test : the locked whale test (PLAN.md, 1 January 2024)."""
import json;from whale_five import *
def run(R,lab,only=None):
    J=[c for c in cases(R) if lab is None or (c[0],c[1]) in lab]
    with ProcessPoolExecutor(8) as p:Y=list(p.map(prep,[(c,f) for f in(True,False) for c in J]));
    n=len(J);X=[(Y[i],Y[i+n]) for i in range(n) if Y[i]];out=[]
    for q in range(4):
        Tm=templates(DEP[q])
        for f,b in X:
            if f['r']==q:out.append(dict(w=f['w'],k=f['k'],r=q,d=f['d'],z=float(f['q'][2]),tr=lab[f['w'],f['k']] if lab else 0,f=ans(vol(f['t'],f['m'],Tm),f['B'],f['q']),b=ans(vol(b['t'],b['m'],Tm),b['B'],b['q'])))
        del Tm
    return out
def report(X,v):
    d,tr,r=[np.array([x[k] for x in X]) for k in('d','tr','r')];g=np.array([x['f'][v] for x in X]);b=np.array([x['b'][v] for x in X]);mk=np.quantile(b[:,2],.95);e=np.abs(g[:,0]/d-1);use=g[:,2]>mk;ok=e<.2
    z=rule(g[:,0],g[:,2],mk,d,tr);print(v,'PASS' if z[5] else 'NOT PASSED','| share right, tracks equal',round(z[0],2),'constant',round(z[1],2),'answered',f'{use.sum()} of {len(d)}','tracks',z[3],'lowest without one',round(z[4],2),'| plain share',ok[use].mean().round(2),'all cases',ok.mean().round(2),'typical error',np.median(e[use]).round(2),'mirror right',(np.abs(b[:,0]/d-1)<.2).mean().round(2))
    print('   by track',{int(i):f'{ok[use&(tr==i)].sum()}/{(use&(tr==i)).sum()}' for i in np.unique(tr)},'by buoy',{'ABCD'[i]:f'{ok[use&(r==i)].sum()}/{(use&(r==i)).sum()}' for i in range(4)})
if __name__=='__main__':
    if sys.argv[1]=='practice':
        P=[x for x in pickle.load(open(SP+'fix.pkl','rb')) if not x[1]];lab={(e[0],e[1]):i for i,t in enumerate(tracks(P)) for e in t};X=run(P,lab)
    else:
        R=pickle.load(open(SP+'truth.pkl','rb'));lab={(e[0],e[1]):i for i,t in enumerate([t for t in tracks(R) if len(t)>=2]) for e in t};X=run(R,lab)
    json.dump(X,open(f'whale_{sys.argv[1]}.json','w'));[report(X,v) for v in('dir','map','under')]
