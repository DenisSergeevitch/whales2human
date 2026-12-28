"""The one test on the California clips, rule: plan-segmenter-california.md. python -P cal_test.py try | judge WORKERS | read"""
import sys,json;from pathlib import Path;H=Path(__file__).resolve().parent;R0=H.parents[1];A=sys.argv[1:];sys.path[:0]=[str(H)]
import numpy as np,pandas as pd,soundfile as sf,seg;from multiprocessing import Pool
CUT=-2.;HIGH=json.load(open(H/'cuts.json'))['high'];RAW=R0/'one-detector-high/raw/sperm';OUT=H/'california.csv'
def table():
    d=pd.read_csv(R0/'one-detector-high/raw/sperm.csv').drop_duplicates('id');d['k']=d.kind.map(lambda k:'sperm whale' if k=='Pm' else 'dolphin' if k in('otherUO','otherUPP','otherGg','otherLo') else 'none' if k=='none' else 'beaked whale');return d
def load(p):x,sr=sf.read(p,dtype='float32',always_2d=True);return seg.pic(x[:,0],sr).astype(np.float32)
def loud(X):
    """frames of 40 ms near a sound that stands out, as in the teaching; the whole clip if there is none"""
    k=seg.stands_out(X);n=len(k)//4*4;k=k[:n].reshape(-1,4).any(1);return k if k.any() else np.ones_like(k)
def answer(X):
    z=seg.heard(N,X);k=loud(X);n=min(z.shape[1],len(k));return z[:,:n][:,k[:n]].mean(1)
def high(X):f=X[0];t=np.argsort(-f.max(0))[:10];e=10**f[:,t].mean(1);return float(e[seg.E[:-1]>=14000].sum()/e.sum())
def back(X,n):
    """background of a clip: its quietest quarter of frames in order of time, each band around its own middle again, repeated to n frames"""
    e=X[0].mean(0);t=np.sort(np.argsort(e)[:max(50,len(e)//4)]);B=X[:,:,t];B=B-np.median(B,2,keepdims=True);return np.tile(B,(1,1,n//B.shape[2]+1))[:,:,:n]
def init(fg):
    global N,F;import torch;torch.set_num_threads(1);N=seg.load('all');F=[load(p) for p in fg]
def one(a):
    p,calls=a;X=load(p);s,d=answer(X);n=min(f.shape[2] for f in F);B=back(X,n);w=[answer(np.log10(10**B+10**f[:,:,:n])) for f in F];w=np.mean([v[1]-v[0] for v in w])
    e=np.convolve(X[0].mean(0),np.ones(200)/200,'valid');q0=int(e.argmin());z=seg.heard(N,X)[:,q0//4:q0//4+50].mean(1);c=[]
    for t in calls:
        if 3<=len(t)<=12:y=seg.heard(N,X)[:,int(max(0,t[0]-.1)*25):int(np.ceil((t[-1]+.1)*25))].mean(1);c.append(float(y[1]-y[0]))
    return Path(p).stem,float(s),float(d),high(X),float(w),float(z[1]-z[0]),bool(seg.stands_out(X).any()),json.dumps(c)
def run(J,fg,w):
    with Pool(w,init,(fg,)) as q:return pd.DataFrame(list(q.imap(one,J,chunksize=2)),columns='id sperm dolphin high swap quiet loud calls'.split())
def foreign():d=table();d=d[d.k=='none'].sort_values('id');return [str(RAW/(i+'.flac')) for i in d.id.iloc[np.random.default_rng(9).choice(len(d),8,replace=False)]]
def judge(w):
    assert not OUT.exists(),'read once';C={Path(z['path']).stem:z['calls'] for z in map(json.loads,open(R0/'cache/segmenter/california_found.jsonl'))};assert len(C)==len(table())==364
    d=table();r=run([(str(RAW/(i+'.flac')),C[i]) for i in d.id],foreign(),w);r.merge(d[['id','k','kind','place','date','src']],on='id').to_csv(OUT,index=False)
def read():
    d=pd.read_csv(OUT);d['cut']=d.dolphin-d.sperm;d['day']=d.place+d.date;rng=np.random.default_rng(0);S={}
    def share(g,c,v):
        q=g.assign(r=g[c]>v).groupby('day').r.agg(['sum','size']).to_numpy();i=rng.integers(0,len(q),(5000,len(q)));return (g[c]>v).mean(),*np.percentile(q[i,0].sum(1)/q[i,1].sum(1),[2.5,97.5]),len(g),len(q)
    for nm,c,v in(('NETWORK, cut -2','cut',CUT),('RIVAL, share above 14 kHz','high',HIGH)):
        for k in('dolphin','sperm whale','none','beaked whale'):
            m=S[c,k]=share(d[d.k==k],c,v);print(f'{nm} | {k}: refused {m[0]:.3f} ({m[1]:.2f} to {m[2]:.2f}), {m[3]} clips, {m[4]} days')
    def inside(c):
        o=[(p,seg.auc(g[g.k=='dolphin'][c],g[g.k=='sperm whale'][c])) for p,g in d.groupby('place') if {'dolphin','sperm whale'}<=set(g.k)];return np.mean([a for _,a in o]),' '.join(f'{p} {a:.2f}' for p,a in o)
    I={c:inside(c) for c in('cut','high','swap','quiet')}
    for c in I:print(f'AUC inside places, dolphin v sperm whale, {c}: {I[c][0]:.3f} |',I[c][1])
    for k in('dolphin','sperm whale'):
        c=[x for s in d[d.k==k].calls for x in json.loads(s)];print('description, detected calls in',k,'clips:',len(c),'refused',sum(x>CUT for x in c))
        g=d[d.k==k];print('  by place, refused:',' '.join(f"{p} {(q.cut>CUT).sum()}/{len(q)}" for p,q in g.groupby('place')),'| by kind',{p:f"{(q.cut>CUT).sum()}/{len(q)}" for p,q in g.groupby('kind')})
    n={}
    for k in('dolphin','sperm whale'):g=d[(d.k==k)&(d.calls!='[]')];c=[x>CUT for s in g.calls for x in json.loads(s)];n[k]=(len(c),g.day.nunique(),np.mean(c) if c else 0)
    enough=all(a>=50 and b>=10 for a,b,_ in n.values());print('calls, days, share refused',n,'enough for a verdict:',enough)
    ok=dict(dolphins=S['cut','dolphin'][0]>=.8 and S['cut','dolphin'][1]>.6,whales=S['cut','sperm whale'][0]<=.10,rival=S['cut','dolphin'][0]-S['high','dolphin'][0]>=.1);v=I['swap'][0]<.60;ok.update(calls=n['dolphin'][2]>=.8 and n['sperm whale'][2]<=.10) if enough else 0;print('rules',ok,'swap control under .60:',v,'->','VOID, does not count' if all(ok.values()) and not v else 'PASS' if all(ok.values()) else 'FAIL')
if __name__=='__main__':
    if A[0]=='try':   # used sound only: 2 Dominica cuts, 2 Madeira pieces; foreign = 2 Dominica cuts
        g=sorted(map(str,(seg.RAW/'remote').glob('*.flac')))[:4];import time;t=time.time();init(g[2:])
        for p in g[:2]:print(one((p,[[1.,1.2,1.4]])))
        print(round(time.time()-t,1),'s')
    else:dict(judge=lambda:judge(int(A[1])),read=read)[A[0]]()
