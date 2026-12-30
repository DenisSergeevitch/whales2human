"""ladder.py : the same places with three click lists. Development on used sound (11 January)."""
from whale2 import *;from whale2_merge import groups
import copy
if __name__=='__main__':
    L=pickle.load(open(CD+'jan11_pairs.pkl','rb'));tr=pickle.load(open(CD+'jan11_truth.pkl','rb'));g=groups(tr['Tr']);R={w:O for w,_,O in tr['R']};V={'two':[], 'confirmed':[], 'four':[]}
    for l in L:
        o=R[l['w']][l['k']];a=l['a'];ok=np.abs(l['T'][:,a][:,None]-o['T'][:,a][None]).min(1)<5e-4
        for n,T in(('two',l['T']),('confirmed',l['T'][ok]),('four',o['T'])):V[n].append({**l,'T':T})
    J=[(n,i,j,kd) for n in V for i in range(len(L)) for j in(0,1) for kd in('fwd','back')]
    with ProcessPoolExecutor(8) as p:
        X=dict(zip(J,p.map(prep,[((V[n][i]['w'],V[n][i]['k'],(V[n][i]['a'],V[n][i]['b'])[j],dict(T=V[n][i]['T'],q=V[n][i]['q'])),kd=='fwd') for n,i,j,kd in J],chunksize=8)));HE=dict(p.map(geo,sorted({(r,300*round((l['w']+15)/300)) for l in L for r in(l['a'],l['b'])})))
    pickle.dump((V,X,HE),open(CD+'ladder_x.pkl','wb'));E={}
    for q in range(4):
        Tm=templates(DEP[q])
        for (n,i,j,kd),x in X.items():
            l=V[n][i];r=(l['a'],l['b'])[j]
            if r==q and x is not None:E[n,i,j,kd]=late_early(x['t'],x['m'],Tm,buoys(l['w']+15)[r],r,HE[r,300*round((l['w']+15)/300)])
        del Tm
    res={}
    for n in V:
        for i,l in enumerate(V[n]):
            if not all((n,i,j,k) in E for j in(0,1) for k in('fwd','back')):continue
            D=direct(l['T'],buoys(l['w']+15),(l['a'],l['b']))+prior();b=region(D,l['xy'])
            for k in('fwd','back'):res.setdefault((n,k),[]).append((g[l['tr']],P2.index((l['a'],l['b'])))+b+region(D+sum(B1*E[n,i,j,k][0]+B2*E[n,i,j,k][1] for j in(0,1)),l['xy'])+(i,))
    pickle.dump(res,open(CD+'ladder.pkl','wb'));me=lambda o,f:np.mean([f(o[o[:,0]==t]) for t in np.unique(o[:,0])])
    for (n,k),o in res.items():o=np.array(o,float);print(f'{n:10}{k:5} cases {len(o)} area {me(o,lambda q:np.exp(np.median(np.log(q[:,6]/q[:,2])))):.2f} holds {me(o,lambda q:q[:,7].mean()):.2f} logp {me(o,lambda q:(q[:,8]-q[:,4]).mean()):+.2f} off {me(o,lambda q:np.median(q[:,9])):.0f} (alone {me(o,lambda q:np.median(q[:,5])):.0f}) within 200 m {me(o,lambda q:(q[:,9]<200).mean()):.2f}')
