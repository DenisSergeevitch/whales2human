"""Re-enumerate same-trace windows directly from original per-prey lists; independent rational definition of the pre-existing rhythm."""
from pathlib import Path
import numpy as np,sys,json
D=Path(sys.argv[1]);sys.path.insert(0,str(D));from independent import same_trace
from native_dates import historical_dates
A=Path(sys.argv[2]);actual=json.loads(Path(sys.argv[3]).read_text())
from native_mat import read
W=read(A/'sw17_196a_data.mat',{'CLclean','CLreg','buzz_start','buzz_end','echo_per_click','dive_no'});E=read(A/'sw17_196a_echo.mat',{'prey_interpol','dive_no'})
def flag(v):a,b,c,d=map(int,v);return a>c and a>d and b>c and b>d and (a+b)*5>=(c+d)*7
n=f=r=dives=0
for w,e in zip(W,E):
 z=np.rint(np.array(same_trace(w,e,5))*1.e7).astype('int64');p=sum(flag(v)for v in z);rv=sum(flag(v[::-1])for v in z);n+=len(z);f+=p;r+=rv;dives+=int(p>0)
s=actual['strict_sonar']['same_trace'];assert (n,f,r,dives)==(8262,48,43,15)==(s['eligible'],s['T204'],s['T204_reverse'],actual['dives']['same_trace/T204'])
R=historical_dates(A/'Results.xlsx');v={a:[0,0]for a in('target','other')}
for gs,typ,u,day in R:
 if len(gs)<4:continue
 k='target'if typ=='1+1+3'else'other';v[k][0]+=1;v[k][1]+=int(flag(np.rint(np.array(gs[:4])*1.e9)))
for k,(tot,a)in v.items():assert (tot,a)==(actual['historical_nested'][k]['eligible'],actual['historical_nested'][k]['T204'])
print('PASS: independent relative rule and trace assembly: 48/8,262; 43 reversed; 15 dives; no listener claim.')
