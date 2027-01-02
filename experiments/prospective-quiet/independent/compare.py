"""Compare exact independent results to producer CSVs; pass experiment dir and independent output directory."""
from pathlib import Path
from fractions import Fraction as F
import sys, csv, json, math
p=Path(sys.argv[1]);b=Path(sys.argv[2])
rows={ (r['B'],F(r['r']),r['D']):r for r in json.loads((b/'population.json').read_text())}
studies={(r['B'],F(r['r']),r['D'],r['N']):r for r in json.loads((b/'studies.json').read_text())}
rule={'retro':'R','prospective':'P','proxy_history':'X','oracle':'Z'}
def key(s):return int(s['shared']),F(s['rho']),int(s['plant'])
ns=0
for s in csv.DictReader((p/'population.csv').open()):
 a=rows[key(s)]; m=rule[s['rule']]; isr=m=='R'; f=lambda k:F(a[k])
 want={'denominator':f('pairs' if isr else 'qual'),'cue_slots':f('pairs' if isr else 'cue'),'control_slots':f('pairs' if isr else 'no_cue'),'scheduled_coverage':f('retro_slots_fraction' if isr else 'prospective_slots_fraction'),'seconds':f('retro_exp' if isr else 'prospective_exp'),'risk_diff':f(m),'target':f('T'),'departure':f(m)-f('T')}
 for k,v in want.items():
  assert abs(v-F(s[k]))<=F(1,2*10**12),(s,k,v)
 ns+=1
assert ns==48
print('48 complete population rows, 384 numeric comparisons matched to printed 12-place rounding.')
def wil(k):
 p=k/2000; z=2.5758293035489004
 center=(p+z*z/4000)/(1+z*z/2000); half=z*math.sqrt((p*(1-p)+z*z/8000)/2000)/(1+z*z/2000)
 return center-half,center+half
ns=0
for s in csv.DictReader((p/'studies.csv').open()):
 a=studies[(*key(s),int(s['N']))]; vpos,vneg,vabst=a[rule[s['rule']]]
 for k,v in dict(positive=vpos,negative=vneg,neutral=2000-vpos-vneg-vabst,abstain=vabst).items():assert int(s[k])==v,(s,k,v)
 for name,k in [('positive',vpos),('negative',vneg)]:
  for end,x in zip(['lo99','hi99'],wil(k)):
   assert abs(float(s[name+'_'+end])-x)<=5.005e-13,(s,name,x)
 ns+=1
assert ns==96
print('96 complete simulation rows, 384 integer directional/neutral/abstention counts and 384 pointwise Wilson endpoints matched to printed rounding.')
