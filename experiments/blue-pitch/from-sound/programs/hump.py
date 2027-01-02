"""No finder. In every sampled hour: 90th percentile over median of each frequency (what sounds only part of the time). Mean over the hours of a year, straight baseline
from 30-36 and 52-58 Hz, centre of what stands above it between 37 and 50 Hz. The same with spring hours as a control if given."""
import json,glob,sys,numpy as np,pandas as pd
sys.path.insert(0,'work');from line_fit import ols,s
F=np.arange(1025)*250/2048
def hump(U,lo=37,hi=50,base=((30,36),(52,58))):
    k=np.zeros(len(F),bool)
    for a,b in base:k|=(F>=a)&(F<=b)
    p=np.polyfit(F[k],U[k],1);e=U-np.polyval(p,F);q=(F>=lo)&(F<=hi);w=np.clip(e[q],0,None);sd=e[k].std()
    top=w.max();c=(w>=top/2);return float((F[q][c]*w[c]).sum()/w[c].sum()),float(top),float(sd),float(F[q][w.argmax()])
D={}
for f in sorted(glob.glob((sys.argv[1] if len(sys.argv)>1 else 'data/finds')+'/*.json')):
    z=json.load(open(f))
    if z['zeros']<=.1*z['n']:D.setdefault(int(z['file'][:4]),[]).append(z['up90'])
T=pd.DataFrame({y:hump(np.mean(v,0)) for y,v in D.items()},index=['centre','height_db','baseline_sd','top_bin']).T;T['hours']=[len(v) for v in D.values()]
g=np.random.default_rng(0);T['se']=[np.std([hump(np.mean(np.array(v)[g.integers(0,len(v),len(v))],0))[0] for _ in range(300)]) for v in D.values()]
print(T.round(3).to_string())
if len(T)>3:print('slope of the centre',s(ols(T.index.values,T.centre.values)),'| of the top bin',s(ols(T.index.values,T.top_bin.values)))
for nm,lo,hi,b in(('second harmonic, near 30 Hz',26,33,((23,25),(34,36))),('fundamental, near 15 Hz',12.5,17,((9,11.5),(33,36)))):
    try:
        q=pd.Series({y:hump(np.mean(v,0),lo,hi,b)[0] for y,v in D.items()});print(nm,q.round(2).to_dict(),'slope',s(ols(q.index.values,q.values)))
    except Exception as e:print(nm,e)
