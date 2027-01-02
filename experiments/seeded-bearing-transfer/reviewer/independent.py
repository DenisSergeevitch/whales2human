"""Independent implementation from frozen PLAN.md of 34599923; no producer script/results imported.
Recompute from manually mapped geometry and original detector. Output derived metrics only.
"""
from pathlib import Path
import os,sys,math,csv,gzip,hashlib,base64,json,types,urllib.request,urllib.parse
import numpy as np,soundfile as sf
HERE=Path(os.environ['WHALE_TRANSFER_REVIEW_DIR']).resolve(); HERE.mkdir(parents=True,exist_ok=True)
P=Path(os.environ['WHALE_TRANSFER_WORK']).resolve(); SRC=P/'source'
FS=16000; TICKS=tuple(range(84,145,3)); TH=((.8,.8),(1.7265189341198321,1.157879343900585))
H=lambda x:hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
rawtxt=(SRC/'lander.py').read_text(); lander=types.ModuleType('ind_transfer_native');lander.__file__=str(SRC/'lander.py');sys.modules[lander.__name__]=lander
# Caching only disabled; numeric execution unchanged
exec(compile(rawtxt.replace('cache=True','cache=False'),str(SRC/'lander.py'),'exec'),lander.__dict__)
def wrap(y):return (y+180)%360-180

