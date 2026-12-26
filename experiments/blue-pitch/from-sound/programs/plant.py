"""Add calls with known pitch to real hours and see what the finder says.
Two kinds, half and half: 'made' (free shape and fall) and 'real' (a loud pilot call, transposed: its own strength curve and echoes stay).
usage: plant.py INDIR OUT.csv SEED PER_YEAR SHARD/N"""
import sys,os,glob,csv;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import finder as F,numpy as np
from scipy.signal import firwin
fs=F.FS
def made(g,s):
    """10.5 s falling and flattening part, 2.5 s pause, 6 s second part; the start swells in 0.3 to 2 s"""
    A=np.clip(g.normal(3.2,.7),1.8,4.8);tau=np.clip(g.normal(3.2,1.2),1.2,7);rise=g.uniform(.3,2);u=np.arange(19*fs)/fs;c=s-A
    f=np.where(u<10.5,c+A*np.exp(-u/tau),c-0.5-0.2*(u-13));a=np.zeros(len(u))
    for b,e,r in((0,10.5,rise),(13,19,.5)):a+=np.where((u>=b)&(u<=e),np.sin(np.pi/2*np.clip(np.minimum((u-b)/r,(e-u)/.5),0,1))**2,0)
    a*=np.clip(np.interp(u,np.arange(0,21,2),1+0.25*g.standard_normal(11)),.4,1.6);return a*np.sin(2*np.pi*np.cumsum(f)/fs+g.uniform(0,6.28)),f,A,tau
def bank(path):
    """loud pilot calls, turned along their own fitted curve; kept as strength and phase around that curve"""
    o=[]
    for r in csv.DictReader(open(path)):
        x=np.load(f"data/pilot/{r['file']}.npz")['x'].astype(float);t=float(r['start_s']);c,A,tau,s0=[float(r[k]) for k in('c','A','tau','on_off')]
        i=int((t-1)*fs);u=np.arange(12*fs)/fs-1;f=c+A*np.exp(-np.maximum(u+s0,-1.5)/tau);ph=2*np.pi*np.cumsum(f)/fs
        z=np.convolve(x[i:i+len(u)]*np.exp(-1j*ph),firwin(251,1.2,fs=fs),'same');w=np.clip(np.minimum((u+1)/.5,(11-u)/.5),0,1);o.append((z*w,f,u,float(r['chirp_hz']),float(r['mid_hz'])))
    return o
def moved(b,s,g):
    z,f,u,c1,m1=b;k=s/f[int(1*fs)];a=np.median(np.abs(z)[(u>1)&(u<8)]);return 2*np.real(z/a/2*np.exp(1j*(2*np.pi*np.cumsum(f*k)/fs+g.uniform(0,6.28)))),k,c1*k,m1*k
if __name__=='__main__':
    ind,out,seed,per,sh=sys.argv[1:6];i,n=map(int,sh.split('/'));g=np.random.default_rng(int(seed));B=bank('work/bank.csv')
    fl=sorted(f for f in glob.glob(ind+'/*.npz') if 'tmp' not in f);pick=[]
    for y in sorted({os.path.basename(f)[:4] for f in fl}):
        c=[f for f in fl if os.path.basename(f)[:4]==y];pick+=sorted(g.choice(c,min(int(per),len(c)),replace=False).tolist())
    w=csv.writer(open(out,'w'));w.writerow(['file','kind','true_start_s','true_1s','true_mid','fall','tau','level_in','found']+F.FIELDS[1:])
    W=np.hanning(F.NW+1)[:-1].sum()
    for k,f in list(enumerate(pick))[i::n]:
        r=np.random.default_rng([int(seed),k]);x=np.load(f)['x'].astype(float)
        if x.std()==0 or len(x)<fs*3600:continue
        own=F.run(f);P,Fq,T=F.spec(x);_,N=F.whiten(P);b=(Fq>38)&(Fq<50);nz=lambda t:10**(N[np.searchsorted(T,t)][b].mean()/10)
        y=x.copy();rows=[];t=70+r.uniform(0,20)
        while t<3600:
            s=r.uniform(38,50);lv=r.uniform(8,26)
            if r.random()<.5:m,ff,A,tau=made(r,s);kind,t1,tm,off='made',float(ff[fs]),float(ff[int(5.5*fs)]),0
            else:m,kk,t1,tm=moved(B[r.integers(len(B))],s,r);kind,A,tau,off='real',0,0,1
            m=m*np.sqrt(nz(t)*10**(lv/10))/(W/2);j=int((t-off)*fs);y[j:j+len(m)]+=m;rows.append([kind,t,t1,tm,A,tau,lv]);t+=r.uniform(32,55)
        got=F.run(f,x=y)
        for q in rows:
            if any(abs(o[1]-q[1])<4 for o in own):continue        # a real call begins there as well: undecidable
            c=sorted([h for h in got if abs(h[1]-q[1])<3 and abs(h[15]-q[3])<2.5],key=lambda h:abs(h[1]-q[1]))
            w.writerow([os.path.basename(f)[:-4]]+[q[0]]+[round(float(v),3) for v in q[1:]]+([1]+c[0][1:] if c else [0]+['']*(len(F.FIELDS)-1)))
