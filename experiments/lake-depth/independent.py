"""Independent scalar replay for T-4956. Input Rychen et al., 10.5281/zenodo.7886409 (CC BY 4.0).
Use python independent.py DIRECTORY > audit.tsv. No dependency on the PR's tables or scripts.
"""
from pathlib import Path
import sys
import itertools
import h5py
import numpy as np
import scipy.signal as sg
import scipy.fft as fft
from math import sqrt, hypot
F=50000
speed=1425.45
windows=(112500,173500,51500)
size=10000
sos=sg.butter(4,[10000,20000],fs=F,btype='band',output='sos')
assign={9:'B',12:'A',15:'C',20:'B'}
def norm(x):
    return np.sqrt((x*x).sum())
def center(x):
    return x-x.mean()
def ok(l):
    e=(l*l).mean()-3*.7**2/8
    r=norm(center(l*l))/(.7*sqrt(2*e)) if e>0 else 0
    return r
def pick(x,y):
    # Convolution then cumulative sliding energy. Analytic envelope
    # by zeroing negative frequencies explicitly (odd length).
    n=len(x)
    s=np.concatenate(([0.],(y*y).cumsum()))
    corr=sg.fftconvolve(y,x[::-1],mode="valid")/norm(x)/np.sqrt(s[n:]-s[:-n])
    assert len(corr)==20001
    out=fft.fft(corr)
    out[1:10001]*=2
    out[10001:]=0
    u=np.abs(fft.ifft(out))
    cut=max(.08,.2*max(u))
    loc=np.nonzero((u[1:-1]>u[:-2])&(u[1:-1]>=u[2:])&(u[1:-1]>=cut))[0]+1
    sel=[]
    for j in sorted(loc,key=lambda j:-u[j]):
        if all(abs(k-j)>=9 for k in sel):
            sel.append(j)
            if len(sel)==3: break
    def refine(j):
        a,b,c=u[j-1:j+2]
        return j+0.5*(c-a)/(2*b-a-c)
    return [refine(j) for j in sel]
def theta(u,v):
    return np.rad2deg(np.arccos(np.clip((u*v).sum()/norm(u)/norm(v),-1.,1.)))
def direction(P,start):
    # Fit scalar pair differences analytically on complete graph
    t=np.zeros(4)
    edges={}
    for i,j in itertools.combinations(range(4),2):
        x=P[start:start+size,i]
        g=[P[start+d:start+d+size,j] for d in range(-26,27)]
        scores=[(x*y).sum()/norm(x)/norm(y) for y in g]
        k=np.argmax(scores)
        if k in [0,52] or scores[k]<.15:return None
        a,b,c=scores[k-1:k+2]
        v=k-26+0.5*(c-a)/(2*b-a-c)
        edges[i,j]=v
        t[i]-=v/4
        t[j]+=v/4
    if max(abs(v-t[j]+t[i]) for (i,j),v in edges.items())>1: return None
    if not .8<=norm(t)*sqrt(2)*speed/(F*.7)<=1.2:return None
    return t
def calc(pk):
    if min(map(len,pk))<2:return ['NA']*8,None
    d,s=speed*(np.array([sorted(l)[:2] for l in pk]).T/F-.001388)
    assert np.min(d)>0
    a,b=center(d*d),center(s*s)
    z=[norm(np.roll(b,j)-a)*sqrt(2)/2.8 for j in [0,-1,-2,-3]]
    return [ok(d),ok(s),*z,theta(a,b),(d.mean()/speed+.001388)*F],(d,s)
def fmt(x):
    return f'{x:.8f}' if isinstance(x,float) else str(x)
def audit(file):
    with h5py.File(file) as f:
        key=int(f.attrs['Shot'])
        ref=f['Source']
        depth=int(ref.attrs['Source Depth (m)'])
        assert file.name.endswith(f'--{key:02d}--{depth}m.h5')
        x=sg.sosfiltfilt(sos,ref[:].astype(float))
        for station in 'ABC':
            obj=f['Recorder-'+station]
            meta=obj.attrs
            assert meta['Start Time']==ref.attrs['Start Time']
            assert meta['Sample Rate (Hz)']==F and meta['Array Size (m)']==.7
            assert list(meta['Channels'])==['Tetra-'+k for k in ('Top','A','B','C')]
            r=hypot(*(meta[l]-ref.attrs[l] for l in ['Position X (m)','Position Y (m)']))
            wave=obj[:].astype(float)
            y=sg.sosfiltfilt(sos,wave,axis=0)
            start=None
            for k,t in enumerate(windows):
                pk=[pick(x[t:t+size],u[t:t+size+20000]) for u in y.T]
                row,ds=calc(pk)
                if k==0 and ds is not None: start=51500+round(row[-1])
                angles=['NA']*6
                if k==2 and ds is not None and start is not None:
                    strongest=speed*(np.array([l[0] for l in pk])/F-.001388)
                    lo=sg.sosfiltfilt(sg.butter(4,[2500,7200],fs=F,btype='band',output='sos'),wave,axis=0)
                    for m,z in enumerate([center(strongest**2) if .8<=ok(strongest)<=1.2 else None,
                                          direction(y,start),direction(lo,start)]):
                        if z is not None:
                            angles[m*2:m*2+2]=[theta(z,center(d**2)) for d in ds]
                print(*map(fmt,[key,depth,station,int(station==assign[key]),k+1,r,*row,*angles,'/'.join(' '.join(map(fmt,l)) for l in pk)]),sep='\t')
if __name__=='__main__':
    files=sorted(Path(sys.argv[1]).glob('2022-01-27*.h5'))
    if len(files)!=8: raise ValueError('Expected the eight verified HDF5 recordings')
    print('shot','depth','buoy','assigned','window','range','r1','r2','z','shift1','shift2','shift3','angle','onset','max1','max2','high1','high2','low1','low2','picks',sep='\t')
    for file in files: audit(file)
