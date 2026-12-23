"""Out-of-class specificity audit, strictly one passive deployment. Do not equate annotation spans with measured echoes on each pulse."""
import math,json,sys,hashlib,itertools,collections
from pathlib import Path
import numpy as np
from scipy import io
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).parent/'support'))
from original_inputs import training
from native_dates import historical_dates
from native_mat import read
Q=10_000_000; C=collections.Counter
fields={'dive_no','CLclean','ICIall','buzz_start','buzz_end','CLreg','echo_per_click','prey','prey_interpol'}
def getdata(F,native):
 if native:return [dict(r)for r in read(F,fields)]
 d=io.loadmat(F,struct_as_record=False,squeeze_me=True)
 return [{k:getattr(r,k)for k in r._fieldnames if k in fields}for r in next(v for k,v in d.items()if not k.startswith('_'))]
def pieces(x):
 if isinstance(x,list):return x
 x=np.asarray(x)
 if x.dtype==object:return list(x.reshape(-1))
 if x.ndim==2:return [x]
 if x.size==1 and not np.isfinite(x).all():return []
 if not x.size:return []
 raise ValueError(str(x.shape))
def vec(x):return np.asarray(x).reshape(-1)
def spans(t,st,end):
 z=np.zeros(len(t)+1,int)
 for a,b in zip(st,end):
  s=np.searchsorted(t,a,side='left');e=np.searchsorted(t,b,side='right');z[s]+=1;z[e]-=1
 return np.cumsum(z)[:-1]>0
class Model:
 def __init__(self,R,k,nat):
  u=[(g[:k-1],s,v,d)for g,s,v,d in R if len(g)>=k-1]; self.X=np.asarray([a for a,*_ in u],float);self.L=np.array([s=='1+1+3'for a,s,v,d in u]);self.U=np.array([v for a,s,v,d in u]);self.day=np.array([str(d) for a,s,v,d in u]);self.nat=nat;self.tree=cKDTree(self.X)
 def fit(self,X,idx):
  if len(X)==0:return np.array([],bool),np.array([],float)
  XX=self.X[idx];LL=self.L[idx];UU=self.U[idx];KD=self.tree if len(idx)==len(self.X)else cKDTree(XX)
  # fast tree, including exact radius ties. Independent native cross-check re-enumerates EVERY positive and all boundary ties.
  if self.nat:dd,ii=KD.query(X,k=9,p=2)
  else:dd,ii=KD.query(X,k=8,p=2)
  ties=np.isclose(dd[:,6],dd[:,7],rtol=1e-12,atol=1e-14)
  for i in np.flatnonzero(ties):ii[i,:7]=np.argsort(((XX-X[i])**2).sum(1),kind='stable')[:7]
  ix=ii[:,:7];yes=LL[ix].all(1)&np.any(UU[ix]!=UU[ix][:,:1],axis=1);dist=dd[:,6]
  if self.nat:
   for i in np.flatnonzero(yes|ties):
    sq=((XX-X[i])**2).sum(1);ss=np.argpartition(sq,7)[:8];ss=ss[np.argsort(sq[ss],kind='stable')]
    if np.isclose(np.sqrt(sq[ss[6]]),np.sqrt(sq[ss[7]]),rtol=1e-12,atol=1e-14):ss=np.argsort(sq,kind='stable')[:8]
    assert bool(np.all(LL[ss[:7]])and len(set(UU[ss[:7]]))>=2)==yes[i] and abs(math.sqrt(sq[ss[6]])-dist[i])<1e-12
  return yes,dist
 def calibrate(self):
  ds=[];allz=[];dates=0;n=0
  for d in sorted(set(self.day[self.L])):
   ii=np.flatnonzero((self.day==d)&self.L);jj=np.flatnonzero(self.day!=d);g,v=self.fit(self.X[ii],jj);allz.extend(v.tolist());ds.extend(v[g].tolist());dates+=bool(g.any());n+=len(ii)
  ss=sorted(ds);return (ss[math.ceil(.95*len(ss))-1],ss[math.ceil(.99*len(ss))-1]),{'true_reference_rows':n,'held_date_accepted':len(ss),'supported_dates':dates,'all_true_dates':len(set(self.day[self.L])),'held_true_accepted_nearest_rank_p95_ms':round(ss[math.ceil(.95*len(ss))-1]*1000,7),'held_true_accepted_nearest_rank_p99_ms':round(ss[math.ceil(.99*len(ss))-1]*1000,7)}
