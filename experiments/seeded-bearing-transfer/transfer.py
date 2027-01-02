"""Frozen held-file method feasibility, no publication or animal attribution."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys, ast, json, hashlib, csv, base64, urllib.request, numpy as np
import soundfile as sf
D=Path(__file__).resolve().parent; SRC=D/'source'; P=D/'pins'; O=D/'output'; R=D/'raw';sys.path.insert(0,str(SRC))
import lander
FS=16000; TICKS=list(range(84,145,3)); K=150; T=np.arange(K)+.33; U=np.arange(K)+.35

def wrap(x):return (x+180)%360-180
def sha(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def vec(x):return [None if not np.isfinite(k) else float(k) for k in x]

def geometry(meta):
 txt=ast.parse((SRC/'listen.py').read_text()); ids={'recorders','ends','shape','vertical','arrays','array'}; txt.body=[x for x in txt.body if isinstance(x,ast.FunctionDef) and x.name in ids];assert len(txt.body)==len(ids)
 ns=dict(HERE=SRC,csv=csv,np=np,lander=lander);exec(compile(txt,'listen.py','exec'),ns);ns['ARRAYS']=ns['arrays']();ns['MOVED']=list(csv.DictReader(open(SRC/'moved.csv')));cal=ns['array'](meta['rec'],meta['unit'].split('.')[1]);r=ns['recorders']()[meta['rec']];ends=ns['ends'](r);rr=np.zeros((4,3))
 for h,j,key in zip(ends,[0,1,2],['x_cm','y_cm','up_cm']):rr[h,j]=float(r[key])/100
 up=cal['up']; a=np.cross(up,[1.,0,0]);a/=np.linalg.norm(a);b=np.cross(up,a)
 def delays(phi):
  theta=np.deg2rad(np.asarray(phi)-90);el=np.deg2rad(8);u=(np.cos(theta)[:,None]*a+np.sin(theta)[:,None]*b)*np.cos(el)+up*np.sin(el);return -(FS/1500)*(u@rr.T)
 phi=np.array([-70.,-68.,-72.,-63.,20.]); off=delays(phi);tau=np.stack([off[:,j]-off[:,i] for i,j in lander.PAIRS],axis=1);v=(-(tau/FS) @ lander.PINV.T * lander.C)@cal['T'].T;v/=np.linalg.norm(v,axis=1)[:,None];inv=wrap(lander.azel(v,up)[0]+90);err=float(abs(wrap(inv-phi)).max());assert err<1e-8
 return cal,delays,dict(physical=rr.tolist(),up=up.tolist(),angles=phi.tolist(),offset_samples=off.tolist(),invert_error=err,inv=inv.tolist())

def wave(x,t,phi,A,delays):
 for offsets in t[:,None]*FS+delays(phi):
  for ch,c in enumerate(offsets):
   i=np.arange(int(np.ceil(c-20)),int(np.floor(c+20))+1);assert i.min()>=0 and i.max()<x.shape[1];z=i-c;x[ch,i]+=(A*np.exp(-.5*(z/4)**2)*np.cos(2*np.pi*.2*z+.01*z*z)).astype('f4')

def energy(x):return lander._energy(np.stack([lander._band(y,lander.SOS) for y in x]),8)

def amplitude(host,delays):
 B=float(np.median(energy(host[:,:36*FS])[::8]));z=np.zeros((4,FS),dtype='f4');wave(z,np.array([.33]),np.array([-70.]),1,delays);Q=float(np.max(energy(z)));assert B>0 and Q>0 and np.isfinite(B+Q);return dict(B=B,Q=Q,A=float(np.sqrt(10**(18/10)*B/Q)))

def hostload(meta):
 fn=R/(meta['unit']+'.flac')
 if not fn.exists():
  url=lander.BASE+meta['name']; data=urllib.request.urlopen(url+'?generation='+meta['generation'],timeout=120).read();assert len(data)==int(meta['size']) and base64.b64encode(hashlib.md5(data).digest()).decode()==meta['md5Hash'];fn.write_bytes(data)
 data=fn.read_bytes();assert len(data)==int(meta['size']) and base64.b64encode(hashlib.md5(data).digest()).decode()==meta['md5Hash'];
 with sf.SoundFile(fn) as f:
  assert (f.format,f.samplerate,f.channels)==('FLAC',FS,4) and len(f)>=160*FS;info=dict(codec=f.format,subtype=f.subtype,frames=len(f),fs=f.samplerate,channels=f.channels); f.seek(10*FS);x=np.ascontiguousarray(f.read(K*FS,dtype='float32',always_2d=True).T)
 assert x.shape==(4,K*FS) and np.isfinite(x).all();ischange=np.any(x[:,1:]!=x[:,:-1],axis=0);mjc=int(np.diff(np.r_[0,np.flatnonzero(ischange)+1,x.shape[1]]).max());rail=np.mean(abs(x)>.99999,axis=1);assert np.all(np.ptp(x,axis=1)>0) and max(rail)<=.01 and mjc<FS;info.update(sha256=hashlib.sha256(data).hexdigest(),rail=rail.tolist(),joint_constant=mjc,abs_peak=np.max(abs(x),axis=1).tolist(),slice_sha=sha(x));return x,info

def detect(x,cal):
 silent,_=lander.quiet(x);d=np.empty((0,10)) if silent else lander.detect(x)[0];u=lander.usable(d).astype('f4');g,v=lander.directions(u,cal);q=wrap(lander.azel(v,cal['up'])[0]+90+70);return d,u,g,q

def oracle(rr,t):
 vals=np.full(t,-1,dtype=int)
 for k in range(t):
  cand=np.flatnonzero(abs(rr[:,0]-(k+.33))<=.008)
  if len(cand):vals[k]=cand[np.argmin(abs(rr[cand,0]-(k+.33)))]
 return vals

def deploy(rr,q,t):
 # No known clock phase/ground truth enters this selection function.
 out=np.full(t,-1,dtype=int)
 for k in range(t):
  p=out[max(0,k-12):k];p=p[p>=0];prior=float(np.median(q[p])) if len(p) else 0.
  dif=np.abs(wrap(q-prior));cand=np.flatnonzero((rr[:,0]>=k)&(rr[:,0]<k+1)&(dif<=8))
  if len(cand):out[k]=min(cand,key=lambda j:(dif[j],-rr[j,1],rr[j,0],j))
 return out

def associate(rr,idx,competitor):
 vals=[]
 for j in idx:
  if j<0:vals.append('-');continue
  f=rr[j,0]-np.floor(rr[j,0]);vals.append('T' if abs(f-.33)<=.008 else 'C' if competitor and abs(f-.35)<=.008 else 'U')
 return ''.join(vals)

def contrast(vals,labels,t,W):
 base=vals[36:84];recent=vals[t-W:t];bl=labels[36:84];rl=labels[t-W:t]
 n=int(np.isfinite(base).sum());m=int(np.isfinite(recent).sum());x=float(np.nanmedian(recent)-np.nanmedian(base)) if n>=24 and m>=W//2 else None
 return dict(n_base=n,n_recent=m,contrast=x,base_labels={l:bl.count(l) for l in 'TCU-'},recent_labels={l:rl.count(l) for l in 'TCU-'},pure=bool(bl.count('T')==n and rl.count('T')==m))

def score(rows,q,t,competitor):
 out={}
 for key,idx in [('oracle',oracle(rows,t)),('seed',deploy(rows,q,t))]:
  vals=np.full(t,np.nan);ok=idx>=0;vals[ok]=q[idx[ok]];labels=associate(rows,idx,competitor)
  out[key]=dict(selected=idx.tolist(),bearing=vec(vals),labels=labels,readout=[contrast(vals,labels,t,w) for w in (12,60)])
 return out

def first(prefix,key,window,threshold,sign):
 valid=[(p['t'],p['methods'][key]['readout'][window]) for p in prefix if p['methods'][key]['readout'][window]['contrast'] is not None];r=next(((t,v) for t,v in valid if abs(v['contrast'])>threshold),None)
 if r is None:return dict(t=None,sign=None,classification='miss' if valid else 'abstain',strict=False,valid=len(valid))
 t,v=r;s=int(np.sign(v['contrast']));c='sham_alarm' if not sign else 'early' if t<90 else 'late' if t>120 else 'wrong_sign' if s!=sign else 'on_time' if v['pure'] else 'impure';return dict(t=t,sign=s,classification=c,strict=(c=='on_time'),valid=len(valid),**v)

def branch(host,cal,delays,A,mode,sign):
 x=host.copy();p=-70+(sign or 0)*2*np.maximum(0,1-abs(2*(T-90)/30-1));ifcomp=mode in ('near','far');
 if sign is not None:wave(x,T,p,A,delays)
 if ifcomp:wave(x,U,np.full(K,-63. if mode=='near' else 20.),A,delays)
 peak=float(np.max(abs(x)));assert peak<=1,('synthetic rail',peak)
 full_d,full_u,g,q=detect(x,cal);idx=oracle(g,K);sel=idx>=0;snr=g[idx[sel],1];err=abs(wrap(q[idx[sel]]-70-p[sel]));ds=dict(counts=[len(full_d),len(full_u),len(g)],target_count=int(sel.sum()),target_median_abs_error=float(np.median(err)) if len(err) else None,target_snr_quantiles=np.quantile(snr,[0,.25,.5,.75,1]).tolist() if len(snr) else None,rows_sha=sha(g));pr=[]
 for t in TICKS:
  d,u,g,q=detect(x[:,:t*FS],cal);row=dict(t=t,counts=[len(d),len(u),len(g)],rows_sha=sha(g),methods=score(g,q,t,ifcomp))
  # Record only diagnostics necessary for independent private assignment replay: observed times/SNR/relative azimuth.
  row['candidate']=np.column_stack([g[:,0],g[:,1],q]).tolist()
  if t==90:row['raw_prefix_sha']=sha(x[:,:t*FS])
  if t==105:
   x2=x.copy();x2[:,t*FS:]*=-.125;d2,u2,g2,q2=detect(x2[:,:t*FS],cal);row['suffix_invariance']=bool(np.array_equal(g,g2) and np.array_equal(q,q2) and np.array_equal(d,d2) and np.array_equal(u,u2));assert row['suffix_invariance']
  pr.append(row)
 alarms={}
 for label,ths in [('fixed08',[.8,.8]),('borrowed_MS',[1.7265189341198321,1.157879343900585])]:alarms[label]={k:[first(pr,k,m,th,sign) for m,th in enumerate(ths)] for k in ('oracle','seed')}
 return dict(mode=mode,sign=sign,full=ds,prefix=pr,alarms=alarms,peak_abs=peak,input_sha=sha(x))

def main(i):
 meta=json.loads((P/'selected.json').read_text())[i];dest=O/(meta['unit']);dest.mkdir(exist_ok=True)
 try:
  cal,delays,geo=geometry(meta);host,info=hostload(meta);amp=amplitude(host,delays);save(dest/'host.json',dict(meta=meta,geometry=geo,source=info,amplitude=amp));
  for mode,sign in [('untouched',None)]+[(m,s) for m in ['alone','near','far'] for s in [0,-1,1]]:
   p=dest/(mode+'-'+str(sign)+'.json');print(i,mode,sign,flush=True)
   res=branch(host,cal,delays,amp['A'],mode,sign);save(p,res)
  for m in ['alone','near','far']:
   a=[json.loads((dest/(m+'-'+str(s)+'.json')).read_text())['prefix'][2] for s in (0,-1,1)];assert len({r['raw_prefix_sha'] for r in a})==len({r['rows_sha'] for r in a})==1
  save(dest/'status.json',dict(valid=True))
 except Exception as e:
  import traceback; traceback.print_exc();save(dest/'status.json',dict(valid=False,error=str(e),type=type(e).__name__));raise
if __name__=='__main__':main(int(sys.argv[1]))
