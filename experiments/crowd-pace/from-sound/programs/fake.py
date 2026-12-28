"""A test of score.py on made-up numbers with a known bias: no sound, no mix"""
import pickle,sys,numpy as np
bias,loss=float(sys.argv[1]),float(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); n1=105
for r in ('384','705'):
    U={};M=[]; w=lambda y,u=.03:dict(interval=float(np.exp(y)),uneven=u)
    for i in range(n1): U[f'L{i}']=dict(noise=-80.,whales=[w(-.5+.27*rng.normal())])
    for g,(lo,hi) in {'0':(0,0),'1':(1,1),'2-3':(2,3),'4-7':(4,7)}.items():
        for j in range(40): U[f'H{g}.{j}']=dict(noise=-80.,whales=[w(-.5+.27*rng.normal()) for _ in range(rng.integers(lo,hi+1))])
    P=np.clip(rng.normal(.8,.25,n1),0,1)
    for i in range(n1):
        y=np.log(U[f'L{i}']['whales'][0]['interval'])
        for g in ('0','1','2-3','4-7'):
            for j in rng.choice(40,rng.integers(5,22),replace=False):
                h=U[f'H{g}.{j}']; T=[dict(w(np.log(v['interval'])),which=f'host{q}') for q,v in enumerate(h['whales']) if rng.random()<.8]; n=len(T)
                if rng.random()<P[i]-loss*(y+.5)*np.log2(1+n): T.append(dict(w(y+bias*np.log2(1+n)),which='planted'))
                M.append(dict(mix=len(M),lone=f'L{i}',host=f'H{g}.{j}',group=g,noise=-77.,tracks=T))
    pickle.dump(dict(cal=0,rec=U),open(f'{r}.pkl','wb')); pickle.dump(M,open(f'mixes-{r}.pkl','wb'))
