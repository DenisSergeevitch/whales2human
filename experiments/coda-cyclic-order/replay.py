"""Reproduce aggregate-only conditional order results from pinned files outside the checkout."""
import os,sys,subprocess,json,hashlib,math,re,tempfile
from pathlib import Path
H=Path(__file__).resolve().parent
def check(path,want):
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==want
def run():
 d=Path(sys.argv[1]).resolve();repo=H.parent.parent
 assert repo not in (d,*d.parents),'Input directory must be outside repository.'
 check(H/'protocol/CYCLIC-ORDER.md','1899fafeeea0d1961f550f3619b5d91a5920a312cefcf41c5201c4e9be03a601')
 check(H/'protocol/PRE-SCORE-NOTE.md','09644f50f05c1ba337b5c65e003fc570a4d69e0a5dbf2f3632b5e150f196b86c')
 check(H/'cyclic.py','e05b006d3fbf83a9d21933894ab6e2029d5afab87a1fe4df787a06b524a33ec2')
 check(H/'prior_eligibility.py','0ac3c99aac5d646e964853dc9effa0272388185acc50fd736e8eaf32b4581769')
 env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
 def sub(script,argv):
  raw=subprocess.check_output([sys.executable,'-B',str(H/script),*map(str,argv)],cwd=H,env=env)
  s=raw.decode()
  assert not re.search(r'\b(?:19|20)\d\d-\d\d-\d\d\b',s)
  assert not any(x in s for x in ('"day_details"','"date_metrics"','"raw_rows"','"bad_dates"','"coordinates"','"event_id"'))
  return json.loads(s)
 a=sub('cyclic.py',[d]);b=sub('independent.py',[d/'DominicaCodas.csv',d/'ETP.xlsx',d/'times.csv'])
 def near(x,y):
  if isinstance(x,list):
   assert len(x)==len(y)
   for u,v in zip(x,y):near(u,v)
  elif isinstance(x,(float,int)) and not isinstance(x,bool):
   assert math.isclose(x,y,abs_tol=1e-10,rel_tol=0),(x,y)
  else:assert x==y
 def deep(x,y):
  if isinstance(x,dict):
   assert set(x)==set(y)
   for k in x:deep(x[k],y[k])
  else:near(x,y)
 deep(a,json.loads((H/'result.json').read_text()))
 assert a['primary_cyclic_recurrence']==b['consistent']==True
 for s,k in [('A','dom'),('P','pac')]:
  u=a['corpora'][s];v=b['scored'][k]
  for x,y in [('train_n','train_n'),('train_dates','train_dates'),('held_n','test_n'),('held_dates','test_dates'),('cyclic_recurrence','')]:
   if y:near(u[x],v[y])
  assert u['cyclic_recurrence']==b['cyclic_recurrence'][k]
  assert u['held_exact_with_train']==v['train_test_exact_distinct']==0
  assert u['held_reversed_with_train']==v['train_test_reversed_distinct']==0
  for x,y in [('duplicate_gap_n','duplicate_gap_rows'),('reversal_in_C4_n','reverse_in_C4')]:near(u['orbit_diagnostics'][x],v['events'][y])
  for x,y in [('mean_unique_perm','distinct_perm_sum'),('mean_C4_orbit','C4_orbit_sum'),('mean_D4_orbit','D4_orbit_sum')]:
   near(u['orbit_diagnostics'][x],v['events'][y]/u['held_n'])
  for m,w in u['models'].items():
   z=v['summary'][m]
   near([w[t]['mean'] for t in ('native','null','excess')],z['means'])
   for f,g in [('native','ci_L'),('null','ci_N'),('excess','ci_native_minus_null')]:near(w[f]['ci'],z[g])
   near(w['native']['n_positive_dates'],z['positive_dates'])
   near(w['negative_n']/u['held_n'],z['negative_event_fraction'])
   near(w['negative_date_mean'],z['negative_date_equal_fraction'])
   near(w['native']['omit_day'],z['LODO']);near(w['native']['omit_year'],z['LOYO'])
  for x,y in [('C4_minus_linear','C4-linear'),('C4_minus_D4','C4-D4')]:
   near(u['paired'][x]['mean'],v['contrast'][y]['mean']);near(u['paired'][x]['ci'],v['contrast'][y]['ci_9875'])
 assert not any(a['predeclared_advantage'].values())
 print('PASS: both independent source/geometry implementations, aggregate-only replay; cyclic recurrence passed, cyclic advantage failed.')
if __name__=='__main__':run()
