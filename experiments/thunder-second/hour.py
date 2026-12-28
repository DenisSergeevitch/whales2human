"""hour.py KEY SIZE OUT.npz: read an hour of raw sound as a stream and keep only: click times (rule of listen.py on 10-second blocks), and the level in 0.1 s steps in four bands. 100 steps of level fill a block of 10 s; up to 26 December 2026 the step was given as 0.0998 s, which let the levels run up to 6.9 s late by the end of an hour"""
import sys,os,subprocess,urllib.request,time,numpy as np,tempfile
from scipy.signal import butter,sosfilt,sosfilt_zi,find_peaks
B='https://noaa-passive-bioacoustic.storage.googleapis.com/'; FS=197368
BA={'low':(20,200),'mid':(200,1500),'sperm':(3000,15000),'high':(25000,80000)}
def fetch(key,size,path):
    from concurrent.futures import ThreadPoolExecutor
    n=16_000_000; parts=[(a,min(size,a+n)-1) for a in range(0,size,n)]; fd=os.open(path,os.O_CREAT|os.O_RDWR); os.ftruncate(fd,size)
    def g(p):
        for k in range(40):
            try:
                d=urllib.request.urlopen(urllib.request.Request(B+key,headers={'Range':'bytes=%d-%d'%p}),timeout=60).read()
                if len(d)==p[1]-p[0]+1: os.pwrite(fd,d,p[0]); return
            except Exception: time.sleep(2)
        raise RuntimeError('range failed')
    with ThreadPoolExecutor(8) as x: list(x.map(g,parts))
    os.close(fd)
def main(key,size,out):
    t0=time.time(); path=tempfile.mktemp(suffix='.flac',dir=os.path.dirname(os.path.abspath(out)))
    try:
        fetch(key,size,path); t1=time.time(); p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','1','-'],stdout=subprocess.PIPE)
        S={k:butter(4 if k!='low' else 3,v,'band',fs=FS,output='sos') for k,v in BA.items()}; Z={k:sosfilt_zi(s)*0 for k,s in S.items()}; L={k:[] for k in BA}; C=[]; N=FS*10//98*98; off=0
        while 1:
            b=p.stdout.read(N*4)
            if len(b)<N*4: break
            x=np.frombuffer(b,'<f4').astype('f8'); E={}
            for k,s in S.items():
                y,Z[k]=sosfilt(s,x,zi=Z[k]); e=(y*y).reshape(-1,98).mean(1); E[k]=e; m=len(e)//201*201; L[k].append(e[:m].reshape(-1,201).mean(1).astype('f4'))
            a,h=E['sperm'],E['high']; ma,mb=np.median(a),np.median(h); q=np.convolve(a,np.ones(3)/3,'same'); i,_=find_peaks(q,height=20*ma,distance=120)
            C+=[off+j*98/FS for j in i if a[max(0,j-3):j+4].max()/ma>h[max(0,j-3):j+4].max()/mb]; off+=N/FS
        np.savez_compressed(out,clicks=np.array(C),step=N/FS/100,block=N/FS,**{k:np.concatenate(v) for k,v in L.items()}); print(os.path.basename(out),'clicks',len(C),'sec',round(off),'fetch',round(t1-t0),'read',round(time.time()-t1),flush=True)
    finally:
        if os.path.exists(path): os.remove(path)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),sys.argv[3])
