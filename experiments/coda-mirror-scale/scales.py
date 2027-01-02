"""Private protocol SCALE-TRANSFER.md. No raw/event outputs."""
import csv,math,json,collections,sys,hashlib
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import load_workbook
from scipy.spatial import cKDTree
PIN_DOM='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
PIN_PAC='c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e'
PIN_MAP='8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01'
MODES=['log','linear-seconds','linear-share','sqrt-share']
CUTS=[-3,-2,-1.5,-1,-.5,-.25,0,.25,.5,1,1.5,2,3]
def sha(a):return hashlib.sha256(a).hexdigest()
def pinned(path,want):
 p=Path(path);assert sha(p.read_bytes())==want,('Unexpected input',p.name);return p
def A(v):return np.array(v,dtype=float)
def ratio(g,mode):
 if mode=='log':
  a,b,c,d=A(g).T
  return np.column_stack((np.log(d/a)/np.sqrt(2),np.log(c/b)/np.sqrt(2),(np.log(a)+np.log(d)-np.log(b)-np.log(c))*.5,np.log(a+b+c+d)))
 g=A(g);T=np.sum(g,axis=1);h=g if mode=='linear-seconds' else g/T[:,None]
 if mode=='sqrt-share':h=np.sqrt(h)
 a,b,c,d=h.T
 return np.column_stack(((d-a)/np.sqrt(2),(c-b)/np.sqrt(2),(a+d-b-c)*.5,np.log(T)))
def mirror(u):
 v=u.copy();v[:,:2]*=-1;return v
def swap(u):
 v=u.copy();v[:,1]*=-1;return v
def mask(u):
 v=u.copy();v[:,1]=abs(v[:,1]);return v
def sc(u,p,m):
 pos=np.mean(p.query(u,k=25)[0]**2,axis=1);neg=np.mean(m.query(u,k=25)[0]**2,axis=1)
 return np.where(abs(pos-neg)<=1e-10,.5,(pos<neg).astype(float))
def val(r,n=4):
 try:
  if any(s is not None and str(s).strip() and float(s)!=0 for s in r[n:]):return None
  g=tuple(map(float,r[:n]))
  if all(math.isfinite(x) and x>=.001 for x in g):return g
 except (TypeError,ValueError):pass
 return None
def dom(path):
 d=collections.defaultdict(list); qc=collections.Counter()
 rr=list(csv.DictReader(pinned(path,PIN_DOM).open(encoding='utf-8-sig')))
 ids=collections.Counter(x['codaNUM2018'] for x in rr)
 for r in rr:
  if int(r['nClicks'])!=5:continue
  if ids[r['codaNUM2018']]!=1:continue
  g=val([r['ICI%d'%i] for i in range(1,10)])
  if g is None:continue
  date=datetime.strptime(r['Date'].strip().replace('/','-'),'%d-%m-%Y').date().isoformat()
  d[date].append((r['codaNUM2018'],g))
 train=[];days={};tdates=[]
 for date,rr in sorted(d.items()):
  if len(rr)<10:continue
  if date[:4]<'2013':
   train+=sorted(rr,key=lambda v:(sha(v[0].encode()),v[0]))[:100];tdates.append(date)
  else: days[date]=[g for _,g in rr]
 assert len(train)==2723 and len(tdates)==65 and len(days)==14 and sum(map(len,days.values()))==2993
 return A([g for _,g in train]),days,tdates
def txt(v):
 if isinstance(v,(float,int)) and math.isfinite(float(v)) and float(v).is_integer():return str(int(v))
 return str(v).strip() if v is not None else ''
