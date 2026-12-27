"""python scan.py PART PARTS : all sea recordings, sharp sounds saved, all rhythms matched. Restarts where it stopped."""
from lib import *;import pickle,time
a,n=map(int,sys.argv[1:3]);S=sets();seal=set(open(R/'supervise/FINAL_GULF_DO_NOT_USE.txt').read().split());held=set(d.replace('-','') for d in json.load(open(R/'gulf-scan/held_out_dates.json'))['held_out'])
P=[]
for q,pat in(('gulf','cache/gulf_scan/whole/*'),('gulf judged','cache/gulf_scan/judged/*'),('reef','cache/three/reef/*'),('train','cache/three/train/*'),('dev','cache/three/devcrowd/*'),('dev','cache/three/devmore/*'),('dev','cache/three/echo_e2/*'),('sanct','one-detector-high/raw/sanct/*'),('dolphins','cache/three/dclde11/development/*/*'),('hawaii','coda-language/hawaii_100/sound/*'),('hawaii pilot','coda-language/release/codaseg-v1.2/confidence-grouping/ocean_pilot_audio/DCLDE2022_6ch_Hawaii/*'),('falsefinds','cache/falsefinds/*')):
    for p in sorted(glob.glob(str(R/pat))):
        b=os.path.basename(p)
        if not re.search(r'\.(flac|wav)$',b) or any(s in b for s in seal):continue
        m=re.search(r'(20\d{6})',b)
        if q.startswith('gulf') and m and m[1] in held:continue
        P.append((q,p))
P=P[a::n];out=H/f'peaks/{a}_{n}.pkl';done=[];t0=time.time()
if out.exists():done=pickle.load(open(out,'rb'))
have={d['path'] for d in done};h=0
for i,(q,p) in enumerate(P):
    if p in have:continue
    try:
        f=sf.SoundFile(p);sr=f.samplerate;off=0.;hits={k:[] for k in S};np_=0;ST=120;step=ST*sr;s=len(f)/sr
        while True:
            x=f.read(step+3*sr,dtype='float32',always_2d=True)
            if len(x)<sr:break
            t,d=peaks(x[:,0],sr);np_+=len(t)
            for k,v in S.items():
                o,z=match(t,d,v)
                for u,w in zip(o,z):
                    if u[0]<ST or len(x)<=step:hits[k].append((*[round(float(e+off),4) for e in u],*[round(float(e),2) for e in w]))
            if f.tell()>=len(f):break
            f.seek(f.tell()-3*sr);off+=ST
        done.append(dict(kind=q,path=p,s=s,sr=sr,peaks=np_,hits=hits));h+=s/3600
    except Exception as e:done.append(dict(kind=q,path=p,error=repr(e)[:150]))
    if i%200==199:pickle.dump(done,open(out,'wb'))
    if len(sys.argv)>3 and i>=int(sys.argv[3]):break
pickle.dump(done,open(out,'wb'));print(a,len(done),round(h,1),'h in',round(time.time()-t0),'s; errors',sum('error' in d for d in done),{k:sum(len(d['hits'][k]) for d in done if 'hits' in d) for k in S})
