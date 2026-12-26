"""What pitch would a detector give that slides ONE fixed call shape along the 17 pitches 39.5 to 47.5 Hz in steps of 0.5 Hz? Added later: idea and first version by a critic of this work, after the scoring.
Shape: median curve of our calls of score 16 and more, every year with the same weight. Up to 200 shared calls a year (our score 12 and more, seed 1583), search within 4 s of our start.
usage: imitate.py start_pitch_hz SECONDS (8 and 3, may run side by side; writes data/imitate_SECONDS.csv), then imitate.py start_pitch_hz sum"""
import sys;sys.path.insert(0,'work');import numpy as np,pandas as pd
from line_fit import ols,s
from scipy.signal import stft
from scipy.interpolate import PchipInterpolator
C=pd.read_csv('data/my_calls.csv');C['year']=C.date.str[:4].astype(int);COL=sys.argv[1]
m=pd.read_csv('data/matched_9_2.csv');m['year']=m.date.str[:4].astype(int);m=m[m.score>=12];q=m.groupby('year',group_keys=False)[m.columns.tolist()].apply(lambda d:d.sample(min(200,len(d)),random_state=1583)).reset_index(drop=True)
R=C[C.score>=16].copy();R['c0']=R.chirp_hz-R.chirp_rate;kn=[0,1,3,5,5.5,8];g=R.groupby('year')[['c0','chirp_hz','hz_3s','hz_5s','mid_hz','hz_8s']].median().mean();g=(g-g.c0).values
sh=PchipInterpolator(kn,np.minimum.accumulate(g));pit=np.arange(39.5,47.51,.5)
def slide(dur):
    G=sh(np.arange(0,dur+.01,.5));out={}
    for (d,h),k in q.groupby(['date','hour']):
        z=np.load(f'data/sample/{d}_{int(h):02d}.npz');fr,tt,S=stft(z['x'].astype(float),250,nperseg=500,noverlap=375,nfft=2000,window='hann',boundary=None,padded=False)
        b=(fr>=34)&(fr<=53);f=fr[b];P=10*np.log10(np.abs(S[b])**2+1e-9);P=np.clip(P-np.median(P,1)[:,None],-5,25)
        for r in k.itertuples():
            i0=int(round((r.day_s-int(z['t0'])-1)/.5));best=(-99,0)
            for i in range(max(0,i0-8),min(i0+9,P.shape[1]-len(G))):
                for p in pit:best=max(best,(P[np.clip(np.round((p+G-f[0])/fr[1]).astype(int),1,len(f)-2),i+np.arange(len(G))].mean(),p))
            out[r.Index]=best[1]
    return pd.Series(out).reindex(q.index)
def share(x):n=x.notna().sum();a,b=(x.abs()<.26).sum(),(x.abs()<.51).sum();return f'same step {a:,} of {n:,} = {a/n:.0%}, at most one step off {b:,} = {b/n:.0%}'
if sys.argv[2]!='sum':slide(float(sys.argv[2])).to_csv(f'data/imitate_{sys.argv[2]}.csv',header=['pitch']);sys.exit()
print('shape, Hz below the start',dict(zip(kn,g.round(2).tolist())),'| calls',len(q));b=q[COL];H=q.assign(p=b).groupby(['date','hour']).p;k=H.transform('size')>1
print('chance: the published pitch of another shared call of the same hour;',int((~k).sum()),'calls that are alone in their hour are left out')
rng=np.random.default_rng(1584);print('  first version, a call could keep its own pitch (random order in the hour, seed 1584):',share((H.transform(lambda v:rng.permutation(v.values))-b)[k]))
print('  second version, every call gets the pitch of another call of its hour, the row before it in our table (not in order of time):',share((H.transform(lambda v:np.roll(v.values,1))-b)[k]))
o=q.assign(p=b).sort_values(['date','hour','day_s']);print('  the same with the call before it in time:',share((o.groupby(['date','hour']).p.transform(lambda v:np.roll(v.values,1)).reindex(q.index)-b)[k]))
for dur in(8,3):
    v=pd.read_csv(f'data/imitate_{dur}.csv',index_col=0).pitch;x=v-b;print(f'\none shape of {dur} s against the published pitch: as it comes, {share(x)}\n  after taking off the median difference of {x.median():+.1f} Hz, {share(x-x.median())}')
    for c in('chirp_hz','mid_hz'):
        for n,a in(('the shape',v),('published',b)):
            e=a-q[c];y=e.groupby(q.year).mean();print(f'  {n} minus our {c}: within 0.5 Hz after one constant {((e-e.median()).abs()<=.5).mean():.0%}; by year',y.round(2).to_dict(),'change',s(ols(y.index.values,y.values)))
