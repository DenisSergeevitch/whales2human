"""Eligibility-only extraction from our #5758 original scorer.
Original source SHA256 a1de77683a7683248a9296ac1e709d5ce81bc91530a7b328c5cb5b9e184f83ef.
Only constants and exact source-admission functions retained; no old main, decoder,
per-date report, histogram or output-writing path. No code run directly by import.
"""
import csv,math,collections,hashlib
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import load_workbook
PIN_DOM='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'

PIN_PAC='c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e'

PIN_MAP='8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01'

def sha(a):return hashlib.sha256(a).hexdigest()

def pinned(path,want):
 p=Path(path);assert sha(p.read_bytes())==want,('Unexpected input',p.name);return p

def A(v):return np.array(v,dtype=float)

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

