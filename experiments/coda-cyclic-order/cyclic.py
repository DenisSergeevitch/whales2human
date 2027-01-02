"""Frozen conditional order test. Emits only corpus-level aggregates."""
import hashlib,math,sys,itertools,json,collections
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import logsumexp
import prior_eligibility as old
PLAN='1899fafeeea0d1961f550f3619b5d91a5920a312cefcf41c5201c4e9be03a601'
PRIOR='a1de77683a7683248a9296ac1e709d5ce81bc91530a7b328c5cb5b9e184f83ef'
ELIGIBILITY='c49144ba4bf3ed229db6dbe687ba3e5893d780d4b4c302b07f5d7943b489f15c'
P=list(itertools.permutations(range(4)));PI=np.array(P);idx={p:i for i,p in enumerate(P)}
rot=[tuple(np.roll(np.arange(4),-i)) for i in range(4)]
revrot=[tuple(3-np.array(r)) for r in rot]
groups={'linear':[P[0]],'C4':rot,'D4':rot+revrot,'S4':P}
maps={k:np.array([[idx[tuple(p[r] for r in g)] for g in gs] for p in P]) for k,gs in groups.items()}
def sha(text):return hashlib.sha256(text).hexdigest()
def features(vals):
 a=np.array(vals,float)
 l=np.log(a);l-=l.mean(axis=1,keepdims=True)
 T=np.array([math.fsum(r) for r in a])
 return l,np.log(T)
def fit(train):
 l,t=features(train);s=float(np.sqrt((l*l).sum(axis=1).mean()/3));st=float(t.std());s=s or 1.;st=st or 1.
 return np.column_stack((l/s,t/st)),s,st
def probs(logK):
 out={}
 for name,m in maps.items():
  g=logsumexp(logK[:,m],axis=2)-math.log(m.shape[1])
  q=g-logsumexp(g,axis=1,keepdims=True)
  assert np.allclose(logsumexp(g,axis=1),logsumexp(logK,axis=1),atol=1e-10)
  assert np.allclose(np.exp(q).sum(1),1)
  assert np.allclose(q[:,m],q[:,:,None],atol=1e-10)
  assert np.all((q+math.log(24)).mean(axis=1)<=1e-10)
  if name=='S4':assert np.allclose(q,-math.log(24),atol=1e-10)
  out[name]=(q+math.log(24))/math.log(2)
 return out
def process(g,train,s,st):
 l,t=features(g)
 # Permute the four existing centered log gaps only; each candidate has identical T.
 l=l[:,PI]/s;t=np.broadcast_to(t[:,None,None]/st,(len(g),24,1))
 query=np.concatenate((l,t),axis=2).reshape(-1,5)
 K=logsumexp(-cdist(query,train,'sqeuclidean')/(2*.35**2),axis=1)-math.log(len(train))
 score=probs(K.reshape(len(g),24))
 for rows,vals0 in zip(g,l):
  assert len(rows)==4 and np.isfinite(rows).all() if isinstance(rows,np.ndarray) else len(rows)==4
 return score
def synth():
 tr=[(.12,.25,.31,.16),(.12,.11,.17,.13),(.15,.14,.13,.12)]
 k,s,t=fit(tr);g=np.array([(.2,.3,.4,.5),(.1,.2,.2,.1),(.1,.1,.1,.1)])
 result=process(g,k,s,t)
 # Repeated values of a permutation give exactly identical data; output probabilities equal.
 for name,r in result.items():
  for i,v in enumerate(g):
   for j,p in enumerate(P):
    for jj,pp in enumerate(P):
     if tuple(v[list(p)])==tuple(v[list(pp)]):assert abs(r[i,j]-r[i,jj])<1e-10
 assert np.max(np.abs(probs(np.zeros((2,24)))['C4']))<1e-12
 assert len(set(tuple(g[0,list(p)]) for p in P))==24
 assert len(set(tuple(g[0,list(r)]) for r in rot))==4
 assert tuple(g[0][::-1]) not in {tuple(g[0,list(r)]) for r in rot}
def pac_split(data):
 train=[];held={};ntr=0
 for d,v in sorted(data.items()):
  if int.from_bytes(hashlib.sha256(('w2h-support-v1:'+d).encode()).digest()[:8],'big')%2:held[d]=v
  else:
   ntr+=1
   order=sorted(range(len(v)),key=lambda i:(sha(('w2h-support-cap-v1:'+d+':'+str(i)).encode()),i))[:100]
   train.extend(v[i] for i in sorted(order))
 return train,held,ntr
