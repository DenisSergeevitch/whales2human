"""direction.py ADEON_DIR: does the echo of each found Blake call come from the direction a surface echo must have? Rule in README.md.
ADEON_DIR holds lander.py, calibration.json, verticals.json of whales2human (T-1254, by @abarsegov), unchanged. -> blake_direction.csv"""
import sys,json,pandas as pd,numpy as np,soundfile as sf
sys.path.insert(0,sys.argv[1]);import lander
from scipy.optimize import brentq
CAL=json.load(open(sys.argv[1]+'/calibration.json'));VER=json.load(open(sys.argv[1]+'/verticals.json'));H=868.;C=1500.
def cal(f):
    d=f.split('.')[1][:8];k='bleAMAR384' if '384' in f else 'bleAMAR705';c={a:np.array(b) if a in('T','up') else b for a,b in CAL[k].items()}
    if '384' in f:c['up']=np.array(VER['to 25 September 2019' if d<='20190925' else '3 to 23 October 2019' if d<='20191023' else 'from 28 October 2019' if d<'20191105' else 'from 5 November 2019'])
    c['up']=c['up']/np.linalg.norm(c['up']);return c
def want(e1,D):
    """elevation of the surface echo from that of the click, the delay and the water depth, straight rays, level sea floor"""
    s,c=np.sin(np.radians(e1)),np.cos(np.radians(e1))
    def g(r):z=H-r*s;return np.hypot(r*c,H+z)-r-C*D/1e3        # r = slant range, z = depth of the whale
    r1=H/s if s>0.01 else 60000.
    try:r=brentq(g,1.,r1*.9999)
    except ValueError:return np.nan
    return np.degrees(np.arctan2(2*H-r*s,r*c))
def meas(r,shift=0,sign=1):
    d,u,up=DET[r.file];t=np.array(r.t);D=r.delay+shift;az,el=lander.azel(u,up);O=[]
    for v in t:
        p=v+sign*D/1e3
        if np.abs(t-p).min()<=.015 or len(d)==0:continue
        i=np.argmin(np.abs(d[:,0]-v));j=np.argmin(np.abs(d[:,0]-p))
        if abs(d[i,0]-v)<=.004 and abs(d[j,0]-p)<=.006 and i!=j:O.append((az[i],el[i],az[j],el[j]))
    if len(O)<3:return dict(n=len(O),verdict='not measured')
    O=np.array(O);da=lander.ad(O[:,2]-O[:,0]);e1,e2=np.median(O[:,1]),np.median(O[:,3]);w=want(e1,D)
    ok=e2-e1>=5 and abs(np.median(da))<=15 and abs(e2-w)<=10
    return dict(n=len(O),e1=e1,e2=e2,want=w,bearing=np.median(da),verdict='right' if ok else 'wrong')
A=pd.read_pickle('../cache/count/all_calls_echo_full.pkl');B=A[A.file.str.contains('AMAR')&~A.hold.astype(bool)]
E=B[B.has_echo];DET={}
for f,p in E.groupby('file').path.first().items():
    x,fs=sf.read(p,dtype='float32',always_2d=True);assert fs==16000 and x.shape[1]==4;d,_=lander.detect(x.T);DET[f]=(*lander.directions(lander.usable(d),cal(f)),cal(f)['up'])
R=[]
for r in E.itertuples():
    q=dict(file=r.file,start=round(r.start,2),clicks=r.clicks,delay=r.delay,**meas(r))
    for s in(-45,-30,30,45):q[f'm{s}']=meas(r,s)['verdict']
    q['before']=meas(r,0,-1)['verdict'];R.append(q)
R=pd.DataFrame(R);R.to_csv('blake_direction.csv',index=False);pd.set_option('display.width',220);print(R.drop(columns=['m-45','m-30','m30','m45','before']).round(1).to_string());print(R.verdict.value_counts().to_dict())
for k in('m-45','m-30','m30','m45','before'):print(k,R[k].value_counts().to_dict())
R['date']=R.file.str[8:16];g=R.groupby('date').verdict.value_counts().unstack(fill_value=0);print(g.to_string())
