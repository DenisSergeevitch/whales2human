"""Separate check: May 2018 tags, real sound, direction from echo depth (T-2054, second.csv). Patterns of 2014-2016, nothing refitted.
Caller sheets are not here: the wearer's calls are taken as the loudest ones; a clip counts only if the row of fast/slower starts then equals the published row."""
from fp import *;import json
d,C,S=tags();y=(d.vertical_ms>.2).to_numpy();sec=pd.read_csv(H/'second_2018.csv');J={x['id']:x for x in json.load(open(R/'one-detector-high/raw/s04.json'))};win=.8;hop=round(win/32/HOP);raw=R/'one-detector-high/raw/s04'
u,p=prints(np.stack([draw(c,s,win) for c,s in zip(C,S)]),200);f5=np.array([c[4] if len(c)>=5 else np.nan for c in C]);out=[];ok=[]
for clip,g in sec.groupby('clip',sort=False):
    if clip not in J or not (raw/f'{clip}.flac').exists():ok.append((clip,len(g),'no sound here'));continue
    x,sr=sf.read(raw/f'{clip}.flac',dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);E=levels(x,sr);dur=len(x)/sr;b=signal.sosfiltfilt(signal.butter(4,[2000,20000],'band',fs=sr,output='sos'),x)
    M=[np.array(sorted(c)) for c in J[clip]['codas'] if len(c)>=3 and c[-1]<=dur-.4];lev=np.array([np.median([20*np.log10(np.abs(b[max(0,int((t-.006)*sr)):int((t+.006)*sr)]).max()+1e-9) for t in c]) for c in M]);want=g.start.tolist();hit=[]
    for thr in np.unique(lev):
        k=sorted([m for m,l in zip(M,lev) if l>=thr and len(m)>=5],key=lambda m:m[0])
        if ['fast' if m[4]-m[0]<.5 else 'slower' for m in k]==want:hit.append(k)
    # accept only one possible selection
    if len({tuple(m[0] for m in k) for k in hit})!=1:ok.append((clip,len(want),'no'));continue
    ok.append((clip,len(want),'yes'));k=hit[0];at=np.array([max(0,round((m[0]-1.3*win/32)/HOP)) for m in k],np.int64);im=np.empty((len(k),1024),np.float32);G.images(ptr(E),N(len(E)),ptr(at),N(len(at)),I(hop),I(1),ptr(im));v,q=prints(im,200);A=jac(v,u)
    r=np.argsort(-A,1)[:,:15];P=(y[r].sum(1)+.4)/16
    for m,pp,s,st,rt in zip(k,P,g.state,g.start,g.rate_m_per_s):out.append((clip,m[0],st,s,rt,pp,A.max()))
o=pd.DataFrame(out,columns=['clip','t','start','state','rate','chance','sim']);o.to_csv(H/'tags2018.csv',index=False);print('clips used',[a[0] for a in ok if a[2]=='yes'],'left out',[(a[0],a[1]) for a in ok if a[2]!='yes']);z=o[o.state.isin(['deeper','not deeper'])].copy();z['down']=z.state=='deeper'
print(len(o),'calls,',len(z),'with a direction, down',z.down.sum());z['said']=pd.cut(z.chance,[0,.1,.3,.7,.9,1.01]);print(z.groupby('said',observed=False).agg(calls=('down','size'),said=('chance','mean'),down=('down','sum'),clips=('clip','nunique')).round(2));print(z.groupby(['start','state']).chance.agg(['size','mean','min','max']).round(2));print(z.groupby('clip').agg(n=('down','size'),down=('down','mean'),said=('chance','mean')).round(2))
