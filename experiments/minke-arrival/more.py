import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,json;from real import *
M,m,P=load();g=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 1);I0,J0,K0,D0=P[:4];TR=M.id
def prep(w):
    t=w.t;o=np.lexsort((t,TR));ts=t[o];tr=TR[o];gap=np.r_[np.nan,np.diff(ts)];gap[np.r_[True,tr[1:]!=tr[:-1]]]=np.nan
    med=np.full(len(ts),np.nan);q=np.stack([np.r_[np.full(k,np.nan),gap[:-k]] for k in(1,2,3)]);sm=np.ones(len(ts),bool)
    sm=np.r_[np.zeros(4,bool),tr[4:]==tr[:-4]];ok=sm&(q>200).all(0)&(q<800).all(0);med[ok]=np.median(q[:,ok],0);slip=gap-med
    first=np.isnan(gap)|(gap>=1200);a,b=np.empty(len(t)),np.empty(len(t),bool);a[o]=slip;b[o]=first;return a,b
def rate(w,I,z,win=(10,30)):
    """seen, due, usable for listeners I round moments z (arrival)"""
    F=lambda q:w.F(I,q);k=(z-c.EDGE>=w.first[I])&(z+c.EDGE<=w.last[I]);k&=F(z+c.EDGE)-F(z-c.EDGE)<8
    return F(z+win[1])-F(z+win[0]),(F(z+300)-F(z+120)+F(z-120)-F(z-300))/360*(win[1]-win[0]),k
def slowJ(w):t=w.t[K0];return w.keep[K0]&(w.F(J0,t+c.EDGE)-w.F(J0,t-c.EDGE)<8)
def rng(o,e,day,n=1000):
    u,k=np.unique(day,return_inverse=True);a=np.stack([np.bincount(k,x,len(u)) for x in o]);b=np.stack([np.bincount(k,x,len(u)) for x in e]);W=np.random.default_rng(5).multinomial(len(u),np.full(len(u),1/len(u)),n);r=(W@a.T)/np.maximum(W@b.T,1e-9);return a.sum(1)/b.sum(1),r
def B(w):
    sl,fi=prep(w);z=w.t[K0]+D0/1.5;S=slowJ(w);out={}
    for nm,a,b in(('early',-200,-60),('late',60,200)):
        s=sl[K0];q=S&(s>a)&(s<b);o1,e1,k1=rate(w,I0[q],z[q]);o2,e2,k2=rate(w,I0[q],z[q]-s[q]);k=k1&k2
        r,bs=rng([o1[k],o2[k]],[e1[k],e2[k]],z[q][k]//86400);d=bs[:,0]-bs[:,1];out[nm]=[int(k.sum()),*r.round(3),*np.quantile(d,[.025,.975]).round(3),*np.quantile(bs[:,0],[.025,.975]).round(3),*np.quantile(bs[:,1],[.025,.975]).round(3)]
    q=S&fi[K0];o,e,k=rate(w,I0[q],z[q]);r,bs=rng([o[k]],[e[k]],z[q][k]//86400);out['first call']=[int(k.sum()),r[0].round(3),*np.quantile(bs[:,0],[.025,.975]).round(3)]
    o,e,k=rate(w,I0[S],z[S]);i=I0[S][k];O=np.bincount(i,o[k],len(M.n));E=np.bincount(i,e[k],len(M.n));t=E>=5;out['whales']=[int(t.sum()),float((O<E)[t].mean().round(3)),float(np.median((O/np.maximum(E,1e-9))[t]).round(3))]
    return out
def sm(x):return 1/(1+np.exp(-x))
U=np.arange(1,100,2.);ON=np.arange(10,62,1.);OFF=np.arange(30,96,2.)
def edges(H):
    """H: 7 x len(U) ratio; start and end of quiet per distance"""
    r=[]
    for h in H:
        best=(1e9,0,0)
        for a in ON:
            for b in OFF:
                if b<a+8:continue
                X=XX[(a,b)];co=X[1]@h;s=((h-X[0]@co)**2).sum()
                if co[1]>0 and co[2]>0 and s<best[0]:best=(s,a,b)
        r.append(best[1:])
    r=np.array(r);D=12.5+5*np.arange(7);return r,np.polyfit(D,r[:,0],1)[0],np.polyfit(D,r[:,1],1)[0]
def Afit(w,boot):
    global XX;XX={}
    for a in ON:
        for b in OFF:
            if b>=a+8:X=np.stack([np.ones(len(U)),-sm((U-a)/2),sm((U-b)/4)],1);XX[(a,b)]=(X,np.linalg.pinv(X))
    t=w.t[K0];S=slowJ(w);I,D,t=I0[S],D0[S],t[S];_,e,k=rate(w,I,t);I,D,t,e=I[k],D[k],t[k],e[k]/20*2;q=np.diff(w.F(I[:,None],t[:,None]+np.arange(0,101,2.)[None]),axis=1)
    u,dk=np.unique(t//86400,return_inverse=True);b=((D-10)//5).astype(int).clip(0,6);O=np.zeros((len(u),7,50));E=np.zeros((len(u),7));np.add.at(O,(dk,b),q);np.add.at(E,(dk,b),e)
    r,x,y=edges(O.sum(0)/E.sum(0)[:,None]);bs=[]
    for _ in range(boot):i=g.integers(0,len(u),len(u));bs.append(edges(O[i].sum(0)/E[i].sum(0)[:,None])[1:])
    return r,x,y,bs
if __name__=='__main__':
    k=sys.argv[1]
    if k=='A':r,x,y,b=Afit(m,40);print(json.dumps(dict(edges=r.tolist(),start=x,end=y,boot=np.array(b).tolist())))
    elif k=='Aw':
        for z in range(4):
            w=world(M,P,'listens',np.random.default_rng(70+10*int(sys.argv[2])+z));r,x,y,_=Afit(w,0);print(json.dumps(dict(start=x,end=y)))
    elif k=='BCD':print(json.dumps(B(m)))
    else:
        for z in range(10):print(json.dumps(dict(k=k,**B(world(M,P,k,np.random.default_rng(900+100*int(sys.argv[2])+z))))))
