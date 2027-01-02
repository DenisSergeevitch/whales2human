"""Private adjudication plus disclosure-limited condition-level aggregates: never commit private outputs."""
from pathlib import Path
import json,gzip,statistics,itertools,sys
from bisect import bisect_left
from collections import Counter,defaultdict
import assign as model
D=Path(__file__).parent.resolve(); thresholds={'fixed08':{12:.8,60:.8},'borrowed':{12:1.7265189341198321,60:1.157879343900585}}; ticks=list(range(84,145,3)); MODES=('alone','nearD','nearM','farD','empty','absent','twin'); methods=('bearing','phase')
def nearest(x,a):
 j=bisect_left(a,x);possible=range(max(0,j-1),min(len(a),j+1));return min(possible,key=lambda i:(abs(a[i]-x),i),default=None)
def labeled(hist,T,C):
 out=[]
 for rr in hist:
  r=dict(rr);r.update(label='-',t_idx=None);u=r['u'];
  if u is not None:
   it=nearest(u,T);ic=nearest(u,C);hit=it is not None and abs(T[it]-u)<=.008;comp=ic is not None and abs(C[ic]-u)<=.008;r['label']='X' if hit and comp else 'T' if hit else 'C' if comp else 'U';r['t_idx']=it if hit and not comp else None
  out.append(r)
 return out

def counts(hist,T,a,b):
 hh=hist[a:b];sel=[r for r in hh if r['q'] is not None];tt=sum(a<=x<b for x in T); labs=Counter(r['label'] for r in sel); hits={r['t_idx'] for r in sel if r['label']=='T' and a<=T[r['t_idx']]<b};return dict(T=labs['T'],C=labs['C'],U=labs['U'],X=labs['X'],selected=len(sel),target=tt,unique_T=len(hits),**{k:sum(r['reason']==k for r in hh) for k in ['unseeded','expired','ambiguous','no_bearing_candidate','no_timing_candidate']})

def grade(hist,T,sign,W,cut):
 base=hist[36:84];b=[v for v in base if v['q'] is not None];valid=0;first=None
 for t in ticks:
  tail=[v for v in hist[t-W:t] if v['q'] is not None]
  if len(b)<24 or len(tail)<W//2:continue
  valid+=1;x=statistics.median(v['q'] for v in tail)-statistics.median(v['q'] for v in b)
  if abs(x)<=cut or first is not None:continue
  s=1 if x>0 else -1;bl=Counter(v['label'] for v in b);tl=Counter(v['label'] for v in tail);bp=bl['T']==len(b);tp=tl['T']==len(tail)
  kind='sham_alarm' if not sign else 'early' if t<90 else 'late' if t>120 else 'wrong_sign' if s!=sign else 'on_time' if bp and tp else 'impure';first=dict(t=t,sign=s,classification=kind,bpure=bp,tpure=tp,has_C_or_X=bool(bl['C']+bl['X']+tl['C']+tl['X']),has_U=bool(bl['U']+tl['U']),b_labels=dict(bl),tail_labels=dict(tl),contrast=x)
 return dict(valid=valid,**(first or dict(t=None,classification='abstain' if valid==0 else 'miss' if sign else 'no_alarm')))

def emit(name,d):
 (D/name).write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')
