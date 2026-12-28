#!/usr/bin/env python3
"""Independent source parser + augmented ridge least-squares + group recount."""
import argparse,csv,hashlib,json,math
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np

PINS={'buzz_events.csv':'69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a','buzz_features.csv':'1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27','buzz_straightness.csv':'e25289539479feeafa2ce750f003c167afdfe3fec62ae485aa7eae347dd0c754'}
WIDTH={'M':7,'Q':9,'S':12};MODELS=('P','M','Q','S')
STATS=Counter();MAX=defaultdict(float)
def eq(x,y,label,tol=1e-10):
 if not math.isclose(float(x),float(y),rel_tol=tol,abs_tol=tol):raise AssertionError((label,x,y))
 STATS[label]+=1;MAX[label]=max(MAX[label],abs(float(x)-float(y)))
def avg(xs):return math.fsum(xs)/len(xs)
def table(d,f):
 p=d/f;assert hashlib.sha256(p.read_bytes()).hexdigest()==PINS[f]
 with p.open(newline='') as h:
  reader=csv.reader(h);keys=next(reader);return [dict(zip(keys,row)) for row in reader]
def number(s):
 try:return float(s) if math.isfinite(float(s)) else None
 except (ValueError,TypeError):return None
def parse(d,history,direction):
 events=table(d,'buzz_events.csv' if history else 'buzz_features.csv')
 paths={r['event_id']:r for r in table(d,'buzz_straightness.csv')} if history and not direction else {}
 group='individual_id' if history else 'unit_id'; dep='deployment_id' if history else 'unit_id'
 cols=['avg_depth_m','avg_speed_3d_m_s','avg_vertical_speed_m_s','pre_buzz_vertical_velocity_m_s','avg_roll_speed_deg_s'] if history else ['depth_mean_m','speed_3d_mps','vertical_speed_mps','pre_buzz_vertical_speed_mps','roll_speed_radps']
 rows=[];last={}; keys=set(); failure=Counter()
 for event in events:
  seq=number(event['buzz_order_in_dive']); k=(event[dep],event['dive_id'])
  if all(k) and seq is not None and seq>=1 and seq==int(seq):
   assert k+(seq,) not in keys;keys.add(k+(seq,));last[k]=max(last.get(k,0),seq)
 for r in events:
  groupid=r[group];dive=(r[dep],r['dive_id']);seq=number(r['buzz_order_in_dive'])
  path=paths.get(r['event_id']) if history and not direction else r
  if path is None:failure['missing_join']+=1;continue
  if not history and r['has_kinematics'].lower().strip() not in ('true','t','1'):failure['no_kinematics']+=1;continue
  if not groupid or not all(dive) or seq is None or seq<1 or seq!=int(seq):failure['missing_key_order']+=1;continue
  if direction:
   a,b=[number(path[k]) for k in ('vertical_direction_before','vertical_direction_after')]
   if a not in (-1,1) or b not in (-1,1):failure['invalid_direction']+=1;continue
   previous=float(a==1);target=float(a!=b)
  else:
   a,b=[number(path['straightness_'+t+'_20m']) for t in ('before','after')]
   if a is None or b is None or not 0<=a<=1 or not 0<=b<=1:failure['invalid_path']+=1;continue
   previous=a;target=b
  m=[number(r[k]) for k in cols+['buzz_duration_s','n_clicks','ramp_up_duration_s','median_click_rate_hz','max_click_rate_hz']]
  if None in m:failure['missing_feature']+=1;continue
  depth,speed,vs,pre,roll,duration,n,ramp,med,mx=m
  if depth<0 or duration<=0 or n<=0 or n!=int(n) or med<=0 or mx<med or ramp<0 or ramp>duration:failure['invalid_range']+=1;continue
  raw=[previous]+[math.log1p(v) for v in (seq,depth,abs(speed),abs(vs),abs(pre),abs(roll)*(1 if history else 180/math.pi),duration,n)]+[ramp/duration,math.log1p(med),math.log(mx/med)]
  rows.append((groupid,dive,int(seq),seq==last[dive],raw,target));failure['complete']+=1
 return rows,dict(failure)

def subset(rows,min_n=5,nonfinal=False):
 v=[r for r in rows if not(nonfinal and r[3])]
 ct=Counter(r[0] for r in v);return [r for r in v if ct[r[0]]>=min_n]
