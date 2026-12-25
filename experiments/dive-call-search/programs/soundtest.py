"""Plan 2, part B. python soundtest.py choose PART PARTS | read"""
from fp import *;import pickle,time,zlib
WI=(.48,.64,.8,.96);ST={'click':0,160:.16,80:.08,40:.04,20:.02};KE=(100,200,300);raw=R/'one-detector-high/raw'
half=lambda s:zlib.crc32(str(s).encode())%2
def patterns(win,keep,which='five'):
    d,C,S=tags();k=[i for i,c in enumerate(C) if d.vertical_ms.iloc[i]>.2 and (which!='five' or (len(c)==5 and np.diff(c).min()>=.05 and np.diff(c).max()<=.125 and np.diff(c).std()/np.diff(c).mean()<=.25))]
    return np.stack([draw(C[i],S[i],win) for i in k])
def starts(x,sr,F,st,win):
    if st=='click':t,q=peaks(x,sr);t=t[q>=9]*FR;return np.unique(np.maximum(np.round((t-1.3*win/32)/HOP).astype(np.int64),0)),1
    return np.arange(0,F,round(ST[st]/HOP),dtype=np.int64),0
def reef():
    P=sorted(glob.glob(str(R/'cache/three/reef/*')));g=lambda p:(re.search(r'_(20\d{6}|\d{6})(?=T|\d{6})',os.path.basename(p)) or [0,os.path.basename(p)])[1];return [(p,g(p)) for p in P if re.search(r'\.(flac|wav)$',p)]
def marks():
    c=pd.read_csv(H.parent/'dominica-remine/clean_calls.csv');c=c[c.five].copy();o=[];seen=[]
    for _,r in c.iterrows():
        t=np.array([float(v) for v in r.clicks_s.split()]);g=np.diff(t)
        if any(np.abs(g-s).max()<.0015 for s in seen):continue
        seen.append(g);f=[p for p in raw.glob('*/'+r.file)][0];o.append((str(f),str(r.rec),t))
    return o
def job(a):
    kind,p,t0,sec,ms=a;i=sf.info(p);x,sr=sf.read(p,start=int(t0*i.samplerate),frames=int(sec*i.samplerate) if sec else -1,dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);E=levels(x,sr);o={}
    for w in WI:
        for st in ST:
            at,ref=starts(x,sr,len(E),st,w)
            if not len(at):continue
            for sc in(False,True):
                for k in KE:
                    if k!=200 and (sc or st!='click'):continue
                    T,Q,z=PT[(w,k,sc)];s,_,c,_=scan(E,at,w,ref,k,z,T,Q,1);tt=at*HOP
                    for nm,v in(('both',s[:,0]),('rhythm',c[:,0])):
                        if nm=='rhythm' and (sc or k!=200):continue
                        if ms is not None:o[(w,st,k,sc,nm)]=[float(v[np.abs(tt+w/32-m)<=max(.03,ST[st]/2+.02)].max(initial=-1)) for m in ms]
                        else:
                            b=(tt/.3).astype(int);u=np.full(b.max()+1,-1.,np.float32);np.maximum.at(u,b,v);o[(w,st,k,sc,nm)]=np.sort(u)[::-1][:60]
    return kind,os.path.basename(p),len(x)/sr/3600,o
def setup():
    global PT;PT={};P=[p for p,d in reef() if half(d)==0][:4];bg=[]
    for p in P:
        x,sr=sf.read(p,start=600*48000,frames=300*48000,dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);bg.append((x,sr,levels(x,sr)))
    for w in WI:
        J=[]
        for x,sr,E in bg:at,_=starts(x,sr,len(E),'click',w);at=np.ascontiguousarray(at[:4000]);o=np.empty((len(at),1024),np.float32);G.images(ptr(E),N(len(E)),ptr(at),N(len(at)),I(round(w/32/HOP)),I(1),ptr(o));J.append(o)
        z=coef(np.concatenate(J));m=np.median(z,0).astype(np.float32);a=np.maximum(1.4826*np.median(np.abs(z-m),0),.05).astype(np.float32);im=patterns(w,200)
        for k in KE:
            PT[(w,k,False)]=(*prints(im,k),None)
            if k==200:PT[(w,k,True)]=(*prints(im,k,(m,a)),(m,a))
if __name__=='__main__':
    if sys.argv[1]=='setup':setup();pickle.dump(PT,open(H/'patterns.pkl','wb'));sys.exit()
    if sys.argv[1]=='choose':
        a,n=int(sys.argv[2]),int(sys.argv[3]);PT=pickle.load(open(H/'patterns.pkl','rb'));by={}
        for f,r,t in marks():
            if half(r)==0:by.setdefault(f,[]).append(t[0])
        J=[('call',f,0,0,m) for f,m in by.items()]+[('reef',p,3600+300*q,300,None) for p,d in reef() if half(d)==0 for q in range(6)];t0=time.time();o=[job(j) for j in J[a::n]];pickle.dump(o,open(H/f'sound_{a}.pkl','wb'));print(a,len(o),round(time.time()-t0),'s')
    else:
        o=[z for p in sorted(glob.glob(str(H/'sound_[0-9].pkl'))) for z in pickle.load(open(p,'rb'))];h=sum(z[2] for z in o if z[0]=='reef');n=sum(len(next(iter(z[3].values()))) for z in o if z[0]=='call');print('reef hours',round(h,1),'marked quick fives',n);L=[]
        for k in next(z[3] for z in o if z[0]=='call'):
            r=np.sort(np.concatenate([z[3][k] for z in o if z[0]=='reef' and k in z[3]]))[::-1];c=np.concatenate([z[3][k] for z in o if z[0]=='call' and k in z[3]]);f=lambda rate:(c>r[max(int(rate*h/100),0)]).mean();L.append((f(10),f(100),f(2),k,r[int(h/10)]))
        L.sort(key=lambda v:(-v[0],-v[1]));print('found at 10 / 100 / 2 false per 100 h | window, step ms, bits, scaled, what')
        for v in L[:14]:print(f'{v[0]:.2f} {v[1]:.2f} {v[2]:.2f}',v[3],round(float(v[4]),3))
        print('best of each kind');s=set()
        for v in L:
            for g in((v[3][4],'click' if v[3][1]=='click' else 'steps'),):
                if g not in s:s.add(g);print('  ',g,f'{v[0]:.2f} {v[1]:.2f}',v[3])
        for st in ST:v=max((v for v in L if v[3][1]==st and v[3][4]=='both'),key=lambda v:v[0]);print('   step',st,f'{v[0]:.2f} {v[1]:.2f}',v[3])
