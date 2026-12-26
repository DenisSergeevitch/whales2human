"""Does the sound run on across every 600 s mark (the originals are 10 min files) and across midnight?
3 random days for each hydrophone (seed 1577), 143 marks a day, 2 s on either side; and 3 random midnights a year.
A wrong clock would leave a gap, a repeat or a jump there. Jump = error of a linear prediction at the mark against the same error elsewhere in the piece."""
import csv,sys,hashlib,urllib.request,numpy as np,concurrent.futures as cf,datetime as dt,json,time
from scipy.linalg import solve_toeplitz
from scipy.signal import lfilter
d=sorted(r['key'][13:21] for r in csv.DictReader(open('data/bucket_2khz.csv')) if r['size']=='518400332');S=set(d)
g=np.random.default_rng(1577);E={1:('20150728','20170613'),2:('20170614','20240806'),3:('20250411','20261231')}
SHA={}
nxt=lambda q:(dt.datetime.strptime(q,'%Y%m%d')+dt.timedelta(1)).strftime('%Y%m%d')
def get(day,s0,s1):                                             # samples s0..s1 of a day
    u=f'https://pacific-sound-2khz.s3.us-west-2.amazonaws.com/{day[:4]}/{day[4:6]}/MARS-{day}T000000Z-2kHz.wav'
    for k in range(5):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={332+s0*3}-{332+s1*3-1}'}),timeout=40).read();break
        except Exception:time.sleep(1+k)
    SHA[(day,s0)]=hashlib.sha256(b).hexdigest();a=np.frombuffer(b,np.uint8).reshape(-1,3);return ((a[:,0].astype(np.int32)<<8|a[:,1].astype(np.int32)<<16|a[:,2].astype(np.int32)<<24)>>8).astype(float)
def test(x,m):
    """rank of the largest prediction error within 20 ms of sample m among all windows of that length; longest run of equal samples"""
    y=x-x.mean();n=24;r=np.correlate(y,y,'full')[len(y)-1:len(y)+n];r[0]*=1+1e-6;a=solve_toeplitz(r[:n],r[1:n+1]);e=np.abs(lfilter(np.r_[1,-a],1,y))[n:];k=40
    w=np.lib.stride_tricks.sliding_window_view(e,2*k).max(1);at=e[m-n-k:m-n+k].max();far=np.r_[w[:m-n-3*k],w[m-n+k:]][::k]
    q=np.flatnonzero(np.diff(np.r_[1,np.diff(x)!=0,1]));run=int(np.max(np.diff(np.flatnonzero(np.r_[1,np.diff(x)!=0,1]))));return float((far>=at).mean()),float(at/np.median(e)),run
jobs=[]
for k,(a,b) in E.items():
    c=[q for q in d if a<=q<=b]
    for day in sorted(g.choice(c,3,replace=False).tolist()):jobs+=[('mark',k,day,j*600) for j in range(1,144)]
for y in range(2015,2027):
    c=[q for q in d if q[:4]==str(y) and nxt(q) in S]
    for day in sorted(g.choice(c,3,replace=False).tolist()):jobs.append(('midnight',0,day,86400))
def f(j):
    k,h,day,s=j
    x=get(day,s*2000-4000,s*2000+4000) if k=='mark' else np.r_[get(day,86400*2000-4000,86400*2000),get(nxt(day),0,4000)]
    c=test(x,4000);o=test(x,1500);return [k,h,day,s]+list(c)+list(o)+[SHA[(day,s*2000-4000)] if k=='mark' else SHA[(day,86400*2000-4000)]+' '+SHA[(nxt(day),0)]]
with cf.ThreadPoolExecutor(24) as p:R=list(p.map(f,jobs))
w=csv.writer(open(sys.argv[1] if len(sys.argv)>1 else 'data/clock.csv','w'));w.writerow(['what','hydrophone','day','second','rank','jump','longest_equal_run','rank_control','jump_control','run_control','sha256']);w.writerows(R)
import pandas as pd;D=pd.DataFrame(R,columns=['what','hyd','day','sec','rank','jump','run','rc','jc','runc','sha'])
for (a,b),q in D.groupby(['what','hyd']):print(a,b,len(q),'marks; share with rank under 5%%: %.3f (control place %.3f)'%((q['rank']<.05).mean(),(q.rc<.05).mean()),'median jump %.2f control %.2f'%(q.jump.median(),q.jc.median()),'largest jump %.1f control %.1f'%(q.jump.max(),q.jc.max()),'longest run of equal samples',q.run.max())
