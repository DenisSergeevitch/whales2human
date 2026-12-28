#!/usr/bin/env python3
"""Frozen second endpoint T-4434; see direction-plan.md."""
import argparse, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from score import (PINS, FIELDS, WIDTH, MODEL_NAMES, read, finite, order,
                   restrict, arrays, fit, forecast, weights, loss_table, decoy, support)

def get_data(d, release):
 hist=release=='DSWP'; data=read(d,'buzz_events.csv' if hist else 'buzz_features.csv')
 fields=('avg_depth_m','avg_speed_3d_m_s','avg_vertical_speed_m_s','pre_buzz_vertical_velocity_m_s','avg_roll_speed_deg_s') if hist else ('depth_mean_m','speed_3d_mps','vertical_speed_mps','pre_buzz_vertical_speed_mps','roll_speed_radps')
 gcol='individual_id' if hist else 'unit_id'; dcol='deployment_id' if hist else 'unit_id'
 keys=set(); events=set(); all_groups=Counter(); last={}
 for r in data:
  group=r[gcol]; dive=r[dcol],r['dive_id']; seq=order(r['buzz_order_in_dive'])
  if group:all_groups[group]+=1
  if hist:
   if not r['event_id'] or r['event_id'] in events:raise ValueError('duplicate/empty identity')
   events.add(r['event_id'])
  if all(dive) and seq is not None:
   key=dive+(seq,)
   if key in keys:raise ValueError('duplicate key')
   keys.add(key);last[dive]=max(last.get(dive,0),seq)
 reasons=Counter();by_group=defaultdict(Counter); records=[]
 for r in data:
  group=r[gcol]; dive=r[dcol],r['dive_id']; seq=order(r['buzz_order_in_dive'])
  why=None
  if not hist and r['has_kinematics'].strip().lower() not in ('true','1','t'):
   if r['has_kinematics'].strip().lower() not in ('false','0','f',''):raise ValueError('unrecognized movement flag')
   why='no_kinematics'
  elif not group or not all(dive) or seq is None:why='missing_key_order'
  else:
   pre,post=(finite(r[k]) for k in ('vertical_direction_before','vertical_direction_after'))
   if pre not in (-1.,1.) or post not in (-1.,1.):why='invalid_direction'
   else:
    values=[finite(r[k]) for k in fields+('buzz_duration_s','n_clicks','ramp_up_duration_s','median_click_rate_hz','max_click_rate_hz')]
    if any(v is None for v in values):why='missing_feature'
    else:
     depth,speed,vert,prev,roll,duration,count,ramp,med,mx=values
     if depth<0 or duration<=0 or count<=0 or not count.is_integer() or med<=0 or mx<med or not 0<=ramp<=duration:why='invalid_range'
     else:
      roll=abs(roll)*(1 if hist else 180/math.pi)
      x=[float(pre==1),math.log1p(seq),math.log1p(depth),math.log1p(abs(speed)),math.log1p(abs(vert)),math.log1p(abs(prev)),math.log1p(roll),math.log1p(duration),math.log1p(count),ramp/duration,math.log1p(med),math.log(mx/med)]
      records.append((group,dive,seq,seq==last[dive],x,float(pre!=post)))
  reasons[why or 'complete']+=1;by_group[group or '(missing)'][why or 'complete']+=1
 return records,{'release':release,'source_rows':len(data),'source_groups':len(all_groups),'source_dives':len(last),'first_failure':dict(sorted(reasons.items())),'by_group':{k:dict(sorted(v.items())) for k,v in sorted(by_group.items())},'complete':len(records),'complete_groups':len(set(x[0] for x in records)),'complete_dives':len(set(x[1] for x in records))}

def train_predict(train,test,lam=.1):
 x,y,g=arrays(train);a,b,h=arrays(test);base=float(np.dot(weights(g),y))
 out={'P':np.full(len(b),base)};mods={}
 for k,n in WIDTH.items():
  model=fit(x[:,:n],y,g,lam);mods[k]=model;out[k]=forecast(a[:,:n],model)
 return out,mods,(a,b,h)
