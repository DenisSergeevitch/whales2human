"""T2 and T3 of PLAN.md. python -P final.py find WORKERS (call detector on Madeira, no network of ours opened) | judge WORKERS | read"""
import sys,io,json,glob,zipfile,re;from pathlib import Path;H=Path(__file__).resolve().parent;R0=H.parents[1];A=sys.argv[1:];sys.argv=sys.argv[:1];sys.path[:0]=[str(H),str(R0/'coda-language/dive-templates')]
import numpy as np,soundfile as sf,seg;from multiprocessing import Pool
C=seg.C;M48=C/'madeira48';FOUND=C/'madeira_found.jsonl';KIND={'Pm':'sperm whale','Gm':'pilot whale','Gg':"Risso's"}
def cut48(n):
    p=M48/(Path(n).stem+'.flac')
    if not p.exists():
        from scipy import signal;x,sr=sf.read(io.BytesIO(zipfile.ZipFile(R0/'cache/three/madeira/Dataset.zip').read(n)),dtype='float32',always_2d=True);g=np.gcd(48000,sr);y=signal.resample_poly(x[:,0],48000//g,sr//g);m=np.abs(y).max();y=y/m*.9 if m>.99 else y;t=p.with_suffix('.tmp');sf.write(t,y,48000,format='FLAC',subtype='PCM_24');t.rename(p)
    return str(p)
def names():return [n for n in zipfile.ZipFile(R0/'cache/three/madeira/Dataset.zip').namelist() if n.endswith('.wav') and '__MACOSX' not in n and '20230706' not in n]
def find(w):
    import gulf_find as G;M48.mkdir(exist_ok=True)
    with Pool(min(w,3)) as q:P=q.map(cut48,names(),chunksize=1)
    have={json.loads(l)['path'] for l in open(FOUND)} if FOUND.exists() else set();P=[p for p in P if p not in have];P.sort(key=lambda p:-sf.info(p).duration)
    with Pool(w,G.init) as q,open(FOUND,'a') as f:
        for z in q.imap_unordered(G.one,[('madeira',p,0.,0.) for p in P]):f.write(json.dumps(z)+'\n');f.flush();print(Path(z['path']).stem,len(z.get('calls',[])),z.get('error',''),flush=True)
def init():
    global N;import torch;torch.set_num_threads(1);N=seg.load('all')
def judge_file(a):
    kind,day,p,calls=a;i=sf.info(p);o=[];wet=(30.,150.) if '20220818_1_Gm' in p else None
    def look(t0,t1):
        s=max(0,min((t0+t1)/2-15,i.duration-30));x,sr=sf.read(p,start=int(s*i.samplerate),frames=int(30*i.samplerate),dtype='float32',always_2d=True);X=seg.pic(x[:,0],sr);z=seg.heard(N,X);a,b=max(0,t0-s-.1),t1-s+.1
        q=z[:,int(a*25):int(np.ceil(b*25))].mean(1);k=X[0][:,int(a*100):int(np.ceil(b*100))].astype(np.float32);t=np.argsort(-k.max(0))[:10];e=10**k[:,t].mean(1);return float(q[0]),float(q[1]),float(e[seg.E[:-1]>=14000].sum()/e.sum())
    for c in calls:
        if not 3<=len(c)<=12 or wet and c[-1]>wet[0] and c[0]<wet[1]:continue
        o.append((kind,day,Path(p).stem,c[0],len(c),*look(c[0],c[-1])))
    if kind not in('boats','tag'):   # control: quietest 2 s
        x,sr=sf.read(p,dtype='float32',always_2d=True);n=2*sr;q=[(np.abs(x[s:s+n,0]).max(),s/sr) for s in range(0,len(x)-n,n) if not(wet and wet[0]<s/sr+2 and s/sr<wet[1]) and x[s:s+n,0].any()];s=min(q)[1];o.append(('quiet '+kind,day,Path(p).stem,s,0,*look(s+.1,s+1.9)))
    return o
def judge(w):
    import pandas as pd;J=[];ex=lambda c,h:len(c)==len(h) and abs(c[0]-h[0])<=.03 and np.abs(np.diff(c)-np.diff(h)).max()<=.012   # the match rule of dominica-remine/score.py
    D={(o['dir'],o['file']):o.get('calls',[]) for p in glob.glob(str(R0/'coda-language/dominica-remine/parts/*.json')) for o in json.load(open(p))}
    for d,j in(('s04','s04.json'),('remote','remote.json')):
        for x in json.load(open(seg.RAW/j)):
            if d=='s04' and 'sw143' not in x['id']:continue
            e=[np.sort(c) for c in x['codas'] if len(c)>=3 and min(c)>=0];q=[c for c in D.get((d,x['id']+'.flac'),[]) if any(ex(np.array(c),h) for h in e)]
            if q:J.append(('boats' if d=='remote' else 'tag',x['id'],str(seg.RAW/d/(x['id']+'.flac')),q))
    for l in open(FOUND):z=json.loads(l);n=Path(z['path']).stem;assert 'error' not in z,z;J.append((KIND.get(n.split('_')[-1],'dolphin'),n[:8],z['path'],z['calls']))
    with Pool(w,init) as q:R=[r for o in q.imap_unordered(judge_file,J) for r in o]
    pd.DataFrame(R,columns='kind day file t n sperm dolphin high'.split()).to_csv(H/'final.csv',index=False)
def read():
    import pandas as pd;d=pd.read_csv(H/'final.csv');d['cut']=d.dolphin-d.sperm;K=json.load(open(H/'cuts.json'));rng=np.random.default_rng(0);S={}
    for c in('cut','high'):
        print('\nNETWORK' if c=='cut' else '\nRIVAL, share above 14 kHz');d['ref']=d[c]>K[c]
        for nm,k in(('tag 23 May',['tag']),('boats',['boats']),('T2 together',['tag','boats']),('dolphins',['dolphin']),("Risso's",["Risso's"]),('pilot whales',['pilot whale']),('T3 dolphin recordings, all',['dolphin',"Risso's",'pilot whale']),('T3 sperm whale recordings',['sperm whale'])):
            g=d[d.kind.isin(k)];q=g.groupby('day').ref.agg(['sum','size']).to_numpy()
            if not len(q):print(nm,'no calls');continue
            i=rng.integers(0,len(q),(5000,len(q)));b=np.percentile(q[i,0].sum(1)/q[i,1].sum(1),[2.5,97.5]);S[c,nm]=(g.ref.mean(),*b);print(f'{nm}: {len(g)} calls, {len(q)} days or files, refused {g.ref.mean():.3f} ({b[0]:.3f} to {b[1]:.3f})')
    a=d[d.kind.str.startswith('quiet')];w=a.kind=='quiet sperm whale';print('\ncontrol, quietest 2 s: AUC',round(seg.auc(a[~w].cut,a[w].cut),3))
    T='T3 dolphin recordings, all';ok=[S['cut','T2 together'][0]<=.05,S['cut',T][0]>=.8 and S['cut',T][1]>.6,S['cut','T3 sperm whale recordings'][0]<=.10,S['cut',T][0]-S['high',T][0]>=.1];print('rules 1 to 4',ok,'PASS' if all(ok) else 'FAIL')
if __name__=='__main__':dict(find=lambda:find(int(A[1])),judge=lambda:judge(int(A[1])),read=read)[A[0]]()
