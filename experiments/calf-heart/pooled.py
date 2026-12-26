"""not part of the vote: the self-likeness of the envelope averaged over ALL still windows of a tag, against the same windows dealt anew"""
import sys; from heart import *; import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tags=sys.argv[1:]; f,ax=plt.subplots(1,len(tags),figsize=(6*len(tags),4.5),squeeze=False)
for a,t in zip(ax[0],tags):
    r=json.load(open('results/%s.json'%t)); E_={}; rng=np.random.default_rng(1); w=[]
    for n,s,h,l,d in r['W']:
        if n not in E_: E_[n]=envelope(load('sens/'+n+'.npz')[0])
        i=int(round(s*E)); w.append(E_[n][i:i+WIN*E])
    c=lambda v: likeness(np.clip(v,*np.quantile(v,[.02,.95])),7)[:141]
    m=np.mean([c(v) for v in w],0); N=np.array([np.mean([c(deal(v,rng)) for v in w],0) for _ in range(200)]); x=np.arange(141)/E; k=np.arange(26,81); j=k[np.argmax(m[k])]; top=N[:,k].max(1)
    print(t,'windows',len(w),'mean curve peaks at %.2f s (%.1f a minute), height %.3f; dealt: median %.3f most %.3f; at half the period %.3f, at twice %.3f'%(j/E,60*E/j,m[j],np.median(top),top.max(),m[j//2],m[min(140,2*j)]))
    a.plot(x,m); a.fill_between(x,*np.quantile(N,[.005,.995],0),alpha=.3); a.set_ylim(-.3,.5); a.set_title(t); a.grid()
plt.tight_layout(); plt.savefig('pooled.png',dpi=60)
