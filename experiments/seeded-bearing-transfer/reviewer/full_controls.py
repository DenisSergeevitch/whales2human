"""Independent full-recording source controls, uses same previously frozen implementation not producer scoring."""
import os,json,sys,hashlib,base64,math
from pathlib import Path
import numpy as np,soundfile as sf
P=Path(os.environ['WHALE_TRANSFER_REVIEW_DIR']).resolve(); import independent as I
prod=Path(os.environ['WHALE_TRANSFER_WORK']).resolve(); report=[]; diffs=[]
for rec,units in I.selected().items():
 meta={r['key']:r for r in json.loads((P/(rec+'.selected-metadata.json')).read_text())}
 for unit in units:
  obj=meta[unit]; raw=prod/'raw'/(unit+'.flac');data=raw.read_bytes()
  sha=hashlib.sha256(data).hexdigest(); assert len(data)==int(obj['size']) and base64.b64encode(hashlib.md5(data).digest()).decode()==obj['md5Hash']
  with sf.SoundFile(raw) as f:
   assert f.format=='FLAC' and f.channels==4 and f.samplerate==I.FS and len(f)>=160*I.FS
   f.seek(10*I.FS);host=np.ascontiguousarray(f.read(150*I.FS,dtype='float32',always_2d=True).T)
  g=I.geometry(rec,unit);check=I.fcheck(host);assert check['gate'];B,Q,A=I.amplitude(host,g); pp=prod/'output'/unit; old=json.loads((pp/'host.json').read_text()); assert sha==old['source']['sha256'] and check['slice_sha']==old['source']['slice_sha'] and check['constant']==old['source']['joint_constant'] and check['rail']==old['source']['rail']
  assert all(abs(v-old['amplitude'][k])<1e-14 for k,v in [('B',B),('Q',Q),('A',A)])
  amps=[]; mxd=0.; unitinfo={'rec':rec,'unit':unit,'sha':sha,'B':B,'Q':Q,'A':A,'gate':check,'branches':[]}
  for phi,dly in zip(old['geometry']['angles'],old['geometry']['offset_samples']):
   off=I.delays(g,phi);mxd=max(mxd,float(np.max(abs(off-dly))))
   tau=np.array([off[j]-off[i] for i,j in I.lander.PAIRS]);native=-(tau/I.FS)@I.lander.PINV.T*I.lander.C;v=native@g['M'].T;v/=np.linalg.norm(v);recovered=I.wrap(math.degrees(math.atan2(float(v@g['b']),float(v@g['a'])))+90);assert abs(I.wrap(recovered-phi))<1e-8
  assert mxd<1e-9;unitinfo['geometry_offset_maxdiff_samples']=mxd
  for cond,sgn in [('untouched',0)]+[(c,s) for c in ('alone','near','far') for s in (0,-1,1)]:
   name=f'{cond}-{sgn if cond!="untouched" else None}.json'; p=pp/name
   if not p.exists(): raise FileNotFoundError(p)
   full=json.loads(p.read_text()); x=I.synth(host,cond,sgn,g,A);q,bear,cnt,quiet=I.observe(x,g); oracle=I.assign(q,bear,150,cond,'oracle'); c=sum(v is not None for v in oracle[0]); errs=[abs(v-sgn*2*max(0.,min((j+.33-90)/15,(120-j-.33)/15))) for j,v in enumerate(oracle[0]) if v is not None]; snr=[e[1] for e in oracle[2] if e is not None]
   target={'target_count':c,'target_median_abs_error':I.median(errs),'target_snr_quantiles':np.percentile(snr,[0,25,50,75,100]).tolist() if snr else None}
   # For untouched producer may define error as None or phantom; count/row hashes still authoritative.
   f=full['full']; assert c==f['target_count'] and cnt==f['counts'] and I.H(q)==f['rows_sha'] and I.H(x)==full['input_sha']
   if cond!='untouched': assert abs(target['target_median_abs_error']-f['target_median_abs_error'])<1e-9 if c else f['target_median_abs_error'] is None
   mxd=0
   if snr and f['target_snr_quantiles'] is not None:
    mxd=max(abs(np.array(target['target_snr_quantiles'])-np.array(f['target_snr_quantiles']))); assert mxd<1e-9,(unit,cond,sgn,target['target_snr_quantiles'],f['target_snr_quantiles'])
   unitinfo['branches'].append({'condition':cond,'sign':sgn,'waveform_sha':I.H(x),'row_sha':I.H(q),'counts':cnt,'peak':float(np.max(abs(x))),**target}); assert float(np.max(abs(x)))<=1
  report.append(unitinfo); print(unit,'B/Q/A',B,Q,A,'alone sham',unitinfo['branches'][1]['target_count'],unitinfo['branches'][1]['target_median_abs_error'],flush=True)
print(json.dumps(report,indent=2,sort_keys=True));
