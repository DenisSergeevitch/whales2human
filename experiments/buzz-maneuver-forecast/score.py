#!/usr/bin/env python3
"""Frozen T-4434 analysis. Derived summaries only; no raw rows written."""
import argparse, csv, hashlib, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

PINS = {
 'buzz_events.csv':'69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a',
 'buzz_features.csv':'1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27',
 'buzz_straightness.csv':'e25289539479feeafa2ce750f003c167afdfe3fec62ae485aa7eae347dd0c754',
}
WIDTH={'M':7,'Q':9,'S':12}
MODEL_NAMES=('P','M','Q','S')
FIELDS=['before20','log_order','log_depth','log_speed','log_vertical_speed','log_pre_vertical_speed','log_roll_deg_s','log_duration','log_count','ramp_fraction','log_median_rate','log_rate_ratio']

def read(d, file):
 p=d/file
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 if h!=PINS[file]: raise ValueError(f'{file}: {h}')
 with p.open(newline='') as f: return list(csv.DictReader(f))

def finite(s):
 try:
  x=float(s)
  return x if math.isfinite(x) else None
 except (ValueError,TypeError): return None

def order(s):
 x=finite(s)
 return int(x) if x is not None and x>=1 and x.is_integer() else None

def get_data(d, release):
 hist=release=='DSWP'
 data=read(d,'buzz_events.csv' if hist else 'buzz_features.csv')
 paths={}
 if hist:
  for row in read(d,'buzz_straightness.csv'):
   k=row['event_id']
   if not k or k in paths: raise ValueError('duplicate/empty path event key')
   paths[k]=row
 fields=('avg_depth_m','avg_speed_3d_m_s','avg_vertical_speed_m_s','pre_buzz_vertical_velocity_m_s','avg_roll_speed_deg_s') if hist else ('depth_mean_m','speed_3d_mps','vertical_speed_mps','pre_buzz_vertical_speed_mps','roll_speed_radps')
 gcol='individual_id' if hist else 'unit_id'
 dcol='deployment_id' if hist else 'unit_id'
 keys=set(); events=set(); all_groups=Counter(); last={}
 for r in data:
  group=r[gcol]; dive=(r[dcol],r['dive_id']); seq=order(r['buzz_order_in_dive'])
  if group: all_groups[group]+=1
  if hist:
   if not r['event_id'] or r['event_id'] in events: raise ValueError('duplicate/empty source event id')
   events.add(r['event_id'])
  if dive[0] and dive[1] and seq is not None:
   key=dive+(seq,)
   if key in keys: raise ValueError('duplicate event key')
   keys.add(key); last[dive]=max(last.get(dive,0),seq)
 reasons=Counter(); by_group=defaultdict(Counter); records=[]
 for r in data:
  group=r[gcol]; dive=(r[dcol],r['dive_id']); seq=order(r['buzz_order_in_dive'])
  path=paths.get(r['event_id']) if hist else r
  why=None
  if path is None: why='missing_join'
  elif not hist and r['has_kinematics'].strip().lower() not in ('true','1','t'):
   if r['has_kinematics'].strip().lower() not in ('false','0','f',''): raise ValueError('unrecognized has_kinematics')
   why='no_kinematics'
  elif not group or not all(dive) or seq is None: why='missing_key_order'
  else:
   pre,post=(finite(path[k]) for k in ('straightness_before_20m','straightness_after_20m'))
   if pre is None or post is None or not 0<=pre<=1 or not 0<=post<=1: why='invalid_path'
   else:
    values=[finite(r[k]) for k in fields+('buzz_duration_s','n_clicks','ramp_up_duration_s','median_click_rate_hz','max_click_rate_hz')]
    if any(v is None for v in values): why='missing_feature'
    else:
     depth,speed,vert,prev,roll,duration,count,ramp,med,mx=values
     if depth<0 or duration<=0 or count<=0 or not count.is_integer() or med<=0 or mx<med or not 0<=ramp<=duration: why='invalid_range'
     else:
      roll=abs(roll)*(1 if hist else 180/math.pi)
      x=[pre,math.log1p(seq),math.log1p(depth),math.log1p(abs(speed)),math.log1p(abs(vert)),math.log1p(abs(prev)),math.log1p(roll),math.log1p(duration),math.log1p(count),ramp/duration,math.log1p(med),math.log(mx/med)]
      records.append((group,dive,seq,seq==last[dive],x,post))
  reasons[why or 'complete']+=1; by_group[group or '(missing)'][why or 'complete']+=1
 if hist and not set(paths)<=events: raise ValueError('path key without source event')
 counts={'release':release,'source_rows':len(data),'source_groups':len(all_groups),'source_dives':len(last),'path_rows':len(paths) if hist else None,'first_failure':dict(sorted(reasons.items())),'by_group':{k:dict(sorted(v.items())) for k,v in sorted(by_group.items())},'complete':len(records),'complete_groups':len(set(x[0] for x in records)),'complete_dives':len(set(x[1] for x in records))}
 return records,counts

