"""Blind independent written-spec cyclic conditional KDE replay. Emits aggregates only."""
from pathlib import Path
import collections as C, csv, datetime as dt, hashlib, math,json,sys,itertools
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import logsumexp
import openpyxl
def checked(path,h):
 p=Path(path);assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 return p
dom=checked(sys.argv[1],"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
etp=checked(sys.argv[2],"c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e")
mp=checked(sys.argv[3],"8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
hashkey=lambda x: hashlib.sha256(x.encode()).digest()
def good(g,rest):
 try:g=tuple(float(z)for z in g);rest=tuple(float(z)if z not in (None,'')else 0 for z in rest)
 except:return None
 return g if len(g)==4 and all(math.isfinite(x)and x>=.001 for x in g)and not any(rest) else None
def domsplit():
 rows=list(csv.DictReader(dom.open(encoding='utf-8-sig')));u=C.Counter(r['codaNUM2018']for r in rows);d=C.defaultdict(list)
 for r in rows:
  if int(r['nClicks'])!=5 or u[r['codaNUM2018']]!=1:continue
  ar=good([r['ICI'+str(i)]for i in range(1,5)],[r['ICI'+str(i)]for i in range(5,10)])
  if ar is None:continue
  date=dt.datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
  d[date].append((r['codaNUM2018'],ar))
 train={k:[a for i,a in sorted(v,key=lambda row:(hashkey(row[0]),row[0]))[:100]]for k,v in sorted(d.items())if len(v)>=10 and 2005<=int(k[:4])<=2012}
 test={k:[a for _,a in v]for k,v in sorted(d.items())if len(v)>=10 and 2014<=int(k[:4])<=2016}
 assert len(train)==65 and len(test)==14 and sum(map(len,train.values()))==2723 and sum(map(len,test.values()))==2993
 return train,test
def pacsplit():
 audit=list(csv.DictReader(mp.open()));assert len(audit)==16219
 bad={r['time'][:10]for r in audit if r['gaps']=='doubled'};assert len(bad)==31
 ak=C.defaultdict(list)
 for r in audit:ak[(r['coda_number'].strip(),r['time'].strip())].append(r)
 wb=openpyxl.load_workbook(etp,read_only=True,data_only=True);v=wb['FullData'].values;next(v)
 rows=list(v)
 def key(i,t):
  if isinstance(i,int):i=str(i)
  elif isinstance(i,float)and math.isfinite(i)and i.is_integer():i=str(int(i))
  elif isinstance(i,str)and i.strip():i=i.strip()
  else:raise ValueError('bad id')
  if isinstance(t,str):t=dt.datetime.strptime(t,'%m/%d/%Y %H:%M:%S')
  return i,t.isoformat(sep=' ',timespec='seconds')
 du=C.Counter(key(x[0],x[1])for x in rows);first=C.defaultdict(list)
 for x in rows:
  if x[4]!=5:continue
  g=good(x[6:10],x[10:17]);k=key(x[0],x[1]);date=k[1][:10]
  if g is None or du[k]!=1 or len(ak.get(k,[]))!=1 or date in bad or int(date[:4])>=2013:continue
  z=ak[k][0]
  if z['gaps']!='same' or z['note']!='' or z['step_s']!='1':continue
  first[date].append((k[1],k[0],g))
 kept={}
 for date,rr in sorted(first.items()):
  aa=[]
  for t,i,g in sorted(rr):
   tt=dt.datetime.fromisoformat(t);recent=[(w,a)for w,a in aa if (tt-w).total_seconds()<=2]
   if any(all(abs(u-v)<=.001+1e-12 for u,v in zip(g,a))for ts,a in recent):continue
   aa.append((tt,g))
  if len(aa)>=10:kept[date]=[g for ts,g in aa]
 assert len(kept)==48 and sum(map(len,kept.values()))==4190
 train={};test={}
 for d,aa in kept.items():
  if int.from_bytes(hashkey('w2h-support-v1:'+d)[:8],'big')%2==0:
   ix=sorted(range(len(aa)),key=lambda i:(hashkey('w2h-support-cap-v1:'+d+':'+str(i)),i))[:100]
   train[d]=[aa[i]for i in ix]
  else:test[d]=aa
 assert len(train)==22 and len(test)==26 and sum(map(len,train.values()))==601 and sum(map(len,test.values()))==3140
 return train,test
PERMS=list(itertools.permutations(range(4)));idx={v:i for i,v in enumerate(PERMS)};P=np.array(PERMS);Gnames=['linear','C4','D4','S4']
rot=lambda p:[p[i:]+p[:i]for i in range(4)]
GROUPS=[np.array([[idx[p]]for p in PERMS]),np.array([[idx[q]for q in rot(p)]for p in PERMS]),np.array([[idx[q]for q in rot(p)+rot(p[::-1])]for p in PERMS]),np.tile(np.arange(24),(24,1))]
def normalized(logk):
 """logk shape (events,24); group's density sums/24 common, output normalized log2 gains."""
 results=[]
 for g in GROUPS:
  dens=logsumexp(logk[:,g],axis=2)-math.log(g.shape[1])
  assert np.allclose(logsumexp(dens,axis=1),logsumexp(logk,axis=1),atol=1e-10,rtol=0)
  lg=(dens-logsumexp(dens,axis=1)[:,None]+math.log(24))/math.log(2)
  assert np.allclose(np.exp2(lg).mean(axis=1),1,atol=1e-10,rtol=0)
  assert np.max(lg.mean(axis=1))<=1e-10
  results.append(lg)
 assert np.max(abs(results[-1]))<=1e-10
 return results
def vec(A):
 A=np.asarray(A,float);t=np.array([math.fsum(r)for r in A]);l=np.log(A);l-=l.mean(axis=1)[:,None]
 assert np.all(np.isfinite(l))and np.all(t>0)
 return np.column_stack((l,np.log(t)))
def invariant_check():
 rng=np.random.default_rng(42);k=rng.normal(size=(11,24));a=normalized(k)
 for i in range(24):
  assert np.allclose(a[1][:,GROUPS[1][i]],a[1][:,i,None])
  assert np.allclose(a[2][:,GROUPS[2][i]],a[2][:,i,None])
 assert np.allclose(normalized(np.zeros((1,24))),0)
 tied=np.array([.15,.22,.15,.22]);perm=tied[P];key=vec(perm);k=-np.sum(key**2*np.arange(1,6),axis=1);a=normalized(k[None,:])
 for i,p in enumerate(perm):
  j=[j for j,q in enumerate(perm)if np.array_equal(p,q) ];assert all(np.allclose(x[:,j],x[:,i,None],atol=1e-10)for x in a)
class Density:
 def __init__(self,C0):
  a=vec(C0);s=np.sqrt(np.mean(np.sum(a[:,:4]**2,axis=1))/3);t=a[:,4].std(ddof=0);self.scaler=np.array([s or 1.]*4+[t or 1.]);self.data=a/self.scaler
 def __call__(self,A):
  n0=len(A);pn=np.asarray(A,float)[:,P].reshape(n0*24,4);f=vec(pn)/self.scaler;d=cdist(f,self.data,'sqeuclidean');logk=(logsumexp(-d/(2*.35**2),axis=1)-math.log(len(self.data))).reshape(n0,24)
  gs=normalized(logk);assert all(np.all(np.isfinite(x))for x in gs)
  return np.stack([np.column_stack((x[:,0],x.mean(axis=1),x[:,0]-x.mean(axis=1)))for x in gs],axis=1)
def ci(X,q=(.025,.975)):
 ix=np.random.default_rng(42031).choice(len(X),size=(10000,len(X)));m=X[ix].mean(axis=1);return np.quantile(m,q).tolist()
def calc(train,test):
 A=np.array([g for v in train.values()for g in v]);density=Density(A);xt={tuple(g)for g in A};yh={g for rs in test.values()for g in rs};event_stats=C.Counter();vdate={};undates={};all_n=0
 for d,rs in test.items():
  arr=np.concatenate([density(rs[i:i+32])for i in range(0,len(rs),32)],axis=0);vdate[d]=arr.mean(axis=0).tolist();undates[d]=((arr[:,:,0]<-1e-10).sum(axis=0)/len(rs)).tolist()
  all_n+=len(rs)
  for g in rs:
   r=tuple(g);k={tuple(r[i]for i in p)for p in PERMS};c4={tuple(r[i]for i in p)for p in rot(tuple(range(4)))};d4=c4|{tuple(r[i]for i in p)for p in rot(tuple(reversed(range(4))))}
   event_stats['distinct_perm_sum']+=len(k);event_stats['C4_orbit_sum']+=len(c4);event_stats['D4_orbit_sum']+=len(d4);event_stats['reverse_in_C4']+=r[::-1]in c4;event_stats['duplicate_gap_rows']+=len(set(r))<4
  for i,name in enumerate(Gnames):event_stats['negative_'+name]+=int(np.sum(arr[:,i,0]<-1e-10))
 X=np.array(list(vdate.values()));summary={};years=np.array([d[:4]for d in vdate]);ud=np.array(list(undates.values()))
 for i,name in enumerate(Gnames):
  D=X[:,i,0];M=X[:,i,:];ly=np.array([D[years!=y].mean()for y in sorted(set(years))if (years!=y).any()]);ld=np.array([(D.sum()-x)/(len(D)-1)for x in D])
  summary[name]=dict(means=M.mean(axis=0).tolist(),ci_L=ci(D),ci_N=ci(M[:,1]),ci_native_minus_null=ci(M[:,2]),positive_dates=int(np.sum(D>1e-10)),negative_event_fraction=event_stats['negative_'+name]/all_n,negative_date_equal_fraction=float(ud[:,i].mean()),LODO=[float(ld.min()),float(ld.max())],LOYO=[float(ly.min()),float(ly.max())])
 contrast={}
 for name,i in [('C4-linear',0),('C4-D4',2)]:
  D=X[:,1,0]-X[:,i,0];contrast[name]=dict(mean=float(D.mean()),ci_9875=ci(D,(.00625,.99375)))
 return dict(train_dates=len(train),test_dates=len(test),train_n=len(A),test_n=all_n,summary=summary,contrast=contrast,events=dict(event_stats),train_test_exact_distinct=len(xt&yh),train_test_reversed_distinct=len(xt&{x[::-1]for x in yh}),date_metrics=vdate)
def main():
 invariant_check()
 out={name:calc(*reader())for name,reader in [('dom',domsplit),('pac',pacsplit)]}
 decision={}
 for k,q in out.items():
  s=q['summary']['C4'];decision[k]=bool(s['means'][0]>=.05 and s['ci_L'][0]>0 and s['positive_dates']/q['test_dates']>=2/3 and s['means'][2]>0)
 for v in out.values():v.pop('date_metrics',None)
 print(json.dumps(dict(plan_sha='1899fafeeea0d1961f550f3619b5d91a5920a312cefcf41c5201c4e9be03a601',scored=out,cyclic_recurrence=decision,consistent=all(decision.values())),indent=2))
if __name__=='__main__':main()
