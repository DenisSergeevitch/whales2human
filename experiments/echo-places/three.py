"""three.py Q : three microphones, with and without echoes; clicks as four buoys sorted them (best case). Development, used sound."""
from whale2 import *;from whale2_merge import groups
P3=list(itertools.combinations(range(4),3))
if __name__=='__main__':
    tr=pickle.load(open(CD+'jan11_truth.pkl','rb'));g=groups(tr['Tr']);W=[(e[0],e[1],e[2] if isinstance(e[2],np.ndarray) else None,int(g[i])) for i,t in enumerate(tr['Tr']) for e in t if e[0]%30==0];R={w:O for w,_,O in tr['R']};W=[(w,k,R[w][k],t) for w,k,_,t in W if R[w][k]['n']>=8]
    J=[(i,r,kd) for i in range(len(W)) for r in range(4) for kd in('fwd','back')]
    with ProcessPoolExecutor(8) as p:
        X=dict(zip(J,p.map(prep,[((W[i][0],W[i][1],r,W[i][2]),kd=='fwd') for i,r,kd in J],chunksize=8)));HE=dict(p.map(geo,sorted({(r,300*round((w[0]+15)/300)) for w in W for r in range(4)})))
    E={}
    for q in range(4):
        Tm=templates(DEP[q])
        for (i,r,kd),x in X.items():
            if r==q and x is not None:
                a=late_early(x['t'],x['m'],Tm,buoys(W[i][0]+15)[q],q,HE[q,300*round((W[i][0]+15)/300)]);E[i,r,kd]=B1*a[0]+B2*a[1]
        del Tm
    O=[]
    for i,(w,k,o,t) in enumerate(W):
        B=buoys(w+15);xy=o['q'][:2]-M0
        for m,S in((2,P2),(3,P3)):
            for s in S:
                D=direct(o['T'],B,s)+prior()
                for kd in('none','back','fwd'):
                    if any((i,r,'fwd') not in E or (i,r,'back') not in E for r in s):continue
                    O.append((t,m,('none','back','fwd').index(kd))+region(D if kd=='none' else D+sum(E[i,r,kd] for r in s),xy))
    O=np.array(O,float);T=np.unique(O[:,0]);me=lambda q,f:np.mean([f(q[q[:,0]==t]) for t in np.unique(q[:,0])]);print('places',len(W),'tracks',len(T))
    for m in(2,3):
        for j,kd in enumerate(('none','before click','echoes')):q=O[(O[:,1]==m)&(O[:,2]==j)];print(m,'microphones',f'{kd:13}',f'within 200 m {me(q,lambda v:(v[:,6]<200).mean()):.2f} miss {me(q,lambda v:np.median(v[:,6])):.0f} m area {me(q,lambda v:np.median(v[:,3])):.3f} km2 holds {me(q,lambda v:v[:,4].mean()):.2f} logp {me(q,lambda v:v[:,5].mean()):.2f}')
    np.save(CD+'three.npy',O)