def restrict(rows, minimum=5, drop_final=False):
 rows=[r for r in rows if not(drop_final and r[3])]
 ct=Counter(r[0] for r in rows)
 return [r for r in rows if ct[r[0]]>=minimum]

def arrays(rows, reverse=False):
 x=np.array([r[4] for r in rows],dtype=float); y=np.array([r[5] for r in rows],dtype=float)
 if reverse: x[:,0],y=y.copy(),x[:,0].copy()
 return x,y,np.array([r[0] for r in rows])

def weights(g):
 names,counts=np.unique(g,return_counts=True)
 by={k:1.0/(len(names)*n) for k,n in zip(names,counts)}
 return np.array([by[k] for k in g])
def basis(x,m,sd):
 z=(x-m)/sd
 return np.column_stack((np.ones(len(z)),z,z*z,z[:,0,None]*z[:,1:]))
def fit(x,y,g,lam):
 w=weights(g); m=np.sum(w[:,None]*x,axis=0); sd=np.sqrt(np.sum(w[:,None]*(x-m)**2,axis=0));sd=np.where(sd<1e-12,1.,sd)
 a=basis(x,m,sd); gram=a.T@(w[:,None]*a); rhs=a.T@(w*y)
 reg=np.eye(a.shape[1])*lam; reg[0,0]=0
 beta=np.linalg.solve(gram+reg,rhs)
 return m,sd,beta
def forecast(x,model):
 return np.clip(basis(x,model[0],model[1])@model[2],0,1)
def train_predict(train,test,lam=.1,reverse=False):
 x,y,g=arrays(train,reverse); a,b,h=arrays(test,reverse)
 out={'P':a[:,0].copy()}; models={}
 for k,n in WIDTH.items():
  mod=fit(x[:,:n],y,g,lam);models[k]=mod;out[k]=forecast(a[:,:n],mod)
 return out,models,(a,b,h)

def loss_table(y,g,p):
 sq={k:(p[k]-y)**2 for k in MODEL_NAMES}; ae={k:abs(p[k]-y) for k in MODEL_NAMES}
 by={}
 for k in sorted(set(g)):
  m=g==k
  by[k]={'n':int(m.sum()),'mse':{a:float(sq[a][m].mean()) for a in MODEL_NAMES},'mae':{a:float(ae[a][m].mean()) for a in MODEL_NAMES}}
  by[k]['gain_Q_minus_S']=by[k]['mse']['Q']-by[k]['mse']['S']
 n=len(by)
 mse={a:float(np.mean([v['mse'][a] for v in by.values()])) for a in MODEL_NAMES}; mae={a:float(np.mean([v['mae'][a] for v in by.values()])) for a in MODEL_NAMES}
 gains=np.array([v['gain_Q_minus_S'] for v in by.values()])
 largest=min(by,key=lambda k:(-by[k]['n'],k))
 loo=[np.delete(gains,i).mean() for i in range(n)] if n>1 else []
 rng=np.random.default_rng(28122026)
 draws=gains[rng.integers(0,n,size=(10000,n))].mean(axis=1)
 gain=mse['Q']-mse['S']
 return {'rows':len(y),'groups':n,'mse':mse,'mae':mae,'pooled_mse':{a:float(sq[a].mean()) for a in MODEL_NAMES},'pooled_mae':{a:float(ae[a].mean()) for a in MODEL_NAMES},'gain_Q_minus_S':gain,'relative_gain':gain/mse['Q'] if mse['Q'] else None,'pooled_gain_Q_minus_S':float(sq['Q'].mean()-sq['S'].mean()),'groups_positive':int((gains>0).sum()),'groups_tied':int((gains==0).sum()),'bootstrap95':np.quantile(draws,[.025,.975]).tolist(),'loo_gain_range':[float(min(loo)),float(max(loo))] if loo else None,'largest_group':largest,'without_largest_gain':float(np.mean([v['gain_Q_minus_S'] for k,v in by.items() if k!=largest])) if n>1 else None,'by_group':by}
def transfer(train,test,lam=.1,reverse=False,save_models=False):
 p,mods,(x,y,g)=train_predict(train,test,lam,reverse)
 result=loss_table(y,g,p)
 if save_models:result['models']={k:{'mean':v[0].tolist(),'sd':v[1].tolist(),'coefficients':v[2].tolist()} for k,v in mods.items()}
 return result,p,mods,(x,y,g)
def cv(rows):
 pred={k:np.empty(len(rows)) for k in MODEL_NAMES}
 g=np.array([r[0] for r in rows])
 for group in sorted(set(g)):
  train=[r for r in rows if r[0]!=group]; test=[r for r in rows if r[0]==group]
  p,_,_=train_predict(train,test)
  for k in MODEL_NAMES:pred[k][g==group]=p[k]
 _,y,g=arrays(rows);return loss_table(y,g,pred)

