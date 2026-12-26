import numpy as np
d=np.load('data/mains.npz');names=d['names'];yr=np.array([int(n[:4]) for n in names]);N=32768;f=np.fft.rfftfreq(N,1/250.)
B={60:(56,64),30:(28,32),12:(11,13)};rng=np.random.default_rng(1582);Y=sorted(set(yr))
def place(m,ff,half):   # peak of the mean, smoothed over 5 bins; centre of what stands above half of it nearby
    s=np.convolve(m-np.median(m),np.ones(5)/5,'same');i=int(np.argmax(s));return ff[i],s[i]
for b,(lo,hi) in B.items():
    ff=f[(f>=lo)&(f<=hi)];R=d[f'b{b}'];res=[]
    for y in Y:
        h=R[yr==y];m=h.mean(0);p,s=place(m,ff,0);z=s/np.std(np.convolve(m-np.median(m),np.ones(5)/5,'same')[np.abs(ff-b)>.15*b/12 if b<20 else np.abs(ff-b)>.5])
        bs=[place(h[rng.integers(0,len(h),len(h))].mean(0),ff,0)[0] for _ in range(300)];q=np.percentile(bs,[2.5,97.5])
        near=np.mean(np.abs(np.array(bs)-b)<.05*b/60+.02);res.append((y,p,q,z,near))
        print(b,y,len(h),f'peak {p:.3f} Hz ({q[0]:.3f} to {q[1]:.3f}), {z:.1f} times the usual scatter, within 0.07 Hz in {near:.0%} of bootstrap draws')
    P=np.array([r[1] for r in res]);k=np.array([r[0] for r in res]);print(b,'slope of the peak',np.round(np.polyfit(k-2020,P,1)[0],5),'Hz a year; largest distance from',b,':',np.abs(P-b).max().round(3))
