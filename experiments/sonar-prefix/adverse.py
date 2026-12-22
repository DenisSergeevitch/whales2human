"""Prespecified post-primary adverse checks on reference cutoff reuse, social units and tempo; no new animal record."""
from assay import *
from scipy.spatial import cKDTree
def desc(b,v,i,cut):
 x=v[i];d=b[i];return np.array([len(d),int(x.sum()),int((x&(d<=cut[0])).sum()),int((x&(d<=cut[1])).sum())])
def qtile(v,level):s=np.sort(v);assert len(s)>0;return s[math.ceil(level*len(s))-1]
def sfeat(x,label):
 if label=='ordered':return x
 if label=='sorted':return np.sort(x,axis=1)
 if label=='mean':return x.mean(1)[:,None]
 if label=='latest':return x[:,-1:]
 if label=='normalized':return x/x.mean(1)[:,None]
def base(X,L,U,day):
 obj=object.__new__(Model);obj.X=X;obj.L=L;obj.U=U;obj.day=day;obj.tree=cKDTree(X);obj.nat=False;return obj
def tagged_rows(data):
 W0=getdata(data/'sw17_196a_data.mat',False);E=getdata(data/'sw17_196a_echo.mat',False);arr=[];de=[]
 for w,e in zip(W0,E,strict=True):
  t=vec(w['CLclean']);assert np.array_equal(t,vec(e['CLclean']));ix={v:i for i,v in enumerate(t)};p=vec(w['echo_per_click']);L=pieces(e['prey_interpol'])
  if len(p)==1 and not np.isfinite(p).all():assert not L;continue
  rng=[set()for _ in range(len(t))]
  for j,a in enumerate(L):
   for v in np.atleast_2d(a)[:,0]:rng[ix[v]].add(j)
  reg=np.isin(t,vec(w['CLreg']));st=vec(w['buzz_start']);en=vec(w['buzz_end']);st=st[np.isfinite(st)];en=en[np.isfinite(en)]
  tt=np.rint(t*Q).astype('int64');dt=np.diff(tt);mat=np.lib.stride_tricks.sliding_window_view(dt,4);ok=np.all((mat>=.02*Q)&(mat<=2*Q),axis=1);idx=np.flatnonzero(ok&np.lib.stride_tricks.sliding_window_view(reg,5).all(1)&np.lib.stride_tricks.sliding_window_view(p>0,5).all(1))
  ids=[i for i in idx if not any(z>=t[i] and a<=t[i+4] for a,z in zip(st,en)) and bool(set.intersection(*rng[i:i+5]))];arr.extend(mat[ids]/Q);de.extend([int(w['dive_no'])]*len(ids))
 assert len(arr)==8262
 return np.array(arr),np.array(de)
def learn(X,L,U,day,allowed=None):
 # Return LOO predictions from all labels (target/other retained for comparison). No exclusion of extra model rows from shorter codas.
 if allowed is None:allowed=np.ones(len(X),bool)
 y=np.zeros(len(X),bool);d=np.full(len(X),np.inf);m=base(X,L,U,day)
 for v in np.unique(day[allowed]):
  test=np.flatnonzero(allowed&(day==v));train=np.flatnonzero(allowed&(day!=v));y[test],d[test]=m.fit(X[test],train)
 id=allowed&L&y;return y,d,[qtile(d[id],.95),qtile(d[id],.99)]
def run(W,data):
 R=training(W)[0];out={};Z,zd=tagged_rows(data)
 # nested historical guard: remove outer held group before constructing all inner held-day positive distances.
 for k in (3,4,5):
  sub=[(g,l,u,d)for g,l,u,d in R if len(g)>=k-1];X0=np.array([v[:k-1]for v,_,_,_ in sub]);Y=np.array([s=='1+1+3'for _,s,_,_ in sub]);U=np.array([v for _,_,v,_ in sub]);D=np.array([v for *_,v in sub]);common=np.array([len(v)>=4 for v,*_ in sub]);X=X0
  for feature in ('ordered','sorted','mean','latest','normalized'):
   XX=sfeat(X,feature);query=sfeat(Z[:,:k-1],feature);m=base(XX,Y,U,D)
   yo,dd,cut=learn(XX,Y,U,D);vw,ds=m.fit(query,np.arange(len(sub)))
   S={'thresholds_value_space':list(map(lambda x:round(float(x),9),cut)),'sonar':desc(ds,vw,np.ones(len(vw),bool),cut).tolist(),'sonar_dives_p95':len(set(zd[vw&(ds<=cut[0])]))}
   for lab,target in [('true',Y),('other',~Y)]:S['reference_same_cutoff_not_independent_'+lab]=desc(dd,yo,common&target,cut).tolist()
   out[f'{k}/{feature}']=S
  m=base(X,Y,U,D)
  for grouping in ('date','unit'):
   G=D if grouping=='date'else U;total={'true':np.zeros(4,np.int64),'other':np.zeros(4,np.int64)};detail=[];unscore=0
   for v in list(dict.fromkeys(G)):
    outer=G==v;train=~outer;ys,di,cut=learn(X,Y,U,D,train);sel=np.flatnonzero(common&outer);p,h=m.fit(X[sel],np.flatnonzero(train));a=desc(h,p,Y[sel],cut);b=desc(h,p,~Y[sel],cut);total['true']+=a;total['other']+=b;detail.append((len(sel),a.tolist(),b.tolist(),[round(z*1000,7)for z in cut]))
   out[f'{k}/nested_{grouping}']={'true':total['true'].tolist(),'other':total['other'].tolist(),'outer_fold_counter':len(detail),'folds_in_order_of_first_occurrence_no_field_times':detail}
 return {'outcome_vectors_order':['eligible','unbounded','p95','p99'],'calibration_and_tests':out}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2])),sort_keys=True,indent=2,default=lambda v:v.item()))
