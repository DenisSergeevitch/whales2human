"""flashes seen by GOES-16 near site S6. glm.py scan DAY.. | full DAY:HH.. ; writes unix time, km from S6, energy"""
import sys,re,io,urllib.request,datetime as D,numpy as np,h5py,time
from concurrent.futures import ThreadPoolExecutor
B='https://noaa-goes16.s3.amazonaws.com/'; LA,LO=28.386,-89.685; OUT=''
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(u,timeout=30).read()
        except Exception: time.sleep(1+k)
def ls(day,hh):
    t=get(B+'?list-type=2&prefix=GLM-L2-LCFA/%d/%03d/%02d/'%(day.year,day.timetuple().tm_yday,hh)).decode(); return re.findall(r'<Key>([^<]+)',t)
def sc(v):
    a=v[()].astype('f8') if v.attrs.get('_Unsigned',b'') not in (b'true','true') else v[()].astype(v.dtype.str.replace('i','u')).astype('f8')
    return a*float(np.ravel(v.attrs.get('scale_factor',1))[0])+float(np.ravel(v.attrs.get('add_offset',0))[0])
def sec(v):
    """offsets in seconds: the files give milliseconds up to October 2018 and seconds from November 2018"""
    u=v.attrs['units']; u=u.decode() if isinstance(u,bytes) else str(u); return sc(v)/{'milliseconds':1000.,'seconds':1.}[u.split()[0]]
def rd(k):
    b=get(B+k)
    if not b: return []
    h=h5py.File(io.BytesIO(b)); la,lo=sc(h['flash_lat']),sc(h['flash_lon'])
    t0=re.search(r'_s(\d{4})(\d{3})(\d\d)(\d\d)(\d\d)(\d)',k); base=D.datetime(int(t0[1]),1,1,tzinfo=D.timezone.utc)+D.timedelta(days=int(t0[2])-1,hours=int(t0[3]),minutes=int(t0[4]),seconds=int(t0[5])+int(t0[6])/10)
    r=111.2*np.hypot(la-LA,(lo-LO)*np.cos(np.radians(LA))); t=sec(h['flash_time_offset_of_first_event']); e=sc(h['flash_energy']); m=r<60
    return [(base.timestamp()+a,b,c) for a,b,c in zip(t[m],r[m],e[m]*1e15)]
if __name__=='__main__':
    mode=sys.argv[1]; J=[]
    with ThreadPoolExecutor(12) as p:
        if mode=='scan':
            days=[D.datetime.strptime(d,'%Y%m%d') for d in sys.argv[2:]]; L=p.map(lambda a:(a,ls(*a)),[(d,h) for d in days for h in range(24)])
            keys=[k for a,x in L for k in x[::30]]
        else:
            L=p.map(lambda a:ls(D.datetime.strptime(a.split(':')[0],'%Y%m%d'),int(a.split(':')[1])),sys.argv[2:]); keys=[k for x in L for k in x]
        R=[r for x in p.map(rd,keys) for r in x]
    R=np.array(sorted(R)); np.save(OUT+mode+'_'+sys.argv[2].replace(':','_')+'.npy',R); print(len(keys),'files',len(R),'flashes within 60 km',(R[:,1]<20).sum() if len(R) else 0,'within 20')
    if mode=='scan' and len(R):
        h=np.array([D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y%m%d:%H') for t in R[:,0]])
        for u in np.unique(h): m=(h==u)&(R[:,1]<15); print(u,m.sum(),end='; ')
