"""check.py DIR prefix,... : a second way, sharing no code with score.py. No false delays here.
How far is the next own click from the echo of this one, in ms? Read the count near 0 against 30 to 90 ms on both sides."""
import sys,glob,os,numpy as np
def tag(f):
    a=np.load(f); a=a[np.append(True,a[1:,0]-a[:-1,0]>.02)]; gap=a[1:,0]-a[:-1,0]; depth=(a[1:,1]+a[:-1,1])/2; echo=depth/755.
    use=(a[:-1,1]>300)&(gap>.35)&(gap<2.5); return 1000*(gap-echo)[use]
F=[f for f in sorted(glob.glob(sys.argv[1]+'/*.npy')) if os.path.basename(f).startswith(tuple(sys.argv[2].split(',')))]
V=[v for v in map(tag,F) if len(v)>=500]; H=np.array([np.histogram(v,np.arange(-90,91,20))[0] for v in V])
def notch(h): return 100*(h[4]/((h[3]+h[5])*2/3-(h[2]+h[6])/6)-1), 100*(h[4]/np.mean(h[[1,2,6,7]])-1)
o=notch(H.sum(0)); r=np.random.default_rng(7); b=np.array([notch(H[r.integers(0,len(H),len(H))].sum(0)) for _ in range(2000)])
print(len(V),'tags. Next click minus echo, 20 ms steps from -90 ms:',H.sum(0)); print('within 10 ms of the echo: %+.1f%% (95%% %+.1f to %+.1f) against a smooth curve, %+.1f%% (%+.1f to %+.1f) against 30 to 70 ms away'%(o[0],*np.quantile(b[:,0],[.025,.975]),o[1],*np.quantile(b[:,1],[.025,.975])))
