"""pick.py RECORDER : the sample, drawn from the published tables and the archive's listing, with the seed of the plan. Reads the first 45 s of 150 files that are not in the table, for their noise only."""
import io,sys,urllib.request,concurrent.futures as cf,time,shutil
import numpy as np,pandas as pd,soundfile as sf
sys.path.insert(0,'.'); import chain
from chain import lander
REC=sys.argv[1]; r=REC[4:]; rng=np.random.default_rng([20261225,int(r)])
T=pd.read_csv('../../repo/experiments/crowd-pace/atlantic.csv.gz',dtype=dict(day=str)); T['uneven']=pd.read_csv('../../repo/experiments/crowd-pace/atlantic-even.csv.gz').unevenness; T=T[T.recorder=='ble'+REC].copy(); T['n']=T.groupby('recording').interval.transform('size')-1
P=pd.read_csv('../../repo/experiments/adeon/pace-development.csv'); noise=P[P.station_day.str.startswith('ble')].groupby('recording').noise.first()
L=pd.read_csv(f'ble{r}.csv'); L=L[L['size']>5e6].copy(); L['stem']=L.name.str.split('/').str[-1].str[:-5]; name=L.set_index('stem').name; size=L.set_index('stem')['size']
long=lambda x: x.split('.')[1][11:13] not in ('26','19')      # the recorder's third file of each hour lasts five minutes, the other two nine
T=T[T.recording.map(long)]; L=L[L.stem.map(long)]
dev={l.strip().split('/')[-1][:-5] for l in open(f'dev-{r}.txt')}
lone=T[(T.n==0)&(T.uneven<.10)&~T.recording.isin(dev)].sort_values(['interval','recording']); step=len(lone)/120; lone=list(lone.recording.iloc[(rng.random()*step+step*np.arange(120)).astype(int)])
out=[(x,'lone') for x in lone]
for g,lo,hi in (('1',1,1),('2-3',2,3),('4-7',4,7)): out+=[(x,g) for x in rng.choice(sorted(set(T[(T.n>=lo)&(T.n<=hi)].recording)-dev),40,replace=False)]
free=list(rng.choice(sorted(set(L.stem)-set(T.recording)-dev),150,replace=False))
def peek(s):
    for k in range(5):
        try:
            b=urllib.request.urlopen(urllib.request.Request(lander.BASE+name[s],headers={'Range':f'bytes=0-{int(size[s]*45/540*1.5)+50000}'}),timeout=60).read()
            with sf.SoundFile(io.BytesIO(b)) as f: x=f.read(45*16000,dtype='float32').T
            return float(np.median(chain.clicks(x)[1]))
        except (OSError,RuntimeError) as e: time.sleep(2**k)
    return np.nan
t=time.time()
with cf.ThreadPoolExecutor(10) as ex: N=dict(zip(free,ex.map(peek,free)))
want=np.quantile(noise[[x for x,g in out if g!='lone']],(np.arange(40)+.5)/40); left={s:v for s,v in N.items() if np.isfinite(v)}
for w in want: s=min(left,key=lambda q:(abs(left[q]-w),q)); out.append((s,'0')); del left[s]
S=pd.DataFrame(out,columns=['recording','group']); S['file']=name[S.recording].values; S['bytes']=size[S.recording].values; S['noise_published']=noise.reindex(S.recording).values; S['noise_first_45s']=[N.get(x,np.nan) for x in S.recording]
S.to_csv(f'sample-{r}.csv',index=False); open(f'sample-{r}.txt','w').write('\n'.join(S.file)+'\n')
z=S[S.group=='0']; print(REC,len(S),'recordings',S.bytes.sum()/1e9,'GB; 150 peeks',round(time.time()-t),'s; whale-free: wanted noise',want.round(1)[[0,10,20,30,39]],'got',np.sort(z.noise_first_45s)[[0,10,20,30,39]].round(1),'largest gap',round(max(abs(np.sort(want)-np.sort(z.noise_first_45s))),1))