def design(x,me,sd):
 z=(x-me)/sd
 return np.array([np.ones(len(z))]+[z[:,j] for j in range(z.shape[1])]+[z[:,j]**2 for j in range(z.shape[1])]+[z[:,0]*z[:,j] for j in range(1,z.shape[1])]).T
def make_arrays(rows,reverse=False):
 a=np.array([r[4] for r in rows]);y=np.array([r[5] for r in rows]);g=[r[0] for r in rows]
 if reverse:a[:,0],y=y.copy(),a[:,0].copy()
 return a,y,g
def wg(g):
 count=Counter(g);return np.array([1/(len(count)*count[x]) for x in g])
def altfit(a,y,g,lam):
 w=wg(g)
 me=np.array([math.fsum(w[i]*a[i,j] for i in range(len(a))) for j in range(a.shape[1])])
 sd=np.array([math.sqrt(math.fsum(w[i]*(a[i,j]-me[j])**2 for i in range(len(a)))) for j in range(a.shape[1])]);sd[sd<1e-12]=1
 D=design(a,me,sd);diag=np.eye(D.shape[1]);diag[0,0]=0
 beta=np.linalg.lstsq(np.vstack([D*np.sqrt(w[:,None]),math.sqrt(lam)*diag]),np.r_[y*np.sqrt(w),np.zeros(D.shape[1])],rcond=None)[0]
 return me,sd,beta
def predict(a,model):
 return np.clip(np.einsum('ij,j->i',design(a,model[0],model[1]),model[2]),0,1)
def predictions(train,test,lam,direction,reverse=False):
 a,y,g=make_arrays(train,reverse);b,target,h=make_arrays(test,reverse)
 p={'P':np.full(len(b),math.fsum(w*y0 for w,y0 in zip(wg(g),y))) if direction else b[:,0].copy()};models={}
 for k,n in WIDTH.items():models[k]=altfit(a[:,:n],y,g,lam);p[k]=predict(b[:,:n],models[k])
 return p,models,b,target,h
def check_metrics(rows,p,result,direction,reverse=False):
 _,y,g=make_arrays(rows,reverse);ids=sorted(set(g));gains=[];mse=defaultdict(list);mae=defaultdict(list)
 eq(len(rows),result['rows'],'rows');eq(len(ids),result['groups'],'groups')
 for id in ids:
  idx=[i for i,k in enumerate(g) if k==id];r=result['by_group'][id];eq(len(idx),r['n'],'group_n')
  for k in MODELS:
   ms=avg([(float(p[k][i])-y[i])**2 for i in idx]);ma=avg([abs(float(p[k][i])-y[i]) for i in idx]);eq(ms,r['mse'][k],'mse');eq(ma,r['mae'][k],'mae');mse[k].append(ms);mae[k].append(ma)
  gain=mse['Q'][-1]-mse['S'][-1];eq(gain,r['gain_Q_minus_S'],'gain');gains.append(gain)
 for k in MODELS:
  eq(avg(mse[k]),result['mse'][k],'mse');eq(avg(mae[k]),result['mae'][k],'mae')
  eq(avg([(float(p[k][i])-y[i])**2 for i in range(len(y))]),result['pooled_mse'][k],'pooled_mse')
  eq(avg([abs(float(p[k][i])-y[i]) for i in range(len(y))]),result['pooled_mae'][k],'pooled_mae')
 eq(avg(gains),result['gain_Q_minus_S'],'gain');eq(avg(gains)/avg(mse['Q']),result['relative_gain'],'relative')
 eq(sum(v>0 for v in gains),result['groups_positive'],'sign')
 draws=np.random.default_rng(28122026).integers(0,len(ids),size=(10000,len(ids)))
 boot=sorted(avg([gains[j] for j in draw]) for draw in draws)
 def quant(a,f):
  r=(len(a)-1)*f;i=int(r);return a[i]+(r-i)*(a[min(i+1,len(a)-1)]-a[i])
 for q,v in zip((.025,.975),result['bootstrap95']):eq(quant(boot,q),v,'bootstrap')
 if len(ids)>1:
  vals=[avg(gains[:i]+gains[i+1:]) for i in range(len(ids))]
  eq(min(vals),result['loo_gain_range'][0],'loo');eq(max(vals),result['loo_gain_range'][1],'loo')
  biggest=sorted(ids,key=lambda i:(-g.count(i),i))[0];assert biggest==result['largest_group'];eq(vals[ids.index(biggest)],result['without_largest_gain'],'loo')
 if direction and 'events_with_reversal' in result:
  eq(sum(y),result['events_with_reversal'],'events');eq(avg([avg([y[i] for i in range(len(y)) if g[i]==k]) for k in ids]),result['equal_group_reversal_fraction'],'events')
