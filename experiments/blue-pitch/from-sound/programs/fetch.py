"""Read single hours of MBARI's 2 kHz day files with byte ranges, cut them to 250 Hz and keep only that.
usage: fetch.py LIST.csv OUTDIR SHARD NSHARDS     LIST: date,hour
Each output .npz: x (float32, 250 Hz, counts of the 24-bit file), t0 (second of the day of x[0]), sha256 of the bytes read, zeros."""
import threading,sys,csv,hashlib,urllib.request,os,time,concurrent.futures as cf
import numpy as np
from scipy.signal import firwin,upfirdn
BASE='https://pacific-sound-2khz.s3.us-west-2.amazonaws.com/'
HEAD=332;FS=2000;DEC=8;PAD=64   # seconds of context on either side
GATE=threading.Semaphore(2)
TAPS=firwin(1601,110,fs=FS,window=('kaiser',9.0)).astype(np.float64)   # flat to about 100 Hz, stops well below 140 Hz
def get(url,a,b):
    for k in range(6):
        try:
            r=urllib.request.Request(url,headers={'Range':f'bytes={a}-{b}'})
            d=urllib.request.urlopen(r,timeout=60).read()
            if len(d)==b-a+1:return d
        except Exception as e:err=e
        time.sleep(1.5*(k+1))
    raise RuntimeError(url)
def one(job):
    date,hour,out=job
    f=f'{out}/{date}_{int(hour):02d}.npz'
    if os.path.exists(f):return 0
    y,m,d=date.split('-')
    key=f'{y}/{m}/MARS-{y}{m}{d}T000000Z-2kHz.wav'
    s0=max(0,int(hour)*3600-PAD);s1=min(86400,(int(hour)+1)*3600+PAD)
    b=get(BASE+key,HEAD+s0*FS*3,HEAD+s1*FS*3-1)
    with GATE:
        a=np.frombuffer(b,np.uint8).reshape(-1,3)
        v=(a[:,0].astype(np.int32)<<8|a[:,1].astype(np.int32)<<16|a[:,2].astype(np.int32)<<24)>>8
        z=(v==0)
        # a missing stretch is a run of zeros; count samples in runs of 100 or more
        e=np.flatnonzero(np.diff(np.concatenate([[0],z.view(np.int8),[0]])));runs=e[1::2]-e[::2];zero=int(runs[runs>=100].sum())
        x=v.astype(np.float64);x-=x[~z].mean() if (~z).any() else 0;x[z]=0 if zero else x[z]
        y250=upfirdn(TAPS,x,1,DEC)[(len(TAPS)-1)//2//DEC:][:len(x)//DEC].astype(np.float32)
        np.savez(f+'.tmp.npz',x=y250,t0=s0,sha=hashlib.sha256(b).hexdigest(),zeros=zero,n=len(v),key=key);os.replace(f+'.tmp.npz',f)
    return len(b)
if __name__=='__main__':
    L,out,i,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);os.makedirs(out,exist_ok=True)
    jobs=[(r['date'],r['hour'],out) for r in csv.DictReader(open(L))][i::n]
    np.random.default_rng(1).shuffle(jobs)   # random order, so that a stopped run is still a random sample
    t=time.time()
    with cf.ThreadPoolExecutor(int(sys.argv[5]) if len(sys.argv)>5 else 12) as p:tot=sum(p.map(one,jobs))
    print(len(jobs),'hours',round(tot/1e6),'MB',round(time.time()-t),'s')