def pac(path,map_path):
 e=pinned(path,PIN_PAC);mp=pinned(map_path,PIN_MAP)
 rr=list(csv.DictReader(mp.open()));qm=collections.Counter((x['coda_number'],x['time']) for x in rr)
 mm={(x['coda_number'],x['time']):x for x in rr}
 invalid_days=sorted({x['time'][:10] for x in rr if x['gaps']=='doubled'})
 assert len(invalid_days)==31
 wb=load_workbook(e,read_only=True,data_only=True)
 data=iter(wb['FullData'].values);h=next(data)
 assert tuple(h[:7])==('CodaNum','FullDateTime','ClanNum','ClanName','NumClicks','TotalDur','ICI1')
 all_rows=[]
 for row in data:
  try:
   date=row[1] if isinstance(row[1],datetime) else datetime.strptime(row[1],'%m/%d/%Y %H:%M:%S')
  except (TypeError,ValueError):date=None
  all_rows.append((row,date))
 assert len(all_rows)==16995
 ek=collections.Counter((txt(r[0]),d.isoformat(sep=' ')) for r,d in all_rows if d is not None)
 byday=collections.defaultdict(list);qc=collections.Counter()
 for row,dt in all_rows:
  if row[4]!=5:qc['different_count']+=1;continue
  if dt is None:qc['invalid_date']+=1;continue
  day=dt.date().isoformat()
  if dt.year>=2013:qc['coarse_stamp_2013_14']+=1;continue
  if day in invalid_days:qc['doubled_day']+=1;continue
  key=(txt(row[0]),dt.isoformat(sep=' '))
  if ek[key]!=1 or qm[key]>1:qc['duplicate_key']+=1;continue
  a=mm.get(key)
  if not a or a['gaps']!='same' or a['note'] or a['step_s']!='1':qc['unverified_join']+=1;continue
  g=val(row[6:17])
  if g is None:qc['invalid_gaps']+=1;continue
  byday[day].append((dt,key[0],g))
 kept={}; below=[]
 for day,v in sorted(byday.items()):
  keep=[]
  for t,id,g in sorted(v):
   # check only within two seconds of previously retained items
   repeat=False
   for u,j,h in reversed(keep):
    if (t-u).total_seconds()>2:break
    if max(abs(x-y) for x,y in zip(g,h))<=.001+1e-12:repeat=True;break
   if repeat:qc['possible_duplicate_view']+=1;continue
   keep.append((t,id,g))
  if len(keep)<10:qc['date_small_rows']+=len(keep);below.append(day)
  else:kept[day]=[g for _,_,g in keep]
 wb.close();qc['days_doubled']=len(invalid_days);qc['days_small']=len(below)
 assert sum(v for k,v in qc.items() if not k.startswith('days_'))+sum(map(len,kept.values()))==len(all_rows)
 return kept,{'excluded':dict(qc),'bad_dates':invalid_days,'small_dates':len(below)}
def avg(x):return float(np.mean(x))
def daystat(f,b,s,cov,g):
 return dict(n=len(g),full=avg(f),base=avg(b),gain=avg(f-b),scramble=avg((f+s)/2),support=avg(cov),tie_full=avg(f==.5),tie_base=avg(b==.5))
def fits(g,mode):
 t=ratio(g,mode);scale=np.r_[np.sqrt((t[:,:2]**2).mean(axis=0)),t[:,2:].std(axis=0)];scale[scale==0]=1;t/=scale
 return t,scale,cKDTree(t),cKDTree(mirror(t)),cKDTree(mask(t)),cKDTree(mask(mirror(t)))
def summarise(drows):
 s={k:avg([x[k] for x in drows]) for k in ('full','base','gain','scramble','support','tie_full','tie_base')}
 s['n']=sum(x['n'] for x in drows);s['days']=len(drows);s['n_up']=sum(x['gain']>1e-10 for x in drows)
 gains=A([x['gain'] for x in drows]);full=A([x['full'] for x in drows]);m=len(full)
 i=np.random.Generator(np.random.PCG64(42031)).integers(0,m,(10000,m))
 ci=lambda x:np.quantile(x,[.025,.975]).tolist()
 s['gain_ci']=ci(gains[i].mean(1));s['full_ci']=ci(full[i].mean(1))
 s['LODO_gain']=[float(np.min((gains.sum()-gains)/(m-1))),float(np.max((gains.sum()-gains)/(m-1)))]
 y=np.array([x['date'][:4] for x in drows]);ug=sorted(set(y));loy=[avg(full[y!=a]) for a in ug if len(set(y))>=2]
 s['LOYO_full']=[min(loy),max(loy)] if loy else None
 s['LOYO_gain']=[min(avg(gains[y!=a]) for a in ug),max(avg(gains[y!=a]) for a in ug)] if loy else None
 s['years']={a:{'days':int(sum(y==a)),'n':sum(x['n'] for x in drows if x['date'][:4]==a),'full':avg(full[y==a]),'gain':avg(gains[y==a])} for a in ug if sum(y==a)>=3}
 s['transfer_rule']=bool(m>=8 and s['full']>=.6 and s['full_ci'][0]>.5 and loy and min(loy)>.5)
 s['gain_rule']=bool(m>=8 and s['gain']>=.02 and s['gain_ci'][0]>0 and s['n_up']/m>=2/3 and s['full']>s['scramble'])
 return s
def bins(u,c1,c2):
 n=len(CUTS)+1;h=np.zeros((n,n),dtype=int)
 np.add.at(h,(np.digitize(u[:,c1],CUTS),np.digitize(u[:,c2],CUTS)),1)
 return {'cells':np.where(h>=5,h,0).tolist(),'n':len(u),'hidden':int(h[h<5].sum())}