def decoy(rows,p,mods,x,y,g):
 idx=defaultdict(list)
 for i,r in enumerate(rows):idx[r[1]].append(i)
 idx=[np.array(sorted(v,key=lambda i:rows[i][2])) for _,v in sorted(idx.items())]
 movable=sum(len(v) for v in idx if len(v)>1)
 w=weights(g); qloss=np.sum(w*(p['Q']-y)**2); real=qloss-np.sum(w*(p['S']-y)**2)
 rng=np.random.default_rng(28122027); ds=[]
 for _ in range(999):
  z=x.copy()
  for v in idx:
   if len(v)>1: z[v,9:]=x[np.roll(v,int(rng.integers(1,len(v)))),9:]
  pr=forecast(z,mods['S'])
  ds.append(float(qloss-np.sum(w*(pr-y)**2)))
 ds=np.array(ds)
 return {'movable_rows':movable,'dives':len(idx),'movable_dives':sum(len(v)>1 for v in idx),'draws':len(ds),'real_gain':float(real),'mean':float(ds.mean()),'interval95':np.quantile(ds,[.025,.975]).tolist(),'fraction_ge':float((ds>=real).mean()),'ge_count':int((ds>=real).sum())}
def support(rows,used):
 return {'rows':len(used),'groups':len(set(r[0] for r in used)),'dives':len(set(r[1] for r in used)),'excluded_minimum':len(rows)-len(used)}
def selftest(train,test,mods,pr):
 a,y,g=arrays(test); x,t,h=arrays(train)
 assert abs(weights(h).sum()-1)<1e-12
 assert all(np.all((v>=0)&(v<=1)) for v in pr.values())
 # Inserting constant extra cues produces exactly the same basis apart from zero columns.
 xc=np.column_stack((x[:,:9],np.ones((len(x),3))))
 ac=np.column_stack((a[:,:9],np.ones((len(a),3))))
 m=fit(xc,t,h,.1);err=float(np.max(abs(forecast(ac,m)-pr['Q'])))
 assert err<1e-10
 # Changing only held-out outcomes (all eligibility held fixed) does not change predictions.
 modified=[r[:-1]+(1-r[-1],) for r in test]
 q,_,_=train_predict(train,modified)
 mx=max(float(np.max(abs(q[k]-pr[k]))) for k in MODEL_NAMES)
 assert mx==0
 return {'constant_shape_max_difference':err,'held_out_target_mutation_max_difference':mx,'training_weight_sum':float(weights(h).sum())}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('input_dir',type=Path);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 d,dc=get_data(args.input_dir,'DSWP'); c,cc=get_data(args.input_dir,'CETI2024')
 dh,ch=restrict(d),restrict(c)
 df,cf=restrict(d,drop_final=True),restrict(c,drop_final=True)
 primary,p,mods,(x,y,g)=transfer(dh,ch,save_models=True)
 gate={'support':primary['groups']>=8,'relative_gain':primary['relative_gain']>=.05,'positive_groups':primary['groups_positive']/primary['groups']>=.75,'bootstrap':primary['bootstrap95'][0]>0,'beats_M_and_P':primary['mse']['S']<min(primary['mse']['M'],primary['mse']['P'])}
 result={'track':'T-4434','pins':PINS,'features':FIELDS,'inventory':{'DSWP':dc,'CETI2024':cc},'support':{'DSWP':support(d,dh),'CETI2024':support(c,ch),'nonfinal_DSWP':support([r for r in d if not r[3]],df),'nonfinal_CETI2024':support([r for r in c if not r[3]],cf)},'primary':primary,'gate':gate,'verdict':'UNDER_SUPPORTED' if not gate['support'] else 'SUPPORTED_EXPLORATORY' if all(gate.values()) else 'NOT_SUPPORTED','DSWP_leave_individual_out':cv(dh),'sensitivity_lambda_0.01':transfer(dh,ch,.01)[0],'sensitivity_lambda_1':transfer(dh,ch,1.)[0],'all_groups':transfer(d,c)[0],'nonfinal':transfer(df,cf)[0],'retrospective_reverse':transfer(dh,ch,reverse=True)[0],'shape_decoy':decoy(ch,p,mods,x,y,g),'selftest':selftest(dh,ch,mods,p)}
 args.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps({'verdict':result['verdict'],'gate':gate,'support':result['support'],'mse':primary['mse'],'gain':primary['gain_Q_minus_S'],'relative_gain':primary['relative_gain'],'groups_positive':primary['groups_positive'],'bootstrap95':primary['bootstrap95'],'decoy':result['shape_decoy']},indent=2))
if __name__=='__main__':main()
