"""Use the published T-204 regional rhythm definition without retuning. Positive control for what 'zero at five' can legitimately mean."""
from pathlib import Path
import numpy as np
from collections import Counter,defaultdict
import hashlib,sys,json,importlib.util
p=Path(sys.argv[1]);workbook=Path(sys.argv[2]);data=Path(sys.argv[3]);rp=Path(sys.argv[4])
sys.path.insert(0,str(p));from assay import Model, pieces, vec, getdata, historical_dates
from adverse import learn,base
assert hashlib.sha256(rp.read_bytes()).hexdigest()=='c5b62d92bf8b65bbe0674cda1a8d91d7c97cb7a3a8c1813ae30337d0c09b7bb2'
spec=importlib.util.spec_from_file_location('upstream_regional',rp);r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r)
R=historical_dates(workbook);model=Model(R,5,True);cut=model.calibrate()[0];sums=defaultdict(Counter);group=defaultdict(set);fold=defaultdict(Counter)
def dry(z):return min(z[0]-z[2],z[0]-z[3],z[1]-z[2],z[1]-z[3])>0 and (5*z[0]+5*z[1]-7*z[2]-7*z[3])>=0
def tally(rows,k,d,n):
 g=np.array([v[4]for v in rows]);I=np.array([v[0]for v in rows]);ct=sums[k];ct['eligible']+=len(rows)
 if not len(rows):return
 group[k+'/eligible'].add(d);yes,dist=model.fit(g/1e7,np.arange(len(model.X)));our=(yes&(dist<=cut[0]));f7=np.array([r.flag(z)for z in g]);rev=np.array([r.flag(z[::-1])for z in g]);f9=np.array([r.flag(v[5])for v in rows]);truth=np.array([dry(z)for z in g]);assert np.array_equal(f7,truth) and np.array_equal(f7,np.array([dry(z*3)for z in g]))
 assert np.array_equal(f9,np.array([dry(v[5])for v in rows]));J={'T204':f7,'T204_reverse':rev,'7NN':our,'T204_and_7NN':f7&our,'nanosecond_disagrees':f7!=f9}
 for q,a in J.items():
  jj=I[a];ct[q]+=len(jj);last=-1;di=0
  for i in jj:
   if i>=last:di+=1;last=i+n
  ct[q+'_disjoint']+=di
  if len(jj):group[k+'/'+q].add(d)
def sonar():
 W=getdata(data/'sw17_196a_data.mat',True);E=getdata(data/'sw17_196a_echo.mat',True)
 for w,e in zip(W,E):
  t=vec(w['CLclean']); flags=vec(w['echo_per_click']);d=int(w['dive_no']);assert d==int(e['dive_no'])
  if len(flags)==1 and not np.isfinite(flags).all():continue
  by={x:i for i,x in enumerate(t)};p=[set()for _ in t];h=set()
  for a_idx,a in enumerate(pieces(e['prey_interpol'])):
   for v in np.atleast_2d(a)[:,0]:p[by[v]].add(a_idx)
  for a in pieces(e['prey']):
   h.update(by[v]for v in np.atleast_2d(a)[:,0] if v in by)
  z=np.diff(np.rint(t*1e7).astype(np.int64));z9=np.rint(np.diff(t)*1e9).astype(np.int64)
  reg=np.isin(t,vec(w['CLreg']));st=vec(w['buzz_start']);en=vec(w['buzz_end']);bz=[(a,b)for a,b in zip(st,en)if np.isfinite(a)and np.isfinite(b)]
  rs=[]
  for i in range(len(t)-4):
   if not p[i]or not np.all(flags[i:i+5]>0) or not np.all(reg[i:i+5]) or min(z[i:i+4])<2e5 or max(z[i:i+4])>2e7 or any(a<=t[i+4]and b>=t[i]for a,b in bz):continue
   shared=bool(set.intersection(*p[i:i+5]));knots=all(j in h for j in range(i,i+5))
   if shared or knots:rs.append((i,shared,knots,z[i-1]/1e7 if i else -1,z[i:i+4],z9[i:i+4]))
  for k,cond in [('same_trace',lambda a:a[1]),('all_manual_knots_any_trace',lambda a:a[2]),('left_500ms_same_trace',lambda a:a[1]and a[3]>=.5),('left_1000ms_same_trace',lambda a:a[1]and a[3]>=1)]:
   tally([a for a in rs if cond(a)],k,d,5)
def hist():
 sub=[(g[:4],s,u,d)for g,s,u,d in R if len(g)>=4];X=np.array([a for a,*_ in sub]);Y=np.array([s=='1+1+3'for _,s,_,_ in sub]);U=np.array([u for _,_,u,_ in sub]);D=np.array([str(d)for *_,d in sub]);M=base(X,Y,U,D)
 for d in set(D):
  hold=D==d;ix=np.flatnonzero(hold);train=~hold;_,_,c=learn(X,Y,U,D,train);yes,ds=M.fit(X[ix],np.flatnonzero(train));z=yes&(ds<=c[0])
  for i,b in zip(ix,z):
   g=np.rint(X[i]*1e9).astype(np.int64);a=bool(r.flag(g));assert a==dry(g);v=fold['target'if Y[i]else'other'];v['eligible']+=1;v['T204']+=int(a);v['7NN']+=int(b);v['both']+=int(a and b)
sonar();hist();print(json.dumps({'strict_sonar':sums,'dives':{k:len(v)for k,v in group.items()},'historical_nested':fold},sort_keys=True,indent=2))
