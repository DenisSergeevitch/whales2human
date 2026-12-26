"""harder comparison for target2.py, after the critic: the same rhythm in the SAME direction at other times of the recording (away from listed rows of that direction).
usage: target4.py outdir files.csv prefix. first text of target2.py: are the listed rows in the sound? for every listed row: low clicks from the listed direction at the listed rhythm, against the same rhythm at 100 other directions and times of the recording.
the table gives only begin, end and middle gap, so the rhythm is a comb of equal steps (gap within 6%), each beat free by 0.35 s.
usage: target2.py outdir files.csv prefix"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth',H+'/../gulf']
import numpy as np,pandas as pd,rule2; D=rule2.D
def best(x,b,e,gap):
    n=max(2,int(round((e-b)/gap))+1)
    if len(x)<2: return len(x)/n
    g=gap*np.arange(.94,1.0601,.01); p=np.arange(b-1,b+1.01,.2); k=np.arange(n); T=p[None,:,None]+g[:,None,None]*k; i=np.clip(np.searchsorted(x,T),1,len(x)-1); d=np.minimum(np.abs(x[i]-T),np.abs(x[i-1]-T)); return (d<.35).sum(2).max()/n
out,files,pre=sys.argv[1:4]; F=pd.read_csv(files).set_index('recording'); L=pd.read_csv(pre+'-listed.csv'); TT=json.load(open(pre+'-turn.json')); rng=np.random.default_rng(3); O=[]
for r in L.itertuples():
    f=F.loc[r.recording]; j=json.load(open(f'{out}/{f.deployment}-calib.json')); z=np.load(f'{out}/{f.deployment}-{f.file}.npz'); mir,rot=TT[r.recording.split('.')[0]]
    t,az,s,low=rule2.load(z,np.array(j['S']),np.array(j['up']),db=9.); az=D(mir*az+rot); g=low>.55; t,az=t[g],az[g]; at=lambda b,a: best(t[(np.abs(D(az-a))<6)&(t>b-3)&(t<b+r.end-r.begin+3)],b,b+r.end-r.begin,r.gap)
    k=at(r.begin,r.bearing); c=[]
    while len(c)<100:
        a=rng.uniform(-180,180)
        if abs(D(a-r.bearing))>=25: c.append(at(rng.uniform(1,max(2.,float(z['dur'])-(r.end-r.begin))),a))
    q=[]; av=L[(L.recording==r.recording)&(np.abs(D(L.bearing-r.bearing))<=10)]; Le=r.end-r.begin
    for _ in range(400):
        b0=rng.uniform(1,max(2.,float(z['dur'])-Le))
        if all(b0>y.end+3 or b0+Le<y.begin-3 for y in av.itertuples()): q.append(at(b0,r.bearing))
        if len(q)==100: break
    q=np.array(q); same=(q.mean(),np.mean(q<k)) if len(q)>20 else (np.nan,np.nan)
    c=np.array(c); O.append(dict(recording=r.recording,begin=r.begin,clicks=r.clicks,snr=r.snr,share=k,chance=c.mean(),beats=np.mean(c<k),same=same[0],samebeats=same[1],found=r.mine>=0,others=r.others))
O=pd.DataFrame(O); O.to_csv(pre+'-target4.csv',index=False)
if len(O)<20: print(O.round(2).to_string())
print(f'listed rows {len(O)}: share of beats with a low click from the listed direction, middle {O.share.median():.2f} (chance {O.chance.mean():.2f}); better than 95 of 100 other places {(O.beats>=.95).sum()} ({(O.beats>=.95).mean():.0%}); half the beats or more {(O.share>=.5).mean():.0%}')
for n,g in O.groupby('found'): print('  found by my search' if n else '  not found by my search',len(g),'share %.2f, better than 95 of 100: %d'%(g.share.median(),(g.beats>=.95).sum()))

print(f"same direction, other times ({O.same.notna().sum()} rows): chance {O.same.mean():.2f}, better than 95 of 100 {(O.samebeats>=.95).sum()}")
