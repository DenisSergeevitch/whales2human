import json,csv,collections,sys
from pathlib import Path
D=Path(__file__).parent
m=json.loads((D/'pins/selected.json').read_text());rr=[]; summary={};okhosts=0;singlecontrols=0
for meta in m:
 h=meta['unit'];p=D/'output'/h
 try:s=json.loads((p/'status.json').read_text())
 except FileNotFoundError:s={'valid':False,'error':'execution not finished'}
 info=json.loads((p/'host.json').read_text()) if (p/'host.json').exists() else None
 H={'valid':s,'source':None if info is None else info,'data':{}}
 okhosts+=s['valid']; summary[h]=H
 for mode,sign in [('untouched',None)]+[(m,s) for m in ['alone','near','far'] for s in [0,-1,1]]:
  path=p/(mode+'-'+str(sign)+'.json');r=json.loads(path.read_text()) if path.exists() else None
  if r and mode=='alone' and sign==0 and s['valid']:singlecontrols+=r['full']['target_count']>=.75*150 and r['full']['target_median_abs_error'] is not None and r['full']['target_median_abs_error']<=1
  H['data'][mode+'-'+str(sign)]=None if not r else {k:r[k] for k in ('full','alarms','peak_abs','input_sha')}
  for th in ['fixed08','borrowed_MS']:
   for est in ('oracle','seed'):
    for i,w in enumerate((12,60)):
     a=r['alarms'][th][est][i] if r else dict(classification='unscorable',strict=False,t=None,sign=None,valid=0)
     rr.append(dict(host=h,rec=meta['rec'],date=meta['date'],mode=mode,sign=sign,threshold=th,estimator=est,window=w,classification=a['classification'],strict=a['strict'],t=a['t'],alarm_sign=a['sign'],valid_ticks=a['valid'],base_T=a.get('base_labels',{}).get('T'),base_C=a.get('base_labels',{}).get('C'),base_U=a.get('base_labels',{}).get('U'),recent_T=a.get('recent_labels',{}).get('T'),recent_C=a.get('recent_labels',{}).get('C'),recent_U=a.get('recent_labels',{}).get('U')))
with (D/'output'/'alarms.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
counts={}
for th in ['fixed08','borrowed_MS']:
 for mode in ('alone','near','far'):
  for est in ('oracle','seed'):
   for w in (12,60):
    z=[r for r in rr if r['threshold']==th and r['mode']==mode and r['estimator']==est and r['window']==w and r['sign'] in (-1,1)];d=dict(collections.Counter(r['classification'] for r in z)); key='|'.join(map(str,(th,mode,est,w)));counts[key]=d
near_alarms={r['host'] for r in rr if r['threshold']=='fixed08' and r['mode']=='near' and r['estimator']=='seed' and r['sign']==0 and r['classification']=='sham_alarm'}
short=counts['fixed08|near|seed|12'].get('on_time',0);long=counts['fixed08|near|seed|60'].get('on_time',0)
gates=dict(valid_hosts=okhosts,alone_controls=singlecontrols,strict_near_short=short,strict_near_long=long,near_sham_alarm_hosts=sorted(near_alarms),advance=bool(okhosts==6 and singlecontrols>=4 and short>=8 and short-long>=2 and len(near_alarms)<=1))
(D/'output'/'summary.json').write_text(json.dumps(dict(gates=gates,counts=counts,hosts=summary),sort_keys=True,indent=2)+'\n');print(json.dumps(dict(gates=gates,counts=counts),indent=2))
