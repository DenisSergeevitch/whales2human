import sys; from testd import *
STEPNAME=sys.argv[1]; R,E,Q,_=load('fresh'); a,noise=rel(E); LO=int(.208*16000)
Z={}
for p in (0,1,2):
    z=np.load(T/f'beams-{STEPNAME}-{p}.npz'); Z.update({k:z[k] for k in z.files})
n0=next(iter(Z.values())).shape[1]; at=(np.arange(n0)*8-LO)/16.
def X(v,w0,w1): g=(at>=w0)&(at<w1); f=((at>=w0-60)&(at<w0-15))|((at>=w1+15)&(at<w1+60)); return v[...,g].mean(-1)-v[...,f].mean(-1)
def norm(v):  # beams of one train: own background off, by the click of the plain four
    b=np.median(v[:,(at>=-200)&(at<-25)],1); t=(at>=-2.5)&(at<12.5); return np.clip((v-b[:,None])/(v[0,t].max()-b[0]),-1,.05), (v[:,t].max(1)-b)/(v[0,t].max()-b[0]), b/b[0]
def table(n,kind,w0,w1):
    idx=[i for i,r in enumerate(R) if r['recorder']==n and f'{i}.{kind}' in Z]; return idx,np.array([X(norm(Z[f'{i}.{kind}'])[0],w0,w1) for i in idx])
def ask(n,kind,w0,w1,seed=7):
    idx,x=table(n,kind,w0,w1); w=weight(noise[idx]); J=np.random.default_rng(seed).integers(len(w),size=(4000,len(w))); av=lambda v:(np.average(v,weights=w),*np.percentile((v[J]*w[J]).sum(1)/w[J].sum(1),(2.5,97.5)))
    O,U,H,D,C=x[:,0],x[:,1],x[:,2:26].mean(1),x[:,26],x[:,27]; g=dict(O=av(O),U=av(U),H=av(H),UH=av(U-H),down=av(D),caller=av(C)); return g
show=lambda g:' '.join(f"{k} {1e5*v[0]:+.2f} ({1e5*v[1]:+.2f} to {1e5*v[2]:+.2f})" for k,v in g.items())
if __name__=='__main__':
    for n in DUE:
        idx=[i for i,r in enumerate(R) if r['recorder']==n and dbl(r)]; k0='none' if STEPNAME=='power' else 'real'
        q=np.array([np.r_[norm(Z[f'{i}.{k0}'])[1][[1,26,27]],norm(Z[f'{i}.{k0}'])[1][2:26].max()] for i in idx]); b=np.array([np.r_[norm(Z[f'{i}.{k0}'])[2][[1,26,27]],norm(Z[f'{i}.{k0}'])[2][2:26].mean()] for i in idx])
        print(n,len(idx),'trains. Direct click in a beam / plain: up, down, toward the caller, best at the horizon',np.median(q,0).round(2),'| background in the same beams',np.median(b,0).round(2),'| x 1e-5 below')
        if STEPNAME=='power':
            for kind in ('none','up','up80','caller','below'):
                g=ask(n,kind,137,163); print('  ',kind,show(g),'PASSES' if g['U'][1]>0 and g['UH'][1]>0 else 'does not pass')
        else:
            for o,(p,q) in DUE.items(): g=ask(n,'real',p,q); print('   window of',o,show(g),'PASSES' if g['U'][1]>0 and g['UH'][1]>0 else 'does not pass')
