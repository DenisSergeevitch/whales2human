"""Third check: manual MATLAB and OOXML, enumerate physically consecutive tuples from each trace, no tree; enumerate EVERY distance including all negatives."""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent/'support'))
from native_dates import historical_dates
from native_mat import read
def same_trace(w,e,n):
 t=np.asarray(w['CLclean']).ravel();p=np.asarray(w['echo_per_click']).ravel();ids={float(v):j for j,v in enumerate(t)}; reg=set(map(float,np.atleast_1d(w['CLreg'])))
 if len(p)==1 and not np.isfinite(p).all():return []
 lookup=set()
 for r in e['prey_interpol']:
  if not np.isfinite(r).all():continue
  js=sorted(ids[float(v)] for v in np.atleast_2d(r)[:,0])
  for k in range(len(js)-n+1):
   if js[k+n-1]==js[k]+n-1 and len(set(js[k:k+n]))==n:lookup.add(js[k])
 bz=[(float(l),float(h)) for l,h in zip(np.atleast_1d(w['buzz_start']),np.atleast_1d(w['buzz_end']))if np.isfinite(l) and np.isfinite(h)]
 out=[]
 for k in sorted(lookup):
  z=t[k:k+n];q=[round(float(v)*1e7)for v in z];gap=np.diff(q)
  if min(gap)<200000 or max(gap)>20000000:continue
  if not all(float(a)in reg for a in z) or not np.all(p[k:k+n]>0):continue
  if any(l<=z[-1]and h>=z[0]for l,h in bz):continue
  out.append([float(v)/1e7 for v in gap])
 return out
def calc(Q,train,l,u):
 yes=[];dist=[]
 for i in range(0,len(Q),96):
  ds=cdist(Q[i:i+96],train,metric='sqeuclidean');sel=np.argpartition(ds,7,axis=1)[:,:8];sqs=np.take_along_axis(ds,sel,axis=1);sel=np.take_along_axis(sel,np.argsort(sqs,axis=1),axis=1);v=np.take_along_axis(ds,sel,axis=1)
  for j in np.flatnonzero(np.isclose(np.sqrt(v[:,6]),np.sqrt(v[:,7]),rtol=1e-12,atol=1e-14)):sel[j]=np.argsort(ds[j],kind='stable')[:8]
  near=sel[:,:7];yes.extend(np.all(l[near],axis=1)&np.any(u[near]!=u[near][:,:1],axis=1));dist.extend(np.sqrt(v[:,6]))
 return np.array(yes,bool),np.array(dist)
def run(wb,folder):
 W=read(folder/'sw17_196a_data.mat',{'CLclean','CLreg','buzz_start','buzz_end','echo_per_click','dive_no'});E=read(folder/'sw17_196a_echo.mat',{'prey_interpol','dive_no'});ref=historical_dates(wb);out={}
 for n in (3,4,5):
  examples=[]
  for w,e in zip(W,E):
   assert w['dive_no']==e['dive_no'];examples.extend(same_trace(w,e,n))
  q0=np.asarray(examples);v={}
  for k in (3,4,5):
   if k>n:continue
   R=[r for r in ref if len(r[0])>=k-1];T=np.array([g[:k-1] for g,*_ in R]);l=np.array([lab=='1+1+3'for _,lab,_,_ in R]);u=np.array([unit for _,_,unit,_ in R]);days=np.array([day for *_,day in R]);POS=[]
   for d in np.unique(days[l]):
    src=days!=d;ii=(days==d)&l;a,b=calc(T[ii],T[src],l[src],u[src]);POS.extend(b[a])
   ss=np.sort(POS);tol=[ss[math.ceil(z*len(ss))-1]for z in(.95,.99)];yes,dist=calc(q0[:,:k-1],T,l,u);v[str(k)]=[int(yes.sum()),int((yes&(dist<=tol[0])).sum()),int((yes&(dist<=tol[1])).sum())]
  out[str(n)]={'denominator':len(q0),'positive_open_p95_p99_by_prefix_length':v}
 return out
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2])),sort_keys=True,indent=2))