def check_decoy(rows,out,params,raw,y,g,report):
 groups=defaultdict(list)
 for i,r in enumerate(rows):groups[r[1]].append(i)
 idx=[sorted(v,key=lambda i:rows[i][2]) for _,v in sorted(groups.items())]
 rng=np.random.default_rng(28122027);weights=wg(g);qloss=math.fsum(weights[i]*(out['Q'][i]-y[i])**2 for i in range(len(y)))
 vals=[]
 for _ in range(999):
  z=raw.copy()
  for v in idx:
   if len(v)>1:
    shift=int(rng.integers(1,len(v)))
    for j,i in enumerate(v):z[i,9:]=raw[v[(j-shift)%len(v)],9:]
  pr=predict(z,params['S']);vals.append(qloss-math.fsum(weights[i]*(pr[i]-y[i])**2 for i in range(len(y))))
 real=qloss-math.fsum(weights[i]*(out['S'][i]-y[i])**2 for i in range(len(y)))
 eq(real,report['real_gain'],'decoy');eq(avg(vals),report['mean'],'decoy')
 eq(sum(v>=real for v in vals),report['ge_count'],'decoy');eq(sum(len(v) for v in idx if len(v)>1),report['movable_rows'],'decoy')
 for a,b in zip(np.quantile(vals,[.025,.975]),report['interval95']):eq(a,b,'decoy')

def run(d,result,direction):
 train,counts=parse(d,True,direction);test,counts2=parse(d,False,direction)
 assert counts==result['inventory']['DSWP']['first_failure'];assert counts2==result['inventory']['CETI2024']['first_failure']
 T=subset(train);S=subset(test)
 scenarios=[('primary',T,S,.1,False),('sensitivity_lambda_0.01',T,S,.01,False),('sensitivity_lambda_1',T,S,1.,False),('all_groups',train,test,.1,False),('nonfinal',subset(train,nonfinal=True),subset(test,nonfinal=True),.1,False)]
 if not direction:scenarios.append(('retrospective_reverse',T,S,.1,True))
 for k,t,s,l,rev in scenarios:
  out,params,raw,y,g=predictions(t,s,l,direction,rev);check_metrics(s,out,result[k],direction,rev)
  if k=='primary':
   # Verify alternate model and its predictions row by row from published coefficients.
   for name,width in WIDTH.items():
    stored=result[k]['models'][name];m=(np.array(stored['mean']),np.array(stored['sd']),np.array(stored['coefficients']))
    for v,w in zip(params[name],m):
     for i,j in zip(v,w):eq(i,j,'coefficients')
    source_pred=predict(raw[:,:width],m)
    for i,j in zip(out[name],source_pred):eq(i,j,'predictions')
   check_decoy(s,out,params,raw,y,g,result['shape_decoy'])
 # LOO independent fits
 p={k:np.empty(len(T)) for k in MODELS}
 for i in sorted(set(r[0] for r in T)):
  mask=np.array([r[0]==i for r in T]);pred,_,_,_,_=predictions([r for r in T if r[0]!=i],[r for r in T if r[0]==i],.1,direction)
  for k in MODELS:p[k][mask]=pred[k]
 check_metrics(T,p,result['DSWP_leave_individual_out'],direction)
 
def main():
 ap=argparse.ArgumentParser();ap.add_argument('input_dir',type=Path);ap.add_argument('path_result',type=Path);ap.add_argument('direction_result',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 run(a.input_dir,json.loads(a.path_result.read_text()),False);run(a.input_dir,json.loads(a.direction_result.read_text()),True)
 out={'status':'pass','scalar_checks':sum(STATS.values()),'counts_by_kind':dict(STATS),'max_abs_discrepancy':dict(MAX),'method':'independent CSV parsing, augmented least-squares, direct group sums, 2x999 decoys, 13 model panels including both LOO panels'}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