def main():
 test=A([[.3,.14,.12,.12],[.19,.25,.15,.29],[.1,.2,.2,.1]])
 for mode in MODES:
  u=ratio(test,mode);assert np.allclose(mirror(u),ratio(test[:,::-1],mode));assert np.allclose(swap(u),ratio(test[:,[0,2,1,3]],mode));assert np.allclose(mask(u),mask(swap(u)))
  if mode!='linear-seconds':assert np.allclose(u[:,:3],ratio(test*7,mode)[:,:3])
 log=np.log(test);clr=log-log.mean(1)[:,None];a,b,c,d=clr.T
 assert np.allclose(ratio(test,'log')[:,:3],np.column_stack(((d-a)/np.sqrt(2),(c-b)/np.sqrt(2),.5*(a+d-b-c))))
 domfile=sys.argv[1] if len(sys.argv)>1 else '../geometry-arrow/data/d.csv'
 train,car,td=dom(domfile);pacific,QC=pac('data/ETP.xlsx','data/times.csv')
 if len(pacific)<8:raise RuntimeError('No valid external panel; report eligibility only')
 allt={tuple(r) for r in train};qt={tuple(r[::-1]) for r in train}
 pr=[r for v in pacific.values() for r in v]
 QC.update({'n':len(pr),'days':len(pacific),'exact_with_training':sum(r in allt for r in pr),'rev_exact_with_training':sum(r in qt for r in pr),'shared_calendar_days':len(set(td)&set(pacific)),'palindrome_count':sum(r==r[::-1] for r in pr),'palindrome_1ms':sum(max(abs(a-b) for a,b in zip(r,r[::-1]))<=.001+1e-12 for r in pr)})
 panels={};summary={};day_details={};scales={}
 for mode in MODES:
  tr,scale,pos,neg,bpos,bneg=fits(train,mode);scales[mode]=scale.tolist()
  for name,groups in [('caribbean_later',car),('pacific_earlier',pacific)]:
   allg=[];day_rows=[]
   for date,g in groups.items():
    allg+=g;u=ratio(g,mode)/scale;f=sc(u,pos,neg);b=sc(mask(u),bpos,bneg);swapv=sc(swap(u),pos,neg)
    assert np.allclose(1-f,sc(mirror(u),pos,neg));assert np.array_equal(b,sc(mask(swap(u)),bpos,bneg))
    cov=np.minimum(pos.query(u,k=1)[0],neg.query(u,k=1)[0])<=3
    day_rows.append(dict(date=date,**daystat(f,b,swapv,cov,g)))
   key=name+'/'+mode;day_details[key]=day_rows;summary[key]=summarise(day_rows)
  if mode=='log':
   assert abs(summary['caribbean_later/log']['full']-.9801157902005571)<1e-12
   assert abs(summary['caribbean_later/log']['base']-.9689705833790895)<1e-12
  for name,g in [('train',train),('caribbean_later',[r for v in car.values() for r in v]),('pacific_earlier',pr)]:
   u=ratio(g,mode)/scale;dur=ratio(g,mode)[:,3]
   for band,v in [('all',u),('short',u[dur<np.log(.8)]),('long',u[dur>=np.log(.8)])]:
    for axes,(c1,c2) in [('xy',(0,1)),('xz',(0,2)),('yz',(1,2))]:
     for direction,w in [('forward',v),('reverse',mirror(v))]:
      k='/'.join([name,mode,band,axes,direction]);panels[k]=bins(w,c1,c2)
 for name,groups in [('caribbean_later',car),('pacific_earlier',pacific)]:
  log=day_details[name+'/log'];base=A([r['full'] for r in log]);m=len(log);y=np.array([r['date'][:4] for r in log])
  i=np.random.Generator(np.random.PCG64(42031)).integers(0,m,(10000,m));ug=sorted(set(y))
  for mode in MODES[1:]:
   r=day_details[name+'/'+mode];delta=A([s['full'] for s in r])-base
   summary[name+'/'+mode]['delta_log']=avg(delta);summary[name+'/'+mode]['delta_band_9833']=np.quantile(delta[i].mean(1),[.00833333333333333,.9916666666666667]).tolist()
   summary[name+'/'+mode]['delta_log_LOYO']=[min(avg(delta[y!=a]) for a in ug),max(avg(delta[y!=a]) for a in ug)] if len(ug)>1 else None
 output={'QC':QC,'summary':summary,'scales':scales,'grid':CUTS,'panels':panels,'day_details':day_details,'pins':[PIN_DOM,PIN_PAC,PIN_MAP]}
 Path('outputs/scale-aggregate.json').write_text(json.dumps(output,indent=2,sort_keys=True));print(json.dumps(QC,indent=2))
 for k,v in summary.items():print(k, 'n',v['n'],'dates',v['days'],'full/base',v['full'],v['base'],'gain',v['gain'],'CI',v['gain_ci'],'passed',v['gain_rule'],'transfer',v['transfer_rule'],'support',v['support'],'delta',v.get('delta_log'),v.get('delta_band_9833'))
if __name__=='__main__':main()
