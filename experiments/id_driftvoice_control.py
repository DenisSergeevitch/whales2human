"""Hydrophone change, bandwidth and predeclared temporal veto checks."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf


def spectra(x,centers,fs):
    n = fs*8//1000
    size = 1024 if fs==96000 else 256
    hz = np.fft.rfftfreq(size,1/fs)
    edges = np.linspace(*( (3500,24000) if fs==96000 else (500,7800) ),13)
    v = x[centers[:,None]+np.arange(-n//2,n//2)]
    v -= v.mean(1,keepdims=True)
    power = abs(np.fft.rfft(v*np.hanning(n),n=size,axis=1))**2
    z = np.stack([10*np.log10(power[:,(hz>=l)&(hz<h)].mean(1)+1e-12)
                  for l,h in zip(edges,edges[1:])],axis=1)
    return z-z.mean(1,keepdims=True)


def evaluate(folder,stem,rows):
    with np.load(folder/(stem+'.npz')) as z:
        marks = z['pulses']
    t = marks[:,0].astype(int)
    ids = np.unique([[int(r[k]) for k in columns] for r in rows])
    features = {}
    for c in (0,1):
        with sf.SoundFile(folder/(stem+'.flac')) as f:
            rate = f.samplerate
            f.seek(rate*54)
            x = f.read()[:,c].copy()
        idx = t[ids]-54*96000+c*np.rint(marks[ids,1]).astype(int)
        features[c] = dict(zip(ids,spectra(resample_poly(x,96000,rate),idx,96000)))
        if not c:
            low = resample_poly(x,16000,rate)
            features[2] = dict(zip(ids,spectra(low,np.rint(idx/6).astype(int),16000)))
    for r in rows:
        a,b = [[int(r[f'{p}{i}']) for i in range(1,5)] for p in ('a','b')]
        j = int(r[r['target'].lower()+'5'])
        own,other = (a,b) if r['target']=='A' else (b,a)
        def compare(hist,source,target):
            v = np.stack([features[source][i] for i in hist])
            mid = np.median(v,axis=0)
            d = np.linalg.norm(features[target][j]-mid)
            radius = 2*np.median(np.linalg.norm(v-mid,axis=1))
            gaps = np.diff(t[hist])
            typical = np.median(gaps)
            tolerance = max(.03*96000,2*np.median(abs(gaps-typical)))
            return d,d<=radius,abs(t[j]-t[hist[-1]]-typical)<=tolerance
        result = []
        for source,target in [(0,0),(1,1),(0,1),(1,0),(2,2)]:
            x,y = compare(own,source,target),compare(other,source,target)
            result.append(float(x[0]<y[0])+.5*(x[0]==y[0]))
            if source==target==0:
                assert result[-1]==float(r['spectrum'])
                u,v = x,y
        for gates in [(),(1,),(2,),(1,2)]:
            yes = all(u[k] for k in gates)
            no = all(v[k] for k in gates)
            right = yes and (not no or u[0]<v[0])
            wrong = no and (not yes or v[0]<u[0])
            result += [right,wrong,no]
        yield r,np.array(result,float)


def report(title,selected):
    dates = sorted({r['day'] for r,v in selected})
    means = [np.mean([v for r,v in selected if r['day']==date],axis=0) for date in dates]
    print(title,len(dates),len(selected),*np.round(np.mean(means,0),6))
    print('sums',title,*np.sum([v for r,v in selected],0))


if __name__ == '__main__':
    folder,table = map(Path,sys.argv[1:])
    columns = 'a1 a2 a3 a4 b1 b2 b3 b4 a5 b5'.split()
    files = defaultdict(list)
    with table.open() as f:
        for r in csv.DictReader(f):
            files[r['file']].append(r)
    data = [item for name,rows in files.items() for item in evaluate(folder,name,rows)]
    print('set dates queries ch1 ch2 1to2 2to1 low then right wrong masked each for none spectral timing both')
    report('all',data)
    report('disjoint',[(r,v) for r,v in data if r['disjoint']=='1'])
    for s in ('4','17'):
        report('station'+s,[(r,v) for r,v in data if r['station']==s])
    for d in sorted({r['day'] for r,v in data}):
        report(d,[(r,v) for r,v in data if r['day']==d])
