"""glmfull.py hours.txt OUTDIR: every flash within 100 km of S6 in the listed UTC hours: unix time, latitude, longitude, energy, area"""
import sys,numpy as np,datetime as D,re,io,h5py,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import glm as G
from concurrent.futures import ThreadPoolExecutor
def rd(k):
    try:
        b=G.get(G.B+k); h=h5py.File(io.BytesIO(b))
        la,lo=G.sc(h['flash_lat']),G.sc(h['flash_lon']); t0=re.search(r'_s(\d{4})(\d{3})(\d\d)(\d\d)(\d\d)(\d)',k); base=D.datetime(int(t0[1]),1,1,tzinfo=D.timezone.utc)+D.timedelta(days=int(t0[2])-1,hours=int(t0[3]),minutes=int(t0[4]),seconds=int(t0[5])+int(t0[6])/10)
        r=111.2*np.hypot(la-G.LA,(lo-G.LO)*np.cos(np.radians(G.LA))); t=G.sec(h['flash_time_offset_of_first_event']); m=r<100; return np.c_[base.timestamp()+t[m],la[m],lo[m],G.sc(h['flash_energy'])[m]*1e15,G.sc(h['flash_area'])[m]/1e6]
    except Exception as e: return None
if __name__=='__main__':
    out=sys.argv[2]
    with ThreadPoolExecutor(24) as p:
        for u in open(sys.argv[1]).read().split():
            f=out+'/'+u.replace(':','_')+'.npy'
            if os.path.exists(f): continue
            K=G.ls(D.datetime.strptime(u[:8],'%Y%m%d'),int(u[9:])); R=list(p.map(rd,K)); bad=sum(r is None for r in R); R=np.concatenate([r for r in R if r is not None and len(r)] or [np.zeros((0,5))]); np.save(f,R); print(u,len(K),'files',bad,'bad',len(R),'flashes',flush=True)
