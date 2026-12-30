import pickle,numpy as np
import os;CD=os.environ.get('ECHO_DATA','data')+'/';r=np.random.default_rng(0)
for n in('two','confirmed','four'):
    O=pickle.load(open(CD+f'mirror_{n}.pkl','rb'));D={(o['i'],o['k']):o for o in O};I=[i for i in range(108) if (i,'fwd') in D and (i,'back') in D];t=np.array([D[i,'fwd']['t'] for i in I]);T=np.unique(t);h=lambda o:min(o['off'],o['offm'])<200
    d=np.array([h(D[i,'fwd'])-h(D[i,'back']) for i in I],float);v=np.array([d[t==k].mean() for k in T]);q=[v[r.integers(len(v),size=len(v))].mean() for _ in range(5000)]
    print(n,'gain over control, whale or mirror within 200 m %.2f'%v.mean(),'95%',np.quantile(q,[.025,.975]).round(2),'tracks better/same/worse',(v>0).sum(),(v==0).sum(),(v<0).sum(),'lowest without one %.2f'%min(np.delete(v,i).mean() for i in range(len(v))))
    m=[(D[i,'fwd']['off']<200) for i in I if h(D[i,'fwd']) and D[i,'fwd']['sep']>400];print('   right side when mirror is over 400 m away: %d of %d'%(sum(m),len(m)))
