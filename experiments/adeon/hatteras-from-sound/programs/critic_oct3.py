"""critic: 3 October 2018, direction of the noise, own code from the cross spectra (weighted phase slope per band), against drifts of whales; then all pair recordings with noise 30 deg or more off"""
import numpy as np,pandas as pd,json,sys
D='$ROOT/leads/2969/'; sys.path.insert(0,D+'critic'); from score_own import fit,wrap
J=json.load(open(D+'out/first/h-array.json')); f=np.fft.rfftfreq(512,1/8000)
def root(S): w,V=np.linalg.eigh(np.array(S)); return V@np.diag(np.sqrt(w))@V.T
def dirn(N,j,lo,hi):
    b=(f>=lo)&(f<=hi); up=np.array(j['up']); x=np.array([0,1.,0]); x-=up*(x@up); x/=np.linalg.norm(x); y=np.cross(up,x); M=root(j['S']); o=[]
    for C in N:
        t=[]
        for a in (0,1,3): c=C[b,a,2]; p=np.abs(c); t.append(-(np.imag(c)/(2*np.pi*f[b])).sum()/np.sqrt(np.real(C[b,a,a]).sum()*np.real(C[b,2,2]).sum()))
        v=-M@np.array(t); o.append((np.degrees(np.arctan2(v@y,v@x)),np.linalg.norm(v)))
    return np.array(o)
T=pd.read_csv(D+'out/first/h-tracks.csv.gz'); S=pd.read_csv(D+'out/second/s-tracks.csv.gz'); recs=sorted(T[T.station_day=='hat20181003'].recording.unique()); allr=pd.read_csv(D+'data/list/hat-order.csv').recording.unique()
import glob; recs=sorted(r for r in allr if '.20181003T' in r)
for r in recs:
    N=np.load(D+f'data/clk/{r}.noise.npy'); t=(np.arange(len(N))+.5)*30; q=[]
    for n,(lo,hi) in dict(low=(40,150),mid=(150,400),high=(400,900)).items():
        o=dirn(N,J[r[:7]],lo,hi); k=o[:,1]>.4
        if k.sum()>=8: m=fit(t[k],o[k,0]); q.append(f'{n} dir {wrap(m[2]):+.1f} drift {m[0]:+.2f}+-{m[1]:.2f} str {np.median(o[k,1]):.2f}')
    g=[f'{fit(h.second.values.astype(float),h.bearing.values)[0]:+.2f}' for _,h in T[T.recording==r].sort_values('second').groupby('whale') if len(h)>=4]; g2=[f'{fit(h.second.values.astype(float),h.bearing.values)[0]:+.2f}@{wrap(np.degrees(np.angle(np.exp(1j*np.radians(h.bearing)).mean()))):.0f}' for _,h in S[S.recording==r].sort_values('second').groupby('whale') if len(h)>=4]
    print(r,'|',' ; '.join(q),'| whales planned',' '.join(g),'| stricter',' '.join(g2))
