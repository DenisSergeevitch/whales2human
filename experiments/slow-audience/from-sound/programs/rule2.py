"""rows and whales by the author's definitions (looked up in slow.py after my attempt from the text), written again by me on my own clicks, array and vertical.
loudness 10.6 dB on my scale, which reads about 1.5 dB lower than theirs (theirs: 11.8 dB). Clicks less than 0.7 s apart from one direction (6 degrees) are one event with the values of its loudest click. Slow click: event shorter than 0.6 s, silence of 2.5 s before and after, more than 55% of the energy of 2-7.6 kHz below 4 kHz, within 4 degrees of the direction looked at (every 4 degrees).
Row: five or more, broken where 20 s pass without one; at least four intervals of 3.5 to 9 s and at least half of all; root mean square of log interval less the running middle of five, each capped at 0.4, below 0.12; middle interval 4.3 to 8 s. Of rows within 10 degrees and 20 s the steady and longest stays.
Whale: at least 30 clicks within 6 degrees in the whole recording, 20 of the intervals 0.25 to 1.6 s, directions 13 degrees apart or more."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth',H+'/../gulf']
import numpy as np,track
D=lambda a:(a+180)%360-180
def load(z,S,up,db=float(os.environ.get("DB","10.6")),cor=.4,resid=30e-6):
    g=(10*np.log10(np.maximum(z['snr'],1e-9))>db)&(z['res']<resid)&(z['cor']>cor); u,n=track.direc(z['d'][g],S); m=np.abs(n-1)<.12; az,el=track.angles(u[m],up); return z['t'][g][m],az,10*np.log10(z['snr'][g][m]),z['low'][g][m]
def rows(t,az,s,low,jitter=None):
    R=[]
    for c in np.arange(-180.,180.,4.):
        m=np.where(np.abs(D(az-c))<6)[0]
        if len(m)<5: continue
        x=t[m]; first=np.r_[True,np.diff(x)>.7]; k=np.cumsum(first)-1; n=k[-1]+1; a=np.where(first)[0]; z=np.r_[a[1:],len(x)]-1; top=np.array([m[i+np.argmax(s[m[i:j+1]])] for i,j in zip(a,z)]); b,e=x[a],x[z]
        before=np.r_[np.inf,b[1:]-e[:-1]]; after=np.r_[before[1:],np.inf]; good=(e-b<.6)&(before>2.5)&(after>2.5)&(low[top]>.55)&(np.abs(D(az[top]-c))<4); y=b[good]; q=top[good]
        if jitter is not None: y=np.sort(y+jitter.uniform(-2,2,len(y)))
        if len(y)<5: continue
        for i in np.split(np.arange(len(y)),np.where(np.diff(y)>20)[0]+1):
            if len(i)<5: continue
            g=np.diff(y[i]); w=np.log(g[(g>3.5)&(g<9)])
            if len(w)<4 or 2*len(w)<len(g): continue
            r=np.array([w[j]-np.median(w[max(0,j-2):j+3]) for j in range(len(w))]); R.append(dict(begin=y[i[0]],end=y[i[-1]],n=len(i),gap=float(np.exp(np.median(w))),scatter=float(np.sqrt(np.mean(np.minimum(np.abs(r),.4)**2))),bearing=float(D(c+np.median(D(az[q[i]]-c)))),snr=float(np.median(s[q[i]])),low=float(np.median(low[q[i]]))))
    R.sort(key=lambda r:(r['scatter']>.12,-r['n'])); K=[]
    for r in R:
        if not any(abs(D(r['bearing']-q['bearing']))<10 and r['begin']<q['end']+20 and q['begin']<r['end']+20 for q in K): K.append(r)
    return [r for r in K if r['scatter']<.12 and 4.3<r['gap']<8]
def whales(t,az):
    G=np.arange(-180.,180.,1.); n=np.array([(np.abs(D(az-g))<6).sum() for g in G]) if len(t) else np.zeros(360); o=[]
    while n.max()>=30:
        c=G[n.argmax()]; d=np.diff(np.sort(t[np.abs(D(az-c))<6]))
        if ((d>.25)&(d<1.6)).sum()>=20: o.append(c)
        n[np.abs(D(G-c))<13]=0
    return o