def run(W,data,nat):
 wh=getdata(data/'sw17_196a_data.mat',nat);ee=getdata(data/'sw17_196a_echo.mat',nat)
 R=historical_dates(W) if nat else training(W)[0];M={k:Model(R,k,nat)for k in(3,4)};cal={k:m.calibrate()for k,m in M.items()};summ=collections.defaultdict(C);inventory=C();dig=hashlib.sha256();patterns=collections.defaultdict(set)
 def accum(p,idx,pick,dist,eligible):
  ii=idx[eligible];z=summ[p];z['eligible']+=len(ii);z['dives_eligible']+=bool(len(ii))
  for nm,sel in [('unbounded',pick),('p95',pick&(dist<=cut[0])),('p99',pick&(dist<=cut[1]))]:
   ix=idx[eligible&sel];z[nm]+=len(ix);z[nm+'/dives']+=bool(len(ix));last=-1;nn=0
   for v in ix:
    if v>=last:nn+=1;last=v+k
   z[nm+'/disjoint_within_dives']+=nn
   hh=np.asarray(ix,dtype='<u4').tobytes();dig.update(p.encode()+nm.encode()+int(w['dive_no']).to_bytes(4,'little')+len(hh).to_bytes(4,'little')+hh)
 for w,e in zip(wh,ee,strict=True):
  assert int(w['dive_no'])==int(e['dive_no']);t=vec(w['CLclean']);assert np.array_equal(t,vec(e['CLclean'])) and len(t)==len(set(t)) and np.all(np.diff(t)>0) and np.array_equal(np.diff(t),vec(w['ICIall']))
  ix={z:i for i,z in enumerate(t)};p=vec(w['echo_per_click']);L=pieces(e['prey_interpol']);K=pieces(e['prey']);assert len(L)==len(K)
  if len(p)==1 and not np.isfinite(p[0]):
   assert not L and not K;inventory['dives_with_missing_per_click_echo']+=1;inventory['clicks_with_unscored_echo']+=len(t);p=np.full(len(t),np.nan)
  else:assert len(p)==len(t)and np.isfinite(p).all()
  times=[set()for _ in range(len(t))];direct=[set()for _ in range(len(t))]
  for j,(a,b) in enumerate(zip(L,K)):
   aa=np.atleast_2d(a);bb=np.atleast_2d(b);assert aa.shape[1] in (2,3) and bb.shape[1]==3
   for v in aa[:,0]:times[ix[v]].add(j)
   for v in bb[:,0]:
    if v in ix:direct[ix[v]].add(j)
  conf=np.array([bool(z)for z in times])&(p>0);knot=np.array([bool(z)for z in direct])&(p>0)
  rr=vec(w['CLreg']);reg=np.isin(t,rr);st=vec(w['buzz_start']);en=vec(w['buzz_end']);st=st[np.isfinite(st)];en=en[np.isfinite(en)];assert len(st)==len(en);buzz=spans(t,st,en)
  inventory.update({'dives':1,'clicks':len(t),'explicit_prey_traces':len(L),'traces_present_dives':bool(len(L)),'author_positive_per_click':int((p>0).sum()),'also_explicit_prey_trace':int(conf.sum()),'also_timestamp_manual_knot':int(knot.sum()),'regular_clicks':int(reg.sum()),'pulses_whose_times_within_buzz':int(buzz.sum())})
  tick=np.rint(t*Q).astype('int64');dt=np.diff(tick)
  for k,m in M.items():
   win=lambda a:np.lib.stride_tricks.sliding_window_view(a,k);A=np.lib.stride_tricks.sliding_window_view(dt,k-1);ok=(A>=int(.02*Q)).all(1)&(A<=2*Q).all(1);idx=np.flatnonzero(ok);qq=A[ok]/Q;cut=cal[k][0];B=np.array([any(y>=t[i] and x<=t[i+k-1] for x,y in zip(st,en))for i in idx],bool);reg0=win(reg)[idx].all(1)&~B
   tr=win(conf)[idx];ALL=tr.all(1);KNOT=win(knot)[idx].all(1);shared=np.zeros(len(idx),bool)
   for a in np.flatnonzero(ALL):i=idx[a];shared[a]=bool(set.intersection(*times[i:i+k]))
   ctx={'all':np.ones(len(idx),bool),'all_buzz':win(buzz)[idx].all(1),'regular_all_echo':reg0&ALL,'regular_any_echo':reg0&tr.any(1),'regular_majority_echo':reg0&(tr.sum(1)>k/2),'regular_one_prey_track_all':reg0&shared,'regular_all_manual_echo_knots':reg0&KNOT}
   for h,X in [('forward',qq),('reverse',qq[:,::-1])]:
    c,dist=m.fit(X,np.arange(len(m.X)))
    for name,e1 in ctx.items():accum(str(k)+'/'+h+'/'+name,idx,c,dist,e1)
 return {'calibration':{str(k):v[1]for k,v in cal.items()},'inventory':dict(inventory),'denominators_by_gate':{a:dict(v)for a,v in sorted(summ.items())},'all_summary_positive_indices_digest':dig.hexdigest(),'source_deployments':1,'listener_behavior_measured':False}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]=='native'),indent=2,sort_keys=True,default=lambda v:v.item()))
