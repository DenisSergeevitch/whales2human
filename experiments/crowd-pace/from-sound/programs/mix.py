"""mix.py JOBS.csv SOUND_FOLDER UNMIXED.pkl OUT.pkl PART PARTS : add the sound of a lone whale to another recording of the same recorder, sample by sample, levels as recorded, and let the author's finder measure the sum.
Row of JOBS: mix, lone, host, group. A track of the mix belongs to the planted whale, or to a whale of the host, when at least half of its clicks are clicks in that whale's own beam before mixing (within 2 ms). Otherwise it belongs to no whale."""
import csv,os,pickle,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chain
J,S,U,O,a,b=*sys.argv[1:5],int(sys.argv[5]),int(sys.argv[6])
u=pickle.load(open(U,'rb')); cal,R=u['cal'],u['rec']; box=f'{O}.{a}.box'; os.makedirs(box,exist_ok=True)
jobs=sorted(csv.DictReader(open(J)),key=lambda r:(r['host'],r['lone'])); hosts=sorted({r['host'] for r in jobs}); mine=set(hosts[a::b]); out=[]; last=(None,None); t0=time.time()
def share(t,x):
    if not len(x): return 0.0
    i=np.searchsorted(x,t); lo=x[np.clip(i-1,0,len(x)-1)]; hi=x[np.clip(i,0,len(x)-1)]
    return float((np.minimum(abs(t-lo),abs(t-hi))<=0.002).mean())
for r in jobs:
    if r['host'] not in mine: continue
    if last[0]!=r['host']: last=(r['host'],chain.sound(f"{S}/{r['host']}.flac"))
    x=chain.sound(f"{S}/{r['lone']}.flac"); h=last[1]; n=min(x.shape[1],h.shape[1])
    d,noise=chain.clicks(x[:,:n]+h[:,:n]); W=chain.found(d,noise,cal,r['lone'],box)
    p,q=R[r['lone']]['whales'],R[r['host']]['whales']; T=[]
    for w in W:
        t=w['clicks']; sp=max([share(t,v['all']) for v in p]+[0.0]); sh=[share(t,v['all']) for v in q]; m=max(sh+[0.0])
        T.append(dict(interval=w['interval'],uneven=w['uneven'],clicks=len(t),snr=float(w['row'][11]),steady=w['row'][8],planted=sp,host=m,which='planted' if sp>=.5 and sp>=m else f'host{int(np.argmax(sh))}' if m>=.5 else 'none'))
    out.append(dict(mix=r['mix'],lone=r['lone'],host=r['host'],group=r['group'],seconds=n/16000,n=len(d),noise=float(np.median(noise)),tracks=T))
pickle.dump(out,open(f'{O}.{a}','wb')); os.rmdir(box); print(len(out),'mixes',round(time.time()-t0,1),'s')
