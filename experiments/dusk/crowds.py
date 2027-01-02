"""crowds.py SpermWhale_5minBin.csv [--real]: the vote of plan-2.md. Without --real only false hours of the day are computed"""
import sys,datetime as D,numpy as np
from listen import suntimes
P=dict(HZ=(41.06,-66.35,890),OC=(40.23,-67.98,880),NC=(39.83,-69.98,900),BC=(39.19,-72.23,1000),WC=(38.37,-73.37,1040),NFC=(37.16,-74.47,1110),HAT=(35.30,-74.88,1210),GS=(33.67,-76.00,930),BP=(32.11,-77.09,950),BS=(30.58,-77.39,1050),JAX=(30.28,-80.22,750))
WIN=((-2.5,-1.1),(-.7,0.),(.4,1.8)); rng=np.random.default_rng(12); REAL='--real' in sys.argv
L=open(sys.argv[1]).read().split('\n'); h=[x.split('_')[-1] for x in L[0].strip().split(',')[1:]]; X=np.genfromtxt([l.split(',',1)[1] for l in L[1:] if l.strip()],delimiter=',',dtype='f4'); n=len(X); nb=n//1152+3; t=(np.arange(n)+.5)/12
doy=np.array([(D.date(2016,5,1)+D.timedelta(days=int(i))).timetuple().tm_yday for i in range(n//288+2)],float)
def clock(k,ev): s=suntimes(doy,*P[k][:2])[ev][(t//24).astype(int)]; w=(t%24-s+12)%24-12; return (w if ev==0 else -w),((t-w)//96).astype(int)+1   # sunset is mirrored: minutes after it stand for minutes before sunrise
C={ev:[clock(k,ev) for k in h] for ev in (0,1)}
def tab(j,ev,lo,shift=0):
    y=X[:,j]; ok=np.isfinite(y); w,b=C[ev][j]; w=(w-shift+12)%24-12; out=[]
    for a,z in WIN: m=ok&(w>=a)&(w<z); out.append([np.bincount(b[m],y[m]>lo,nb),np.bincount(b[m],minlength=nb)])
    return np.array(out)
def rate(T,wt=None):
    o=np.zeros(3)
    for q in T:
        c=q.sum(2) if wt is None else q@wt
        if (c[:,1]>0).all(): o+=c[:,0]/c[:,1]*c[1,1]
    return o
def three(o): return np.array([o[1]/((o[0]+o[2])/2)-1,o[1]/o[0]-1,o[1]/o[2]-1])
def show(nm,T):
    o=three(rate(T)); b=np.array([three(rate(T,np.bincount(rng.integers(0,nb,nb),minlength=nb).astype(float))) for _ in range(2000)]); q=np.nanpercentile(b,[2.5,97.5],axis=0)*100; p=(1+(b>=0).sum(0))/2001
    print('  %-22s both sides %+.0f%% (%+.0f to %+.0f) | early side %+.0f%% (%+.0f to %+.0f) p %.4f | late side %+.0f%% (%+.0f to %+.0f) p %.4f'%(nm,100*o[0],*q[:,0],100*o[1],*q[:,1],p[1],100*o[2],*q[:,2],p[2]),flush=True)
al=range(len(h))
for ev,nm in ((0,'SUNRISE'),(1,'SUNSET, early side is after dusk')):
    for lo in (300,600,1200,19):
        f=np.array([three(rate([tab(j,ev,lo,s) for j in al])) for s in range(3,22)]); print('%s, more than %d clicks: false hours, both sides mean %+.1f%%, error %.1f%%; one side error %.1f%%'%(nm,lo,100*f[:,0].mean(),100*f[:,0].std(),100*f[:,1].std()),flush=True)
        if not REAL: continue
        show('VOTE all eleven' if ev==0 and lo==300 else 'all eleven',[tab(j,ev,lo) for j in al])
        if lo==300:
            for j in al:
                if (X[:,j]>300).sum()>=3000: show('%s, %d m'%(h[j],P[h[j]][2]),[tab(j,ev,lo)])
            g=np.arange(-4,4.01,.5); print('  by half hours, % of bins:',' '.join('%+.1f:%.2f'%(c,100*np.mean([np.nanmean(np.where(np.isfinite(X[:,j]),X[:,j]>300,np.nan)[abs(C[ev][j][0]-c)<=.25]) for j in al])) for c in g))
