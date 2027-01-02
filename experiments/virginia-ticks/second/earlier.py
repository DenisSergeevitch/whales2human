"""After the comparison, no vote: test C with windows that begin 2, 4 and 10 ms before the time in the table"""
import json,os,collections,numpy as np,soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import butter,sosfiltfilt
S=os.environ['TICKS'].rstrip('/')+'/'
def one(a):
    (rec,name),rows=a; y=sf.read(S+f"sound/{rec}.{name}.flac",dtype='float32')[0].T; y=sosfiltfilt(butter(4,(1500,7600),'band',fs=16000,output='sos'),y,axis=1); z=np.load(S+f"second/clicks-{rec}.npz"); out=[]
    for r in rows:
        k=np.round(z[str(r['j'])][:,0]*16000).astype(int); k=k[(k>400)&(k<y.shape[1]-600)]; res={}
        for lo in (32,64,160):
            w=np.stack([y[:,i-lo:i+352] for i in k]); q=np.fft.irfft(abs(np.fft.rfft(w,8192,axis=2))**2,axis=2)[:,:,:400]; m=(q/q[:,:,:1]).mean((0,1)); i=30+int(m[30:145].argmax()); res[str(lo)]=(float(m[i]),i/16,float(m[2*i-2:2*i+3].max()))
        e=np.stack([np.convolve((y[:,i-160:i+160]**2).sum(0),np.ones(8)/8,'same') for i in k]); d=int(round(r['t_delay']*16)); before=e[:,160-d-6:160-d+7].max(1); at=e[:,150:171].max(1); after=e[:,min(160+d-6,306):160+d+7].max(1)
        out.append(dict(role=r['role'],interval=r['interval'],day=rec+name[:8],res=res,second=float(np.mean(before>after))))
    return out
if __name__=='__main__':
    for f in ('virginia','listed','pilot','north','sperm'):
        g=collections.defaultdict(list)
        for r in json.load(open(S+f'second/measured-{f}.json')): g[r['recorder'],r['recording']].append(r)
        with ProcessPoolExecutor(4) as p: R=[x for v in p.map(one,g.items()) for x in v]
        for tag,q in (('slow 1.5-2',[r for r in R if r['role']=='slow' and r['interval']<=2]),('slow 2-3',[r for r in R if r['role']=='slow' and r['interval']>2]),('others',[r for r in R if r['role']!='slow'])):
            if not q: continue
            s=[]
            for lo in ('32','64','160'):
                d=[r['res'][lo][0]>.2 and r['res'][lo][2]<.1 for r in q]; y=[r['res'][lo][1] for r,k in zip(q,d) if k]; s.append(f"{int(lo)/16:g} ms before: {sum(d)} of {len(q)}, highest {max(r['res'][lo][0] for r in q):.2f}, delays {np.percentile(y,[10,50,90]).round(2) if y else ''}")
                if tag=='slow 1.5-2' and lo=='160' and f=='virginia':
                    x=np.array(d,float); w=np.random.default_rng(5).integers(len(x),size=(4000,len(x))); s.append('share %.2f (%.2f to %.2f)'%(x.mean(),*np.percentile(x[w].mean(1),[2.5,97.5])))
            print(f,tag,'|',' | '.join(s),'| clicks timed on the second beat, middle train %.0f%%'%(100*np.median([r['second'] for r in q])))
