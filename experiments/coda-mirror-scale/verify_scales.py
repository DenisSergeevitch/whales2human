"""Independent reimplementation of SCALE-TRANSFER plan using exact pinned source hashes; aggregate-only."""
import csv,math,numpy as np,datetime as dt,collections as C,sys,json,hashlib
import openpyxl
from pathlib import Path
from scipy.spatial import cKDTree
def require(p,h):
 f=Path(p).read_bytes();assert hashlib.sha256(f).hexdigest()==h
 return p
dom=require(sys.argv[1],"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45");pac=require(sys.argv[2],"c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e");mp=require(sys.argv[3],"8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
rows=list(csv.DictReader(open(dom,encoding='utf-8-sig')));du=C.Counter(r['codaNUM2018']for r in rows); days=C.defaultdict(list)
for r in rows:
 date=dt.datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
 if int(r['nClicks'])!=5 or du[r['codaNUM2018']]!=1:continue
 a=tuple(float(r['ICI'+str(i)])for i in range(1,5));rest=[float(r['ICI'+str(i)] or 0)for i in range(5,10)]
 if not all(math.isfinite(x)and x>=.001 for x in a)or any(rest):continue
 days[date].append((r['codaNUM2018'],a))
train={k:v for k,v in days.items()if len(v)>=10 and 2005<=int(k[:4])<=2012};dom_test={k:v for k,v in days.items()if len(v)>=10 and 2014<=int(k[:4])<=2016};chosen=np.array([r[1] for k,rs in sorted(train.items())for r in sorted(rs,key=lambda r:(hashlib.sha256(r[0].encode()).digest(),r[0]))[:100]])
assert chosen.shape==(2723,4)
train_raw={r[1] for rs in train.values()for r in rs}
y1={k:[a for i,a in rs]for k,rs in dom_test.items()}
audit=list(csv.DictReader(open(mp))); assert len(audit)==16219
bad={x['time'][:10]for x in audit if x['gaps']=='doubled'};assert len(bad)==31
keys_a=C.defaultdict(list)
for x in audit:keys_a[(x['coda_number'].strip(),x['time'].strip())].append(x)
w=openpyxl.load_workbook(pac,read_only=True,data_only=True);v=w['FullData'].values;next(v)
def key(i,t):
 if isinstance(i,int): i=str(i)
 elif isinstance(i,float) and math.isfinite(i) and i.is_integer():i=str(int(i))
 elif isinstance(i,str) and i.strip(): i=i.strip()
 else:raise ValueError('bad id')
 if isinstance(t,str):t=dt.datetime.strptime(t,'%m/%d/%Y %H:%M:%S')
 return i,t.isoformat(sep=' ',timespec='seconds')
rows=list(v);k_e=C.Counter(key(x[0],x[1]) for x in rows);ex=C.Counter();initial=C.defaultdict(list)
for x in rows:
 k=key(x[0],x[1]); date=k[1][:10]
 if x[4]!=5:ex['nonfive']+=1;continue
 try:
  a=tuple(float(q) for q in x[6:10]);rest=[float(q)if q is not None else 0 for q in x[10:17]]
 except(ValueError,TypeError):
  ex['invalid_tuple']+=1;continue
 if not all(math.isfinite(q)and q>=.001 for q in a)or any(rest):
  ex['invalid_tuple']+=1;continue
 if len(keys_a.get(k,[]))!=1 or k_e[k]!=1:ex['missing_or_nonunique_keys']+=1;continue
 z=keys_a[k][0]
 if z['gaps']!='same' or z['note']!=''or z['step_s']!='1':ex['ineligible_mapping']+=1;continue
 if date in bad or int(date[:4])>=2013:ex['removed_dates']+=1;continue
 initial[date].append((k[1],k[0],a))
y2={};removed_small=0
for d,rs in sorted(initial.items()):
 keep=[]
 for t,i,a in sorted(rs):
  t0=dt.datetime.fromisoformat(t);recent=[(ts,ar)for ts,ar in keep if (t0-ts).total_seconds()<=2]
  if any(all(abs(u-v)<=.001+1e-12 for u,v in zip(a,ar))for ts,ar in recent):ex['repeat_screen']+=1
  else:keep.append((t0,a))
 if len(keep)<10:removed_small+=len(keep);continue
 y2[d]=[a for ts,a in keep]
ex['small_dates']=removed_small
assert len(rows)==sum(ex.values())+sum(len(v)for v in y2.values())
def geom(A,kind):
 A=np.asarray(A);Dur=A.sum(axis=1)
 if kind=='log': H=np.log(A)
 elif kind=='linear-seconds':H=A.copy()
 elif kind=='linear-share':H=A/Dur[:,None]
 else:H=np.sqrt(A/Dur[:,None])
 aa,bb,cc,dd=H.T
 return np.stack(((dd-aa)/np.sqrt(2),(cc-bb)/np.sqrt(2), (aa+dd-bb-cc)/2,np.log(Dur)),axis=1)
refl=np.array([-1,-1,1,1]);flipinner=np.array([1,-1,1,1]);names=['log','linear-seconds','linear-share','sqrt-share']
def sc(v,mask=False):
 v=v.copy()
 if mask:v[:,1]=abs(v[:,1])
 return v
def replay(kind,evals):
 vv=geom(chosen,kind);ss=np.array([np.sqrt((vv[:,0]**2).mean()),np.sqrt((vv[:,1]**2).mean()),vv[:,2].std(ddof=0),vv[:,3].std(ddof=0)]);ss=np.where(ss>0,ss,1)
 tt=[cKDTree(sc(vv,s)/ss)for s in (False,True)]
 def predict(x,i):
  xx=sc(x,i)/ss;xxr=sc(x*refl,i)/ss
  ds=np.mean(tt[i].query(xxr,k=25)[0]**2,axis=1)-np.mean(tt[i].query(xx,k=25)[0]**2,axis=1)
  return np.where(abs(ds)<=1e-10,.5,ds>0)
 dms={};coverage_date={};ties_date={};tieb=[0,0];cov=0
 for d,A in sorted(evals.items()):
  u=geom(A,kind);f=predict(u,0);masked=predict(u,1);inside=predict(u*flipinner,0)
  assert np.allclose(predict(u*refl,0)+f,1) and np.allclose(predict(u*refl,1)+masked,1)
  dd=np.minimum(tt[0].query(u/ss)[0],tt[0].query(u*refl/ss)[0])
  cov+=int(sum(dd<=3));tieb[0]+=int(sum(f==.5));tieb[1]+=int(sum(masked==.5));coverage_date[d]=float(np.mean(dd<=3));ties_date[d]=[float(np.mean(f==.5)),float(np.mean(masked==.5))]
  assert np.allclose(geom(np.asarray(A)[:,::-1],kind),u*refl)
  dms[d]=[float(f.mean()),float(masked.mean()),float(((f+inside)/2).mean())]
 arr=np.array(list(dms.values()));diff=arr[:,0]-arr[:,1];idx=np.random.default_rng(42031).choice(len(arr),size=(10000,len(arr)));ci=np.quantile(diff[idx].mean(axis=1),[.025,.975]);cf=np.quantile(arr[:,0][idx].mean(axis=1),[.025,.975]); years=sorted({d[:4] for d in dms});yr={};leave=[]
 for y in years:
  inyear=np.array([k.startswith(y)for k in dms]);a=arr[inyear]
  outside=arr[~inyear]
  if len(a)>=3:yr[y]=[len(a),*a.mean(axis=0).tolist()]
  if len(outside):leave.append(outside.mean(axis=0))
 leave=np.array(leave);xs=arr.mean(axis=0);full_l=min(leave[:,0]);passed=dict(full=bool(len(arr)>=8 and xs[0]>=.60 and cf[0]>.50 and full_l>.50),interior=bool(len(arr)>=8 and diff.mean()>=.02 and ci[0]>0 and (diff>1e-10).mean()>=2/3 and xs[0]>xs[2]))
 return dict(date_means=dms,coverage_date_mean=float(np.mean(list(coverage_date.values()))),ties_date_mean=np.mean(list(ties_date.values()),axis=0).tolist(),full=float(xs[0]),masked=float(xs[1]),scramble=float(xs[2]),gain=float(diff.mean()),gain_ci=ci.tolist(),full_ci=cf.tolist(),positive_dates=int(sum(diff>1e-10)),leave_one_minmax=[float(min((sum(diff)-x)/(len(arr)-1)for x in diff)),float(max((sum(diff)-x)/(len(arr)-1)for x in diff))],year_ranges=[[float(min(leave[:,0])),float(max(leave[:,0]))],[float(min(leave[:,0]-leave[:,1])),float(max(leave[:,0]-leave[:,1]))]],year_summaries=yr,coverage_n=cov,tie_full_n=tieb[0],tie_masked_n=tieb[1],passed=passed)
results={kind:{'dom':replay(kind,y1),'pac':replay(kind,y2)}for kind in names}
for kind in names[1:]:
 a=np.array([z[0]for z in results[kind]['pac']['date_means'].values()]);b=np.array([z[0]for z in results['log']['pac']['date_means'].values()]);d=a-b;idx=np.random.default_rng(42031).choice(len(a),size=(10000,len(a)));ci=np.quantile(d[idx].mean(axis=1),[.008333,.991667]);given=results[kind]['pac'];given['delta_vs_log']=float(d.mean());given['delta_ci']=ci.tolist()
pvec=[a for v in y2.values()for a in v];obs=len(pvec);date_meta=set(y2.keys())&set(train.keys())
out=dict(plan_sha='4f00f6638538d2d9e87736c0f3c17abb429a05da0795c2aaf116841ee73be30f',train_n=len(chosen),dom_n=sum(len(v)for v in y1.values()),raw_n=len(rows),exclusions=dict(ex),prescreen_dates=len(initial),external_dates=len(y2),external_obs=obs,external_years=len({d[:4]for d in y2}),same_calendar_days_train_external=len(date_meta),external_exact_overlap=sum(a in train_raw for a in pvec),external_reversed_overlap=sum(a[::-1]in train_raw for a in pvec),external_exact_palindromes=sum(a==a[::-1]for a in pvec),external_1ms_palindromes=sum(all(abs(x-y)<=.001+1e-12 for x,y in zip(a,a[::-1]))for a in pvec),results=results)

# Check independently binned aggregates explicitly; rows y, columns x.
grid=np.array([-3,-2,-1.5,-1,-.5,-.25,0,.25,.5,1,1.5,2,3])
panels={}
for kind in names:
 vv=geom(chosen,kind);ss=np.array([np.sqrt((vv[:,0]**2).mean()),np.sqrt((vv[:,1]**2).mean()),vv[:,2].std(ddof=0),vv[:,3].std(ddof=0)])
 for era,A in [('train',chosen),('caribbean_later',np.array([a for ar in y1.values()for a in ar])),('pacific_earlier',np.array([a for ar in y2.values()for a in ar]))]:
  coords=geom(A,kind)/ss
  for subset,sel in [('all',np.ones(len(A),bool)),('short',A.sum(axis=1)<.8),('long',A.sum(axis=1)>=.8)]:
   for label,ix in [('xy',(0,1)),('xz',(0,2)),('yz',(1,2))]:
    for orient,fact in [('forward',np.ones(4)),('reverse',refl)]:
     co=coords[sel]*fact;ii=np.searchsorted(grid,co[:,ix[0]],side='right');jj=np.searchsorted(grid,co[:,ix[1]],side='right')
     c=np.zeros((14,14),int);np.add.at(c,(jj,ii),1)
     hide=int(c[c<5].sum());c[c<5]=0
     panels['/'.join((era,kind,subset,label,orient))]={'cells':c.tolist(),'hidden':hide,'n':int(sum(sel))}
out['panels']=panels
print(json.dumps(out,indent=2))
