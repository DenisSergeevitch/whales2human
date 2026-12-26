"""Plan 2, part B, half 2, once. python final.py WORKERS"""
import soundtest as s
from soundtest import *;from multiprocessing import Pool
SET=[(.48,'click',200,True,'both'),(.8,'click',200,False,'both'),(.8,'click',200,False,'rhythm')]
def one(a):
    kind,p,t0,sec,ms=a;i=sf.info(p);x,sr=sf.read(p,start=int(t0*i.samplerate),frames=int(sec*i.samplerate) if sec else -1,dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);o={}
    if len(x)<sr:return kind,p,t0,0,o
    E=levels(x,sr);z0={}
    for k in SET:
        w,st,kp,sc,nm=k;at,ref=starts(x,sr,len(E),st,w)
        if not len(at):o[k]=[-1.]*len(ms) if ms is not None else [];continue
        if (w,sc) not in z0:T,Q,z=s.PT[(w,kp,sc)];a1,_,c1,_=scan(E,at,w,ref,kp,z,T,Q,1);z0[(w,sc)]=(a1[:,0],c1[:,0])
        v=z0[(w,sc)][nm=='rhythm'];tt=at*HOP
        if ms is not None:o[k]=[float(v[np.abs(tt+w/32-m)<=.03].max(initial=-1)) for m in ms]
        else:
            b=(tt/.3).astype(int);u=np.full(b.max()+1,-1.,np.float32);np.maximum.at(u,b,v);j=np.argsort(-u)[:60];o[k]=[(float(u[q]),float(t0+q*.3)) for q in j]
    return kind,p,t0,len(x)/sr/3600,o
def init():s.PT=pickle.load(open(H/'patterns.pkl','rb'))
if __name__=='__main__':
    by={}
    for f,r,t in marks():
        if half(r)==1:by.setdefault(f,[]).append(t[0])
    J=[('call',f,0,0,m) for f,m in by.items()]+[('reef',p,300*q,300,None) for p,d in reef() if half(d)==1 for q in range(int(np.ceil(sf.info(p).duration/300)))]
    for p in sorted(glob.glob(str(R/'cache/three/dclde11/development/*/*'))):
        if re.search(r'\.(flac|wav)$',p):J+=[('dolphins',p,60*q,60,None) for q in range(int(np.ceil(sf.info(p).duration/60)))]
    t0=time.time();o=[]
    with Pool(int(sys.argv[1]),init) as pool:
        for i,z in enumerate(pool.imap_unordered(one,J,chunksize=4)):
            o.append(z)
            if i%500==0:print(i,'of',len(J),round(time.time()-t0),'s',flush=True)
    pickle.dump(o,open(H/'final.pkl','wb'));cs=[z for z in o if z[0]=='call'];src=np.array([('boats' if '/s04/' in z[1] else 'CETI' if '/remote/' in z[1] else 'clips') for z in cs for _ in by[z[1]]])
    hr={k:sum(z[3] for z in o if z[0]==k) for k in('reef','dolphins')};print('hours',hr,'marked',len(src))
    for k in SET:
        c=np.concatenate([z[4][k] for z in cs]);q={n:np.sort([v for z in o if z[0]==n for v,_ in z[4].get(k,[])])[::-1] for n in hr};print(k)
        for rate in(1,7):th=q['reef'][int(rate*hr['reef']/100)];print(f'  at {rate}/100 h (similarity {th:.3f}): found {(c>th).sum()} of {len(c)}',{n:f'{(c[src==n]>th).sum()}/{(src==n).sum()}' for n in set(src)},f"dolphins {(q['dolphins']>th).sum()/hr['dolphins']*100:.0f} per 100 h")
    H5=json.load(open(H/'hits.json'));D2={p for p,d in reef() if half(d)==1};n=sum(1 for z in H5 if z['rhythm']=='five' and z['path'] in D2);print('strict rhythm search, same reef half:',n,'hits =',round(n/hr['reef']*100,1),'per 100 h')
    from lib import match,sets;S5=sets()['five'];ok=0
    for f,m in by.items():
        x,sr=sf.read(f,dtype='float32',always_2d=True);t,d=peaks(x[:,0],sr);h=match(t,d,S5)[0];ok+=sum(any(abs(u[0]-a)<.03 for u in h) for a in m)
    print('strict rhythm search finds',ok,'of',len(src))
