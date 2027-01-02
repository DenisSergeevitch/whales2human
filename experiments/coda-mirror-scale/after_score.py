"""Exploratory post-score diagnostics; not part of pass rule. No refit."""
import numpy as np,json
from pathlib import Path
from scales import *
def simple(g,scale,p,m):
 u=ratio(g,'log')/scale;edge=np.where(abs(u[:,0])<=1e-10,.5,(u[:,0]<0).astype(float))
 f=sc(u,p,m)
 return avg(edge),avg(f)
g,car,_=dom(sys.argv[1] if len(sys.argv)>1 else '../geometry-arrow/data/d.csv');pacific,_=pac('data/ETP.xlsx','data/times.csv')
_,scale,p,m,*_=fits(g,'log')
# The previous pilot had 89.96% for 'first longer'; here assess that post-hoc heuristic.
o={}
for label,groups in [('caribbean_later',car),('pacific_earlier',pacific)]:
 rows=np.array([simple(v,scale,p,m) for v in groups.values()])
 r={'first_longer':avg(rows[:,0]),'opposite_rule':1-avg(rows[:,0]),'model_log':avg(rows[:,1]),'globally_reversed_model':1-avg(rows[:,1])}
 for k,arrays in [('round1ms', [np.maximum(.001,np.round(A(v)*1000)/1000) for v in groups.values()]),('round5ms',[np.maximum(.005,np.round(A(v)*200)/200) for v in groups.values()]),('round10ms',[np.maximum(.01,np.round(A(v)*100)/100) for v in groups.values()])]:
  r[k]=avg([simple(a,scale,p,m)[1] for a in arrays])
 # RNG uniform perturb every gap within +/-1.5ms, same model, no refitting; distribution over perturbations if independent, NOT a measurement error model.
 rng=np.random.Generator(np.random.PCG64(2277));a=[]
 for _ in range(24):
  a.append(avg([simple(np.maximum(.001,A(v)+rng.uniform(-.0015,.0015,A(v).shape)),scale,p,m)[1] for v in groups.values()]))
 r['jitter_1p5ms_24_draws_range']=[min(a),max(a)]
 o[label]=r
Path('outputs/after-score.json').write_text(json.dumps(o,indent=2));print(json.dumps(o,indent=2))
