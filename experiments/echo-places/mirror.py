"""mirror.py N K : is the place wrong, or is it the mirror image across the line of the two buoys? K = click list of ladder.py. Development."""
from whale2 import *;from whale2_merge import groups
def refl(p,a,b):u=(b-a)/np.hypot(*(b-a));d=p-a;return a+2*(d@u)*u-d
if __name__=='__main__':
    n=sys.argv[1];V,X,HE=pickle.load(open(CD+'ladder_x.pkl','rb'));L=V[n];g=groups(pickle.load(open(CD+'jan11_truth.pkl','rb'))['Tr']);E={}
    for q in range(4):
        J=[(i,j,k) for i,l in enumerate(L) for j in(0,1) for k in('fwd','back') if (l['a'],l['b'])[j]==q and X[n,i,j,k] is not None]
        if not J:continue
        Tm=templates(DEP[q])
        for i,j,k in J:l=L[i];x=X[n,i,j,k];E[i,j,k]=late_early(x['t'],x['m'],Tm,buoys(l['w']+15)[q],q,HE[q,300*round((l['w']+15)/300)])
        del Tm
    O=[]
    for i,l in enumerate(L):
        B=buoys(l['w']+15);A_,B_=[B[r][:2]-M0 for r in(l['a'],l['b'])];mi=refl(np.array(l['xy']),A_,B_);D=direct(l['T'],B,(l['a'],l['b']))+prior()
        for k in('fwd','back','none'):
            if k!='none' and not all((i,j,k) in E for j in(0,1)):continue
            Q=D if k=='none' else D+sum(B1*E[i,j,k][0]+B2*E[i,j,k][1] for j in(0,1));P=np.exp(Q-logsumexp(Q)).sum(2);b=np.unravel_index(P.argmax(),P.shape);b=np.array([GX[b[0]],GY[b[1]]]);dt=np.hypot(XX-l['xy'][0],YY-l['xy'][1]);dm=np.hypot(XX-mi[0],YY-mi[1])
            O.append(dict(n=n,k=k,i=i,t=int(g[l['tr']]),pair=(l['a'],l['b']),z=float(l['q'][2]),sep=float(np.hypot(*(mi-l['xy']))),off=float(np.hypot(*(b-l['xy']))),offm=float(np.hypot(*(b-mi))),pt=float(P[dt<200].sum()),pm=float(P[(dm<200)&(dt>=200)].sum()),rng=float(np.hypot(*(np.array(l['xy'])-(A_+B_)/2)))))
    pickle.dump(O,open(CD+f'mirror_{n}.pkl','wb'));T=sorted({o['t'] for o in O});me=lambda K,f:np.mean([np.mean([f(o) for o in O if o['k']==K and o['t']==t]) for t in T]);md=lambda K,f:np.mean([np.median([f(o) for o in O if o['k']==K and o['t']==t]) for t in T])
    for K in('none','back','fwd'):print(f"{n:9}{K:5} within 200 m of the whale {me(K,lambda o:o['off']<200):.2f} | of whale or mirror {me(K,lambda o:min(o['off'],o['offm'])<200):.2f} | miss {md(K,lambda o:o['off']):.0f} m, up to mirror {md(K,lambda o:min(o['off'],o['offm'])):.0f} m | probability near whale {me(K,lambda o:o['pt']):.2f}, near mirror {me(K,lambda o:o['pm']):.2f}")
