"""the vote from the published envelopes of the still windows (windows.npz, 20 samples a second), without the 41 GB"""
from heart import *
z=np.load('windows.npz'); show=can=0
for t in z.files:
    rng=np.random.default_rng(20261226); W=z[t].astype(float); B=[beat(w) for w in W]; per=np.array([l for h,l in B if is_heart(h,l)]); sh=np.array([sum(is_heart(*beat(deal(w,rng))) for w in W) for _ in range(NSH)]); p=(1+(sh>=len(per)).sum())/(1+NSH)
    q=np.quantile(per,[.25,.5,.75]) if len(per) else [np.nan]*3; ok=len(per)>=.25*len(W) and p<=.01 and (q[2]-q[0])/q[1]<=.25; closed=t not in ('mn238a','mn238b','mn239b')
    if closed: can+=len(W)>=10; show+=len(W)>=10 and ok
    print('%s %3d of %3d windows beat, dealt %.1f (most %d), p %.3f, %.1f a minute: %s'%(t,len(per),len(W),sh.mean(),sh.max(),p,60/q[1],'a beat' if ok else 'none'),'' if closed else '(not in the vote)')
print('closed calves that can vote:',can,'with a beat:',show)