def selected():
    groups={r:{} for r in ['BLE2019-705','CHB2019-706']}
    for r,stamp in [line.split() for line in gzip.open(SRC/'inputs-recordings.txt.gz','rt')]:
        if r in groups:
            groups[r].setdefault(stamp.split('.')[1][:8],[]).append(stamp)
    ans={}
    for r,days in groups.items():
        d=sorted(days);n=len(d)
        ans[r]=[sorted(days[d[j]])[0] for j in (n//4,n//2,3*n//4)]
    return ans

def geometry(rec,stamp):
    row=next(r for r in csv.DictReader(open(SRC/'recorders.csv')) if r['recorder']==rec)
    rr=[r for r in csv.DictReader(open(SRC/'moved.csv')) if r['recorder']==rec and r['from']<=stamp.split('.')[1]]
    vr=rr[-1] if rr else row
    tilt,az=[math.radians(float(vr[k])) for k in ('lean','toward')]
    up=np.array([math.sin(tilt)*math.cos(az),math.sin(tilt)*math.sin(az),math.cos(tilt)])
    a=np.cross(up,[1.,0.,0.]);a=a/np.linalg.norm(a); b=np.cross(up,a)
    origin=int(row['corner'])-1
    ends=list(sorted({1,2,3}-{origin}));ends=ends[::-1] if row.get('swapped')=='yes' else ends;ends.append(0)
    lens=[float(row[k])/100 for k in ('x_cm','y_cm','up_cm')]
    pos=np.zeros((4,3)); M=[]
    for dim,(k,L) in enumerate(zip(ends,lens)):
        pos[k,dim]=L;M.append((lander.VERT[k]-lander.VERT[origin])/L)
    return dict(pos=pos,up=up,a=a,b=b,M=np.array(M))

def delays(g,phi):
    theta=math.radians(phi-90); e=math.radians(8)
    u=math.cos(e)*(math.cos(theta)*g['a']+math.sin(theta)*g['b'])+math.sin(e)*g['up']
    return -FS/1500*(g['pos']@u)

def addpulse(data,at,phi,amp,g):
    for ch,offset in enumerate(delays(g,phi)):
        q=at*FS+offset
        ii=np.arange(math.ceil(q-20),math.floor(q+20)+1);z=ii-q
        assert ii.min()>=0 and ii.max()<data.shape[1]
        wave=np.exp(-z*z/32)*np.cos(.4*math.pi*z+.01*z*z)
        data[ch,ii]+=(amp*wave).astype(np.float32)

def bpenergy(y):
    v=np.stack([lander._band(y[i],lander.SOS) for i in range(4)])
    return lander._energy(v,8)

def amplitude(host,g):
    B=float(np.median(bpenergy(host[:,:36*FS])[::8]));z=np.zeros((4,FS),np.float32)
    addpulse(z,.33,-70,1.,g); Q=float(np.max(bpenergy(z)))
    return B,Q,math.sqrt(10**1.8*B/Q)

def synth(host,condition,sgn,g,A):
    out=host.copy()
    if condition=='untouched':return out
    for k in range(150):
        t=k+.33
        tri=max(0.,min((t-90)/15,(120-t)/15))
        addpulse(out,t,-70+sgn*2*tri,A,g)
        if condition!='alone':addpulse(out,k+.35,-63 if condition=='near' else 20,A,g)
    return out

def observe(x,g):
    quiet,_=lander.quiet(x)
    d=np.zeros((0,10)) if quiet else lander.detect(x)[0]
    m=np.linalg.norm(d[:,2:5],axis=1); u=d[(d[:,6]<.5)&(m>.4)&(m<1.6)&(d[:,7]>.35)].astype(np.float32)
    v=u[:,2:5].astype(float)@g['M'].T;m=np.linalg.norm(v,axis=1); mask=(abs(m-1)<.12)&(u[:,1]>11.8)&(u[:,7]>.4)
    q=u[mask];vv=v[mask]; bear=wrap(np.degrees(np.arctan2(vv@g['b'],vv@g['a']))+90+70)
    return q,bear,[len(d),len(u),len(q)],bool(quiet)

def median(a):
    x=sorted(float(v) for v in a if v is not None and np.isfinite(v))
    return None if not x else x[len(x)//2] if len(x)%2 else (x[len(x)//2-1]+x[len(x)//2])/2

def label(t,condition):
    k=math.floor(t)
    if abs(t-(k+.33))<=.008:return 'T'
    if condition in ('near','far') and abs(t-(k+.35))<=.008:return 'C'
    return 'U'

def assign(rows,bear,t,condition,method):
    vals=[];labels=[];events=[]
    # Inputs: time, native SNR, measured relative bearing. True schedule is only read in oracle or post-assignment labeling.
    candidates=[[] for _ in range(t)]
    for i,r in enumerate(rows):
        j=math.floor(float(r[0]));
        if 0<=j<t:candidates[j].append(i)
    for j in range(t):
        prev=median(vals[max(0,j-12):j]);prev=0. if prev is None else prev
        if method=='oracle':
            cc=[i for i in candidates[j] if abs(float(rows[i,0])-(j+.33))<=.008]
            key=lambda i:(abs(float(rows[i,0])-(j+.33)),float(rows[i,0]),i)
        else:
            cc=[i for i in candidates[j] if abs(float(wrap(bear[i]-prev)))<=8]
            key=lambda i:(abs(float(wrap(bear[i]-prev))),-float(rows[i,1]),float(rows[i,0]),i)
        if not cc:vals.append(None);labels.append(None);events.append(None);continue
        idx=min(cc,key=key); vals.append(float(bear[idx]));labels.append(label(float(rows[idx,0]),condition));events.append((float(rows[idx,0]),float(rows[idx,1]),float(bear[idx])))
    return vals,labels,events

def contrast(vals,labels,t,W):
    base=vals[36:84];cur=vals[t-W:t];bl=labels[36:84];cl=labels[t-W:t]
    # all selected rows contributing to baseline/current window T; missing are allowed by coverage threshold
    ct=lambda seq:{c:seq.count(c) for c in ('T','C','U')}
    bc=ct(bl);wc=ct(cl)
    valid=sum(bc.values())>=24 and sum(wc.values())>=W/2
    return {'contrast':median(cur)-median(base) if valid else None,'base':bc,'window':wc,'base_n':sum(bc.values()),'window_n':sum(wc.values()),'pure':(bc['C']+bc['U']+wc['C']+wc['U'])==0}

def readout(rows,bear,t,condition):
    ret={}
    for c in ('oracle','seed'):
        v,lab,ev=assign(rows,bear,t,condition,c)
        ret[c]={'events':ev,'labels':lab,'values':v,'readouts':[contrast(v,lab,t,w) for w in (12,60)]}
    return ret

def alarms(prefs,condition,s):
    out={}
    for meth in ('oracle','seed'):
        out[meth]={}
        for name,threshold in zip(('fixed08','borrowed_MS'),TH):
            allw=[]
            for i,h in enumerate(threshold):
                allowed=[(t,r[meth]['readouts'][i]) for t,r in prefs if r[meth]['readouts'][i]['contrast'] is not None]
                found=next(((t,z) for t,z in allowed if abs(z['contrast'])>h),None)
                if found is None:
                    allw.append(dict(t=None,sign=None,classification='miss' if allowed else 'abstain',valid=len(allowed)));continue
                t,z=found;sign=1 if z['contrast']>0 else -1
                cls='sham_alarm' if not s else ('early' if t<90 else 'late' if t>120 else 'wrong_sign' if sign!=s else 'on_time' if z['pure'] else 'impure')
                allw.append(dict(t=t,sign=sign,classification=cls,valid=len(allowed)))
            out[meth][name]=allw
    return out

def serialize(x):return json.dumps(x,allow_nan=False,sort_keys=True,separators=(',',':'))
def fcheck(host):
    ids=np.flatnonzero(np.any(host[:,1:]!=host[:,:-1],axis=0))+1
    ret={'finite':bool(np.isfinite(host).all()),'slice_shape':list(host.shape),'slice_sha':H(host),'varies':bool((np.ptp(host,axis=1)>0).all()),'rail':np.mean(abs(host)>.99999,axis=1).tolist(),'constant':int(np.max(np.diff(np.r_[0,ids,host.shape[1]])))}
    ret['gate']=ret['finite'] and ret['varies'] and max(ret['rail'])<=.01 and ret['constant']<FS
    return ret

def download(obj,p):
    url='https://storage.googleapis.com/noaa-passive-bioacoustic/'+obj['name']+'?generation='+obj['generation']
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=100).read())
    data=p.read_bytes();assert len(data)==int(obj['size']) and base64.b64encode(hashlib.md5(data).digest()).decode()==obj['md5Hash']
    return hashlib.sha256(data).hexdigest()

def raw_review(rec,obj):
    stamp=obj['key'];p=HERE/(stamp+'.flac'); sha=download(obj,p)
    with sf.SoundFile(p) as f:
        assert f.format=='FLAC' and f.channels==4 and f.samplerate==FS and len(f)>=160*FS
        f.seek(10*FS);host=np.ascontiguousarray(f.read(150*FS,dtype='float32',always_2d=True).T)
    g=geometry(rec,stamp);check=fcheck(host);assert check['gate']; B,Q,A=amplitude(host,g)
    info={'rec':rec,'stamp':stamp,'sha':sha,'check':check,'B':B,'Q':Q,'A':A,'pos':g['pos'].tolist(),'up':g['up'].tolist()}
    (HERE/(stamp+'-source.json')).write_text(serialize(info)+'\n')
    p.unlink();print('source',rec,stamp,B,Q,A,flush=True)
    for condition,sgn in [('untouched',0)]+[(cond,s) for cond in ('alone','near','far') for s in (0,-1,1)]:
        waveform=synth(host,condition,sgn,g,A); peak=float(np.max(abs(waveform)));assert peak<=1
        prefs=[]; meta=[]
        for t in TICKS:
            q,bear,cnt,quiet=observe(waveform[:,:t*FS],g)
            result=readout(q,bear,t,condition)
            meta.append({'t':t,'row_sha':H(q),'row_counts':cnt,'quiet':quiet,'history':H(waveform[:,:t*FS]) if t==90 else None,'replay105':None})
            if t==105:
                x=waveform.copy();x[:,t*FS:]*=-.125
                q1,b1,c1,_=observe(x[:,:t*FS],g);assert np.array_equal(q,q1) and np.array_equal(bear,b1) and cnt==c1
                meta[-1]['replay105']=True
            prefs.append((t,result))
        ar=alarms(prefs,condition,sgn)
        out={'rec':rec,'stamp':stamp,'condition':condition,'sgn':sgn,'waveform_sha':H(waveform),'peak':peak,'prefix':meta,'readouts':prefs,'alarms':ar}
        (HERE/(stamp+f'-{condition}-{sgn}.json')).write_text(serialize(out)+'\n');print(stamp,condition,sgn,ar,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='metadata': print(serialize(selected()))
    else:
        rec=sys.argv[1]; stamp=sys.argv[2];allmeta=json.loads((HERE/(rec+'.metadata.json')).read_text());obj=next(x for x in allmeta if x['key']==stamp)
        assert stamp in selected()[rec];raw_review(rec,obj)
