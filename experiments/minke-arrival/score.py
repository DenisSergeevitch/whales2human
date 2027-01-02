import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,json;from real import *
part=sys.argv[1];M,m,P=load();days,(A,B)=table(P,m);f=lambda T,i=slice(None):(T[0][i].sum(0),T[1][i].sum(0))
if part=='main':
    for nm,T in(('all',A),('one call, two listeners',B)):print(nm,T[2],'cases, seen/due',round(float(T[0].sum()/(T[1].sum()*NU)),3),json.dumps(summ(*f(T))))
    y=np.array([(lambda z:int(z[:4])+(int(z[5:7])>=8))(str(np.datetime64(int(d),'D'))) for d in days])
    for u in np.unique(y):print('winter ending',u,(y==u).sum(),'days',json.dumps(summ(*f(A,y==u))))
    O,W=f(A);O=O.reshape(ND,NE,NU).sum(1);W=W.reshape(ND,NE).sum(1)
    for i in range(ND):print(f'{10+5*i}-{15+5*i} km, 6-s steps after the call:',(O[i].reshape(-1,2).sum(1)/(2*W[i])).round(2))
else:
    T=dict(a=A,b=B)[part[0]];g=np.random.default_rng(int(part[1:]));s=[]
    for _ in range(50):i=g.integers(0,len(days),len(days));r=summ(*f(T,i));s.append((r['s'],r['whale_minus_recorders']))
    print(json.dumps([part[0],s]))