def orbit_stats(held):
 counts=collections.Counter();n=0
 for v in held.values():
  for x in v:
   g=np.array(x);n+=1
   counts['unique_perm_sum']+=len({tuple(g[list(p)]) for p in P})
   c={tuple(g[list(r)]) for r in rot};dd={tuple(g[list(r)]) for r in rot+revrot}
   counts['C4_orbit_sum']+=len(c);counts['D4_orbit_sum']+=len(dd)
   counts['reversal_in_C4_n']+=int(tuple(g[::-1]) in c)
   counts['duplicate_gap_n']+=int(len(set(g))<4)
 return {'n':n,'mean_unique_perm':counts['unique_perm_sum']/n,'mean_C4_orbit':counts['C4_orbit_sum']/n,'mean_D4_orbit':counts['D4_orbit_sum']/n,
   'reversal_in_C4_n':counts['reversal_in_C4_n'],'duplicate_gap_n':counts['duplicate_gap_n']}
def boot(d,x,q=(.025,.975)):
 n=len(d);ii=np.random.Generator(np.random.PCG64(42031)).integers(0,n,(10000,n))
 v=np.array(x);yr=np.array([x[:4] for x in d]);uy=set(yr)
 return {'mean':float(v.mean()),'ci':np.quantile(v[ii].mean(1),q).tolist(),
 'n_positive_dates':int(sum(v>1e-10)),
 'omit_day':[float(np.min((v.sum()-v)/(n-1))),float(np.max((v.sum()-v)/(n-1)))],
 'omit_year':[min(float(np.mean(v[yr!=y])) for y in uy),max(float(np.mean(v[yr!=y])) for y in uy)] if len(uy)>1 else None}
def run(train,held,td):
 n=sum(map(len,held.values()));assert n>=200 and len(held)>=8 and len(train)>=100
 t,ss,st=fit(train);scores={k:{} for k in groups}
 exact={tuple(r) for r in train};back={tuple(r[::-1]) for r in train}
 r={'train_n':len(train),'train_dates':td,'held_n':n,'held_dates':len(held),
 'held_exact_with_train':sum(tuple(g) in exact for v in held.values() for g in v),
 'held_reversed_with_train':sum(tuple(g) in back for v in held.values() for g in v),
 'orbit_diagnostics':orbit_stats(held)}
 for d,g in sorted(held.items()):
  pieces={k:[] for k in groups}
  for i in range(0,len(g),64):
   q=process(np.array(g[i:i+64]),t,ss,st)
   for k,v in q.items():pieces[k].append(v)
  for k,blocks in pieces.items():
   x=np.concatenate(blocks);assert len(x)==len(g)
   scores[k][d]={'native':float(x[:,0].mean()),'null':float(x.mean()),'excess':float((x[:,0]-x.mean(axis=1)).mean()),
                'negative_n':int(sum(x[:,0]<-1e-10)),'negative_fraction':float(np.mean(x[:,0]<-1e-10))}
 days=list(scores['linear']);r['models']={}
 for k,s in scores.items():
  r['models'][k]={v:boot(days,[x[v] for x in s.values()]) for v in ('native','null','excess')}
  r['models'][k]['negative_n']=sum(x['negative_n'] for x in s.values())
  r['models'][k]['negative_date_mean']=float(np.mean([x['negative_fraction'] for x in s.values()]))
 cyc=r['models']['C4'];r['cyclic_recurrence']=bool(cyc['native']['mean']>=.05 and cyc['native']['ci'][0]>0 and cyc['native']['n_positive_dates']/len(days)>=2/3 and cyc['excess']['mean']>0)
 r['paired']={}
 for k in ('linear','D4'):
  r['paired']['C4_minus_'+k]=boot(days,[scores['C4'][d]['native']-scores[k][d]['native'] for d in days],(.00625,.99375))
 return r
def main(data):
 assert sha(Path('protocol/CYCLIC-ORDER.md').read_bytes())==PLAN
 assert sha(Path('prior_eligibility.py').read_bytes())==ELIGIBILITY
 synth()
 t,a,ad=old.dom(Path(data)/'DominicaCodas.csv')
 p,_=old.pac(Path(data)/'ETP.xlsx',Path(data)/'times.csv')
 pt,ph,pd=pac_split(p)
 assert len(t)==2723 and len(ad)==65 and len(a)==14 and sum(map(len,a.values()))==2993
 assert len(pt)==601 and pd==22 and len(ph)==26 and sum(map(len,ph.values()))==3140
 r={'A':run(t,a,len(ad)),'P':run(pt,ph,pd)}
 gate=all(v['cyclic_recurrence'] for v in r.values())
 compare={k:all(v['paired'][k]['mean']>=.02 and v['paired'][k]['ci'][0]>0 for v in r.values()) for k in ('C4_minus_linear','C4_minus_D4')}
 return {'plan_sha256':PLAN,'prior_scales_sha256':PRIOR,'source_pins':[old.PIN_DOM,old.PIN_PAC,old.PIN_MAP],
         'bandwidth':.35,'corpora':r,'primary_cyclic_recurrence':gate,'predeclared_advantage':compare}
if __name__=='__main__':print(json.dumps(main(sys.argv[1] if len(sys.argv)>1 else '../geometry-support/data'),indent=2,sort_keys=True))
