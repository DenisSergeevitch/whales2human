"""Chosen after the score: harsher worlds that contain no listening."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys;from real import *
K={'louder only':dict(reach=99,need=8,louder=True,a=2.2),'reach 30 km':dict(reach=30,need=8,a=2.2),'needs 24 recorders':dict(reach=99,need=24,a=1.8),'needs 4 recorders':dict(reach=99,need=4,a=2.2),'deep fault':dict(reach=99,need=8,a=2.2)}
M,m,P=load();k=sys.argv[1]
for z in range(int(sys.argv[2])):
    g=np.random.default_rng(500+z);w=c.Now(M,c.shifts(M,g))
    if k in K:
        a=dict(K[k]);w=c.fault(P,w,w,g,np.minimum(SHAPE*a.pop('a'),1),1.,c.KM,a.pop('reach'),a.pop('need'),slow=True,**a)[0]
    elif k=='deep same moment':w=c.hush((*P[:4],np.full(len(P[0]),27.5)),w,w,g,SHAPE*1.8,1.,c.KM,late=True,slow=True,clock='recorders')[0]
    elif k=='deep listening':w=c.hush(P,w,w,g,SHAPE*1.8,1.,c.KM,late=True,slow=True)[0]
    elif k=='noisy minutes':w=c.noisy(w,w,g)[0]
    _,(A,B)=table(P,w);f=lambda T:(T[0].sum(0),T[1].sum(0));x,y=summ(*f(A)),summ(*f(B))
    print(k,'| ratio %.2f | all s %.2f gain %.0f whale-rec %.0f | pair s %.2f gain %.0f whale-rec %.0f'%(A[0].sum()/(A[1].sum()*NU),x['s'],x['gain'],x['whale_minus_recorders'],y['s'],y['gain'],y['whale_minus_recorders']),flush=True)
