"""Frozen finder over every finished hour, forward and backward, plus the finder-free spectrum; one small file per hour, so it can run while the download goes on.
usage: scan.py INDIR OUTDIR WORKERS"""
import sys,os,glob,csv,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,multiprocessing as mp,finder as F
from scipy.signal import spectrogram
def one(a):
    f,o=a;n=os.path.basename(f)[:-4];z=np.load(f);x=z['x'].astype(np.float64);t0=int(z['t0'])
    L=len(x)/F.FS;pad=int(n[-2:])*3600-t0                      # seconds before the hour begins
    A=F.run(f,F.CUT,False,x);R=F.run(f,F.CUT,True,x)
    fq,_,P=spectrogram(x[pad*250:(pad+3600)*250],250,window='hann',nperseg=1024,noverlap=512,nfft=2048);D=10*np.log10(P+1e-12);m=np.median(D,1)
    json.dump({'file':n,'pad':pad,'t0':t0,'seconds':L,'zeros':int(z['zeros']),'n':int(z['n']),'sha':str(z['sha']),'fwd':A,'rev':R,'up90':np.round(np.percentile(D,90,axis=1)-m,3).tolist(),'med':np.round(m,3).tolist()},open(f'{o}/{n}.tmp','w'));os.replace(f'{o}/{n}.tmp',f'{o}/{n}.json')
if __name__=='__main__':
    i,o,w=sys.argv[1],sys.argv[2],int(sys.argv[3]);os.makedirs(o,exist_ok=True)
    J=[(f,o) for f in sorted(glob.glob(i+'/*.npz')) if 'tmp' not in f and not os.path.exists(f"{o}/{os.path.basename(f)[:-4]}.json")]
    with mp.Pool(w) as p:p.map(one,J,chunksize=1)
    print(len(J),'hours')