def key(mode,sg):return mode if mode!='twin' else 'twin-unflipped'
def main():
 (D/'adjudication').mkdir(exist_ok=True);summ={};agg={};todo=[(i,m,sg) for i in range(4) for m in MODES for sg in ([0] if m in ['absent','empty'] else [0,1] if m=='twin' else [0,-1,1])]
 for i,m,sg in todo:
  k=f'{i}-{m}-{sg}';opath=D/'obs'/(k+'.json.gz'); tp=D/'truth'/(k+'.json');
  if not opath.exists() or not tp.exists():continue
  with gzip.open(opath,'rt') as f:raw=json.load(f)
  assert (raw['host'],raw['mode'],raw['sign'])==(i,m,sg) and [p['t'] for p in raw['prefixes']]==[24,*ticks]
  preds={md:model.assign(raw['prefixes'],md) for md in methods}; # finished both before opening truth
  ans=json.loads(tp.read_text()); worlds=[(key(m,sg),ans['T'],ans['C'],sg)]
  if m=='twin':worlds.append(('twin-swapped',[t for t in ans['T'] if t<61]+[t for t in ans['C'] if t>=61],[t for t in ans['C'] if t<61]+[t for t in ans['T'] if t>=61],0))
  for mode,T,C,effect in worlds:
   res={};histories={}
   for md,p in preds.items():
    h=labeled(p,T,C);histories[md]=h; grades={};
    for th,wins in thresholds.items():
     for w,cut in wins.items():grades[f'{th}_w{w}']=grade(h,T,effect,w,cut)
    res[md]=dict(baseline=counts(h,T,36,84),end=counts(h,T,96,108),allbins=counts(h,T,0,144),alarms=grades)
   sid=f'{i}-{mode}-{sg}';summ[sid]=dict(host=i,mode=mode,sign=sg,effect=effect,methods=res);emit('adjudication/'+sid+'.json',{'hist':histories,'scores':res})
 for mo in [x for x in MODES if x!='twin']+['twin-unflipped','twin-swapped']:
  data=[x for x in summ.values() if x['mode']==mo]; planned=8 if 'twin' in mo else 4 if mo in ('absent','empty') else 12;agg[mo]=dict(scheduled=planned,completed=len(data),methods={})
  for md in methods:
   ms={}
   for which in ['baseline','end','allbins']:
    ct=Counter();
    for x in data:
     if x['sign']==0:ct.update(x['methods'][md][which]);
    ms[which]={**ct,'precision':ct['T']/ct['selected'] if ct['selected'] else None,'recall':ct['unique_T']/ct['target'] if ct['target'] else None}
   ms['alarms']={}
   for th in thresholds:
    for w in (12,60):
     label=f'{th}_w{w}'; ms['alarms'][label]={}
     for effect in ('nonflat','flat'):
      ar=[x['methods'][md]['alarms'][label] for x in data if bool(x['effect'])==(effect=='nonflat')]; actual=Counter(a['classification'] for a in ar); timely=[a for a in ar if a['classification'] in ('on_time','impure')]; ms['alarms'][label][effect]=dict(count=len(ar),classification=dict(actual),timely=len(timely),timely_bpure=sum(a['bpure'] for a in timely),timely_tpure=sum(a['tpure'] for a in timely),timely_both=sum(a['bpure'] and a['tpure'] for a in timely),any_alarm_contains_competitor=sum(a.get('has_C_or_X',False) for a in ar),any_alarm_unknown=sum(a.get('has_U',False) for a in ar))
   agg[mo]['methods'][md]=ms
 e=agg['nearD']['methods'];p=e['phase'];b=e['bearing'];Deltas={j:None if None in [p[j]['precision'],b[j]['precision']] else p[j]['precision']-b[j]['precision'] for j in ('baseline','end')};suf='fixed08_w12'; s=lambda x:x['alarms'][suf]['nonflat']['timely_both']; n=lambda x:x['alarms'][suf]['flat']['classification'].get('sham_alarm',0)
 valid=len([i for i in range(4) if (D/'state'/f'{i}-done.json').exists()]); gates=dict(all_four=valid==4 and len(summ)==72,precision_both=all(x is not None and x>=.1 for x in Deltas.values()),recall_both=all(p[j]['recall'] is not None and p[j]['recall']>=.6 for j in ('baseline','end')),at_least_four=s(p)>=4,improve_two=s(p)-s(b)>=2,shams_not_more=n(p)<=n(b));emit('agg/results.json',dict(hosts_valid=valid,scheduled_hosts=4,unique_scenes=64,completed_scenes=sum(x['completed'] for k,x in agg.items() if k!='twin-swapped'),evaluated_worlds=len(summ),conditions=agg,main=dict(precision_gain=Deltas,gate=gates,advance=all(gates.values()))));emit('state/summaries.json',summ)
if __name__=='__main__':main()
