"""Frozen independent comparison adapter; producer schema supplied by message; no results read at authoring."""
import os,sys,json,collections,math
from pathlib import Path
import numpy as np
P=Path(os.environ['WHALE_TRANSFER_REVIEW_DIR']).resolve(); import independent as I
prod=Path(os.environ['WHALE_TRANSFER_WORK']).resolve()/'output'
counts=collections.Counter();maxdiff=collections.defaultdict(float);bad=[]

def same(x,y,key,context,atol=1e-9):
 counts[key]+=1
 if x is None or y is None:ok=x is None and y is None
 elif isinstance(x,(float,np.floating)) or isinstance(y,(float,np.floating)):
  delta=abs(float(x)-float(y));maxdiff[key]=max(maxdiff[key],delta);ok=delta<=atol
 else:ok=x==y
 if not ok:bad.append([key,context,x,y])
 return ok

def compare_method(own,original,ctx,candidates):
 for j,(ev,idx,val,lab) in enumerate(zip(own['events'],original['selected'],original['bearing'],original['labels'])):
  c=(*ctx,j)
  same(own['values'][j],val,'value',c,1e-12);same(own['labels'][j] or '-',lab,'label',c)
  if idx<0:same(ev,None,'selection',c)
  else:
   for a,b in zip(ev,candidates[idx]):same(a,b,'selected_event',c,1e-12)
 for i,(r,o) in enumerate(zip(own['readouts'],original['readout'])):
  c=(*ctx,i)
  for k,key in [('base_n','n_base'),('window_n','n_recent'),('contrast','contrast'),('pure','pure')]:same(r[k],o[key],k,c)
  for n,m in [('base','base_labels'),('window','recent_labels')]:
   for label in ('T','C','U'):same(r[n][label],o[m].get(label,0),n+'_purity',(*c,label))

def compare_alarms(own,other,ctx):
 for meth,threshold in own.items():
  for label,arr in threshold.items():
   for i,(a,b) in enumerate(zip(arr,other[label][meth])):
    for key in ('t','sign','classification','valid'):same(a[key],b[key],'alarm_'+key,(*ctx,meth,label,i))
    same(a['classification']=='on_time',b['strict'],'alarm_strict',(*ctx,meth,label,i))

for p in sorted(prod.glob('*/*.json')):
 if p.name=='host.json':continue
 data=json.loads(p.read_text());
 if 'prefix' not in data:continue
 cond=data['mode'];sgn=data['sign'] or 0;ctx=(p.parent.name,cond,sgn);prefs=[]
 for e in data['prefix']:
  t=e['t'];candidates=np.asarray(e['candidate'],float).reshape(-1,3)
  r=I.readout(candidates[:,:2],candidates[:,2],t,cond)
  for meth in ('oracle','seed'):compare_method(r[meth],e['methods'][meth],(*ctx,t,meth),candidates)
  prefs.append((t,r))
 compare_alarms(I.alarms(prefs,cond,sgn),data['alarms'],ctx);counts['stored_branches']+=1
 # independent actual two-host outputs, read only after they exist
 rp=P/(p.parent.name+f'-{cond}-{sgn}.json')
 if not rp.exists():
  # producer unit may be full string without AMAR or recorder prefix; match canonical stamp within name.
  matches=[z for z in P.glob(f'AMAR*-{cond}-{sgn}.json') if z.name.split('-'+cond+'-')[0].split('.')[1] in p.parent.name]
  if len(matches)==1:rp=matches[0]
 if not rp.exists():continue
 own=json.loads(rp.read_text());same(own['waveform_sha'],data['input_sha'],'raw_input_hash',ctx)
 same(own['peak'],data['peak_abs'],'raw_peak',ctx,1e-8)
 for e,r,m in zip(data['prefix'],own['readouts'],own['prefix']):
  t=e['t'];same(t,r[0],'raw_issue_t',ctx);same(m['row_sha'],e['rows_sha'],'raw_rows_hash',(*ctx,t));
  for a,b,k in zip(m['row_counts'],e['counts'],['raw','usable','qualified']):same(a,b,'raw_row_count',(*ctx,t,k))
  if t==90:same(m['history'],e['raw_prefix_sha'],'raw_history',ctx)
  if t==105:same(m['replay105'],e['suffix_invariance'],'suffix_replay',ctx)
  cand=np.asarray(e['candidate'],float).reshape(-1,3)
  for meth in ('oracle','seed'):compare_method(r[1][meth],e['methods'][meth],(*ctx,t,meth,'raw'),cand)
 compare_alarms(own['alarms'],data['alarms'],(*ctx,'raw'));counts['raw_branches']+=1
print(json.dumps({'counts':counts,'maxdiff':maxdiff,'differences_count':len(bad),'first_differences':bad[:30]},indent=2,sort_keys=True));sys.exit(bool(bad))