def transfer(train,test,lam=.1,save_models=False):
 p,m,(a,y,g)=train_predict(train,test,lam);res=loss_table(y,g,p)
 res['events_with_reversal']=int(y.sum());res['equal_group_reversal_fraction']=float(np.dot(weights(g),y))
 for k in res['by_group']:res['by_group'][k]['reversals']=int(y[g==k].sum())
 if save_models:res['models']={k:{'mean':v[0].tolist(),'sd':v[1].tolist(),'coefficients':v[2].tolist()} for k,v in m.items()}
 return res,p,m,(a,y,g)
def cv(rows):
 pred={k:np.empty(len(rows)) for k in MODEL_NAMES};_,y,g=arrays(rows)
 for group in sorted(set(g)):
  pr,_,_=train_predict([x for x in rows if x[0]!=group],[x for x in rows if x[0]==group])
  for k in MODEL_NAMES:pred[k][g==group]=pr[k]
 return loss_table(y,g,pred)
def coverage(d):
 rows=read(d,'buzz_features.csv'); table=defaultdict(Counter)
 for r in rows:
  k=r['unit_id'];v=table[k];v['all']+=1
  movement=r['has_kinematics'].strip().lower() in ('true','1','t');v['movement']+=int(movement)
  direct=all(finite(r[f'vertical_direction_{p}']) in (-1.,1.) for p in ('before','after'))
  valid={}
  for n in (10,20):
   valid[n]=all((x is not None and 0<=x<=1) for x in (finite(r[f'straightness_{p}_{n}m']) for p in ('before','after')))
   v[f'paired_path{n}']+=int(valid[n])
  v['direction_pair']+=int(direct);v['direction_and_20m']+=int(direct and valid[20]);v['direction_without_20m']+=int(direct and not valid[20])
 return {k:dict(v) for k,v in sorted(table.items())}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('input_dir',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 d,dc=get_data(a.input_dir,'DSWP');c,cc=get_data(a.input_dir,'CETI2024')
 dh,ch=restrict(d),restrict(c);df,cf=restrict(d,drop_final=True),restrict(c,drop_final=True)
 primary,p,m,(x,y,g)=transfer(dh,ch,save_models=True)
 gate={'support':primary['groups']>=8,'relative_gain':primary['relative_gain']>=.05,'positive_groups':primary['groups_positive']/primary['groups']>=.75,'bootstrap':primary['bootstrap95'][0]>0,'beats_M_and_P':primary['mse']['S']<min(primary['mse']['M'],primary['mse']['P'])}
 alt=[r[:-1]+(1-r[-1],) for r in ch];p2,_,_=train_predict(dh,alt)
 out={'track':'T-4434','pins':{k:v for k,v in PINS.items() if k!='buzz_straightness.csv'},'features':['before_direction_is_positive']+FIELDS[1:],'inventory':{'DSWP':dc,'CETI2024':cc},'support':{'DSWP':support(d,dh),'CETI2024':support(c,ch),'nonfinal_DSWP':support([r for r in d if not r[3]],df),'nonfinal_CETI2024':support([r for r in c if not r[3]],cf)},'primary':primary,'gate':gate,'verdict':'UNDER_SUPPORTED' if not gate['support'] else 'SUPPORTED_EXPLORATORY' if all(gate.values()) else 'NOT_SUPPORTED','DSWP_leave_individual_out':cv(dh),'sensitivity_lambda_0.01':transfer(dh,ch,.01)[0],'sensitivity_lambda_1':transfer(dh,ch,1.)[0],'all_groups':transfer(d,c)[0],'nonfinal':transfer(df,cf)[0],'shape_decoy':decoy(ch,p,m,x,y,g),'coverage':coverage(a.input_dir),'selftest':{'held_out_target_mutation_max_difference':max(float(np.max(abs(p2[k]-p[k]))) for k in MODEL_NAMES)}}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
 print(json.dumps({'verdict':out['verdict'],'gate':gate,'support':out['support'],'mse':primary['mse'],'gain':primary['gain_Q_minus_S'],'relative_gain':primary['relative_gain'],'groups_positive':primary['groups_positive'],'bootstrap95':primary['bootstrap95'],'reversals':primary['events_with_reversal'],'decoy':out['shape_decoy']},indent=2))
if __name__=='__main__':main()
