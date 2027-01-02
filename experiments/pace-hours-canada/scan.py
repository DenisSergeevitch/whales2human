"""python3 scan.py STATION JOBS EVERY_MINUTES: trains of the first file of each slot on days with sperm whales"""
import sys,os,pickle,subprocess,time,re,csv,datetime,io
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from ls import ls
U='https://storage.googleapis.com/noaa-passive-bioacoustic/'; P='jasco/audio/jasco-esrf/'
def days(st):
    out=set()
    for r in csv.reader(open(f'{H}/pres/ESRF_stn{st}_SpermWhale_Presence.csv')):
        if r[0] in ('date','NA') or r[1] not in ('1','TRUE','True'): continue
        for f in ('%y,%b,%d','%Y-%m-%d','%d-%b-%y','%m/%d/%Y','%d/%m/%Y','%Y/%m/%d'):
            try: out.add(datetime.datetime.strptime(r[0],f).strftime('%Y%m%d')); break
            except ValueError: pass
        else: raise ValueError(r[0])
    return out
def one(a):
    n,size=a
    import numpy as np
    from rock250 import decode,trains,FS
    def get(lo,hi):
        for k in range(5):
            p=subprocess.run(['curl','-s','-f','-m','180','-r',f'{lo}-{hi-1}',U+n],capture_output=True)
            if p.returncode==0 and len(p.stdout)==hi-lo: return p.stdout
            time.sleep(2**k)
    from rock250 import clicks
    first=min(2000000,size); head=get(0,first)
    if head is None: return dict(file=n,error='download')
    try:
        if len(clicks(decode(head))[0])<1: return dict(file=n.split('/')[-1],seconds=0,trains=[],noise=0.,clicks=0,probe=True)
        rest=get(first,size) if size>first else b''
        if rest is None: return dict(file=n,error='download')
        x=decode(head+rest); K={}; R,c,noise=trains(x,keep=K); return dict(file=n.split('/')[-1],seconds=len(x)/FS,trains=R,noise=float(noise),clicks=c,**K)
    except Exception as e: return dict(file=n,error=repr(e))
if __name__=='__main__':
    st,J,every=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); D=days(st); seen=set(); L=[]
    for d in ls(f'{P}stn{st}/','/'):
        if isinstance(d,str) and '.250000.' in d:
            for n,s in ls(d+'audio/'):
                m=re.search(r'(\d{8})T(\d\d)(\d\d)\d\dZ\.flac$',n)
                if not m or m[1] not in D or s<3e6: continue
                slot=(m[1],(int(m[2])*60+int(m[3]))//every)
                if slot not in seen: seen.add(slot); L.append((n,s))
    L.sort(); L=L[:int(sys.argv[4])] if len(sys.argv)>4 else L; os.makedirs(f'{H}/T/stn{st}',exist_ok=True); t0=time.time()
    print('presence days',len(D),'files',len(L),'GB',round(sum(s for n,s in L)/1e9,1),flush=True)
    with Pool(J) as Q:
        for i in range(0,len(L),200):
            f=f'{H}/T/stn{st}/{i:06d}.pkl'
            if os.path.exists(f): continue
            o=Q.map(one,L[i:i+200],chunksize=1); pickle.dump(o,open(f+'.x','wb')); os.rename(f+'.x',f)
            print(i,round(time.time()-t0),'s',sum(len(q.get('trains',[])) for q in o),'trains',sum('error' in q for q in o),'errors',flush=True)
    print('ALLDONE',flush=True)
