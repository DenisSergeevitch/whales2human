"""Scratch-only raw acquisition. Native reader never receives source-event times or identity."""
from pathlib import Path
import gzip, json, hashlib, sys, os
import transfer as tr
import numpy as np
D=Path(__file__).parent.resolve()
MODES=('alone','nearD','nearM','farD','absent','empty','twin')
def sched(seed, period):
 rng=np.random.Generator(np.random.PCG64(seed)); v=rng.uniform(.12,.84)+np.arange(200)*period+rng.uniform(-.025,.025,200);return v[(v>=.05)&(v<149.95)]
def events(i,mode):
 p=.96 if i in (0,3) else 1.04
 T=sched(573700+i,p) if mode not in ('absent','empty') else np.zeros(0)
 C=sched(573800+i,p if mode in ('nearM','twin') else 2-p) if mode not in ('alone','empty') else np.zeros(0)
 if mode!='absent': C=C[C>=24]
 if mode=='twin':T=T[(T<58)|(T>=61)]; C=C[(C<58)|(C>=61)]
 return T,C

def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def writeg(p,r):
 with gzip.GzipFile(str(p),mode='wb',mtime=0) as f:f.write(json.dumps(r,separators=(',',':'),allow_nan=False).encode())
def run(i):
 m=json.loads((D/'pins/selected.json').read_text())[i];m['unit']=Path(m['name']).stem # full NOAA timestamp, verbatim from canonical object pin
 cal,delays,geom=tr.geometry(m); host,info=tr.hostload(m); amp=tr.amplitude(host,delays);tr.save(D/'state'/f'{i}-source.json',dict(meta=m,source=info,geometry=geom,amplitude=amp));
 for mode in MODES:
  cache={}
  for sign in ([0] if mode in ('absent','empty') else [0,1] if mode=='twin' else [0,-1,1]):
   name=f'{i}-{mode}-{sign}'; print(name,flush=True); T,C=events(i,mode); x=host.copy();phi=-70+sign*2*np.maximum(0,1-np.abs(2*(T-90)/30-1));tr.wave(x,T,phi,amp['A'],delays);tr.wave(x,C,np.full(len(C),20. if mode=='farD' else -63.),amp['A'],delays); assert np.isfinite(x).all() and np.abs(x).max()<=1
   obs=[]
   for tick in [24,*tr.TICKS]:
    xx=x[:,:tick*tr.FS]; key=(tick,digest(xx)) if tick<=90 else None
    if key in cache:r=cache[key]
    else:
     d,u,g,q=tr.detect(xx,cal);r={'t':tick,'rows':np.column_stack((g[:,0],g[:,1],q)).tolist()};
     if key is not None:
      assert not any(k[0]==tick for k in cache), 'paired histories differ';cache[key]=r
    obs.append(r)
   tr.save(D/'truth'/(name+'.json'),{'T':T.tolist(),'C':C.tolist()});writeg(D/'obs'/(name+'.json.gz'),{'host':i,'mode':mode,'sign':sign,'prefixes':obs})
 tr.save(D/'state'/f'{i}-done.json',{'ok':True})
if __name__=='__main__':
 i=int(sys.argv[1]);
 try:run(i)
 except Exception as e:tr.save(D/'state'/f'{i}-failed.json',{'error':repr(e)});raise
