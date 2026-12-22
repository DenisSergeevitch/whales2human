"""Common-denominator progressive evidence and bounded phrase context; not a translator or an online recipient predictor."""
from assay import *
def result(W,data,nat):
 R=historical_dates(W) if nat else training(W)[0];models={k:Model(R,k,nat)for k in(3,4,5)};qc={k:m.calibrate()for k,m in models.items()}
 ss=collections.defaultdict(C);divhist=collections.defaultdict(set);idxh=hashlib.sha256()
 def block(key,n,Cand,rows,grp,unit):
  qq=np.column_stack(Cand).astype('uint8');bits=qq@np.array([4,2,1],'uint8');kept=np.flatnonzero(grp);q=bits[kept];ix=rows[kept];A=ss[key]
  A['eligible']+=len(kept);A['groups_eligible']+=bool(len(kept))
  for z in range(8):
   hit=q==z;xs=ix[hit];s=format(z,'03b');A['pattern_'+s]+=len(xs)
   if len(xs):divhist[key+'/'+s].add(unit)
  for step in (0,1,2):
   good=qq[kept,step].astype(bool);v=ix[good];l=-5;cnt=0
   for i in v:
    if i>=l+5:cnt+=1;l=i
   p=str(step+3);A['positive_'+p]+=len(v)
   if n=='sonar':A['five_pulse_disjoint_among_positive_'+p]+=cnt
  idxh.update((n+'/'+key+'/'+str(len(ix))+'\n').encode());idxh.update(ix.astype('<i4').tobytes());idxh.update(q.tobytes())
 # Each original reference case is scored only against different original dates; all comparison stages see same cases.
 common=[(v,l,u,d)for v,l,u,d in R if len(v)>=4]
 Y=np.array([l=='1+1+3'for _,l,_,_ in common]);X=np.array([g[:4] for g,_,_,_ in common]);days=np.array([str(d)for *_,d in common])
 # numerical order is source order, not alphabetical ordering of string-form Excel dates.
 unique=list(dict.fromkeys(days))
 for z,d in enumerate(unique):
  idx=np.flatnonzero(days==d);allg={}
  for k,m in models.items():
   vote,dist=m.fit(X[idx,:k-1],np.flatnonzero(m.day!=d));cut=qc[k][0];allg[k]=[vote,vote&(dist<=cut[0]),vote&(dist<=cut[1])]
  for ni,cut in enumerate(('open','p95','p99')):
   vv=[allg[k][ni]for k in (3,4,5)]
   for typ,ok in [('label_target',Y[idx]),('other_source_label',~Y[idx])]:
    block('reference/'+typ+'/'+cut,'reference',vv,idx,ok,z)
 # No actual individual or trace ID exported.
 W0=getdata(data/'sw17_196a_data.mat',nat);E=getdata(data/'sw17_196a_echo.mat',nat)
 for w,e in zip(W0,E,strict=True):
  t=vec(w['CLclean']);assert np.array_equal(t,vec(e['CLclean']))and np.all(np.diff(t)>0);ix={v:i for i,v in enumerate(t)}
  p=vec(w['echo_per_click']);L=pieces(e['prey_interpol']);K=pieces(e['prey']);assert len(L)==len(K)
  if len(p)==1 and not np.isfinite(p[0]):assert not L;p=np.full(len(t),np.nan)
  rng=[set()for _ in range(len(t))];kn=[set()for _ in t]
  for j,(a,b)in enumerate(zip(L,K)):
   for v in np.atleast_2d(a)[:,0]:rng[ix[v]].add(j)
   for v in np.atleast_2d(b)[:,0]:
    if v in ix:kn[ix[v]].add(j)
  reg=np.isin(t,vec(w['CLreg']));st=vec(w['buzz_start']);en=vec(w['buzz_end']);st=st[np.isfinite(st)];en=en[np.isfinite(en)];assert len(st)==len(en);tick=np.rint(t*Q).astype('int64');dt=np.diff(tick);vv=np.lib.stride_tricks.sliding_window_view(dt,4);ok=np.all((vv>=.02*Q)&(vv<=2*Q),axis=1);idx=np.flatnonzero(ok);qq=vv[idx];later=qq.max(1);sd=int(w['dive_no'])
  outside=np.array([all(y<t[i]or x>t[i+4] for x,y in zip(st,en))for i in idx],bool)
  Areg=np.lib.stride_tricks.sliding_window_view(reg,5)[idx].all(1)&outside
  Etrack=np.array([all(p[i:i+5]>0) and bool(set.intersection(*rng[i:i+5]))for i in idx],bool)
  knots=np.array([all(p[i:i+5]>0) and all(kn[i:i+5])for i in idx],bool)
  base=np.array([(i>0 and i+5<len(t))for i in idx]);bef=np.zeros(len(idx),int);aft=bef.copy();bef[base]=dt[idx[base]-1];aft[base]=dt[idx[base]+4];sz=np.minimum(bef,aft)
  cutmask={'no_additional_pause':np.ones(len(idx),bool),'both_pauses_ge_0.5s':base&(sz>=.5*Q),'both_pauses_ge_1s':base&(sz>=Q),'both_pauses_ge_2s':base&(sz>=2*Q),'both_pauses_ge_2x_max_inner':base&(sz>=2*later)}
  for way,X0 in [('forward',qq/Q),('reverse',qq[:,::-1]/Q)]:
   allg={}
   for k,m in models.items():
    yy=d=None;yy,d=m.fit(X0[:,:k-1],np.arange(len(m.X)));cut=qc[k][0];allg[k]=[yy,yy&(d<=cut[0]),yy&(d<=cut[1])]
   for i,guard in enumerate(('open','p95','p99')):
    vv=[allg[k][i]for k in(3,4,5)]
    for sc,ctx in [('all',np.ones(len(idx),bool)),('regular_one_trace',Areg&Etrack),('regular_manually_marked_all',Areg&knots)]:
     for label,seg in cutmask.items():
      block('sonar/'+way+'/'+sc+'/'+label+'/'+guard,'sonar',vv,idx,ctx&seg,sd)
 out={}
 for key,v in sorted(ss.items()):
  z=dict(v);z.update({'groups_with_pattern_'+format(i,'03b'):len(divhist[key+'/'+format(i,'03b')])for i in range(8)});out[key]=z
 return {'calibrations':{str(k):x[1]for k,x in qc.items()},'all_calibration_and_sonar_denominators':out,'all_label_indices_verified_digest':idxh.hexdigest(),'test_deployments':1,'recipient_observed':False}
if __name__=='__main__':print(json.dumps(result(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]=='native'),indent=2,sort_keys=True,default=lambda v:v.item()))
