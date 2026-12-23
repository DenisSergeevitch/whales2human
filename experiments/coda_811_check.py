"""Cross-receiver transfer on selected May pulse trains."""
import math
import sys
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import pairwise, product
from pathlib import Path
from statistics import mean, median

import numpy as np
import soundfile as sf
import xlrd

ROOT = Path(sys.argv[1])
VERSIONS = """
15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d  sw140a_Coda_15.xls
2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09  sw140a_Coda_16.xls
6f1d46f0f1c9fdb0e351cfe2397b695cb4eef59f841145fb0ec354fbd24a9ae0  sw140a_Coda_2.xls
33da37776372256681f604c07197713effae2187f12f1e7aa7e27669531f08c0  sw140a_Coda_3.xls
899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6  sw140b_Coda_19.xls
c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905  sw140b_Coda_21.xls
a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea  sw140b_Coda_26.xls
577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048  sw140a_Coda_15.flac
fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52  sw140a_Coda_16.flac
4ec4cd5c66a3b1f0111e98f55346258a1cd9dbc87107b416679b971b9226145b  sw140a_Coda_2.flac
589fc7c78ce21e9e23f62784ccf7983f14803d216049e96a201e6a5980c6ce4d  sw140a_Coda_3.flac
9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1  sw140b_Coda_19.flac
8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802  sw140b_Coda_21.flac
15b556994bd3897f26ce6b4d24bd95298dfac96f4f4fb9383d985355b461bfa7  sw140b_Coda_26.flac
"""
files = []
for entry in VERSIONS.splitlines():
    if not entry:
        continue
    digest,name = entry.split()
    with (ROOT/name).open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(name)
    if name.endswith('.xls'):
        files.append(Path(name).stem)

def matching():
    seq = {}
    marks = {}
    for name in files:
        s = xlrd.open_workbook(str(ROOT/(name+'.xls'))).sheets()[0]
        marks[name] = []
        for j in range(1,s.nrows):
            t = [round(s.cell_value(j,k)*60000) for k in range(4,s.ncols)
                 if s.cell_value(j,k)!='']
            marks[name].extend(t)
            if len(t)>=4:
                seq[name,j+1] = t
        print('marks',name,len(marks[name]))
    neighbors = defaultdict(list)
    for a,u in seq.items():
        for b,v in seq.items():
            if a[0][5]!='a' or b[0][5]!='b' or len(u)!=len(v):
                continue
            off = [j-i for i,j in zip(u,v)]
            if all(abs(j-i)<=120 for i,j in pairwise(off)):
                neighbors[a].append(b)
                neighbors[b].append(a)
    for file in files:
        for other in files:
            if file[5]!='a' or other[5]!='b':
                continue
            raw = [(a,b) for a in seq if a[0]==file for b in neighbors[a] if b[0]==other]
            one = [(a,b) for a,b in raw if len(neighbors[a])==len(neighbors[b])==1]
            if len(one)<4:
                continue
            lag = {(a,b):seq[b][0]-seq[a][0] for a,b in one}
            good = [(a,b) for a,b in one if abs(lag[a,b]-median(v for k,v in lag.items()
                                                                if k!=(a,b)))<=900]
            print('links',file,other,len(raw),len(one),len(good))
            yield file,other,good,seq,marks


def cut(file,marks,targets,mode):
    data,freq = sf.read(ROOT/(file+'.flac'),dtype='float64')
    assert freq==60000
    data *= 32768
    sections = {}
    for t in set(targets):
        if min(t,len(data)-1-t)<1200 or sum(abs(t-u)<=600 for u in marks)!=1:
            continue
        mu = mean(data[t-120:t+121])
        center = max(range(t-120,t+121),key=lambda k:abs(data[k]-mu))
        if mode=='screen':
            noise = data[t-1200:t-300]
            sd = math.sqrt(mean((noise-mean(noise))**2))
            if abs(data[center]-mu)<5*sd or max(map(abs,data[t-180:t+181]))>=32768*.999:
                continue
        u = data[center-60:center+61]
        sections[t] = u-mean(u)
    return sections


def similarity(p,q,r,s):
    def convolve(x,y):
        v = np.fft.irfft(np.fft.rfft(x,n=512)*np.fft.rfft(y,n=512),n=512)[:241]
        return v/math.hypot(*v)
    u,v = convolve(p,q),convolve(r,s)
    return max(abs(u[max(i,0):241+min(i,0)]@v[max(-i,0):241-max(i,0)]) for i in range(-15,16))


def signals(cuts,mode):
    a,b = zip(*cuts)
    n = len(cuts)
    def tilt(v):
        j = np.arange(121)
        w = .5-.5*np.cos(2*np.pi*j/(121 if mode=='periodic' else 120))
        p = abs(np.fft.fft(v*w,600))**2
        return 10*(math.log10(sum(p[80:160]))-math.log10(sum(p[20:80])))
    def gain(x):
        return 10*math.log10(x@x)
    values = [(gain(q)-gain(p),int(max(p,key=abs)*max(q,key=abs)>0),
               tilt(q)-tilt(p),tilt(q)) for p,q in cuts]
    waves = [(similarity(a[j],b[j+1],a[j+1],b[j]),
              similarity(a[j],b[(j+2)%n],a[j+1],b[j+1]),
              similarity(a[j],b[j],a[j+1],b[j+1])) for j in range(n-1)]
    return values,list(map(mean,zip(*waves)))


def estimate(rows):
    out = {}
    for k,(v,waves) in rows.items():
        others = [z for j,(seq,_) in rows.items() if j!=k for z in seq]
        level,sign,shape,_ = zip(*others)
        vote = int(sum(sign)*2>=len(sign))
        results = []
        for j,(p,q) in enumerate(pairwise(v),1):
            g,pol,t,b = q
            results.append([abs(g-p[0]),abs(g),abs(g-median(level)),
                            int(pol==p[1]),.5,int(pol==vote),
                            abs(t-p[2]),abs(t),abs(t-median(shape)),abs(b-p[3]),
                            abs(g-v[0][0]),mean(abs(g-r[0]) for i,r in enumerate(v) if i!=j)])
        out[k] = waves+list(map(mean,zip(*results)))
    return out


def run():
    for a,b,good,seq,marks in matching():
        for mode in ['main','screen','periodic']:
            u = cut(a,marks[a],[t for i,j in good for t in seq[i]],mode)
            v = cut(b,marks[b],[t for i,j in good for t in seq[j]],mode)
            scores = {}
            for i,j in good:
                keep = [(u[x],v[y]) for x,y in zip(seq[i],seq[j]) if x in u and y in v]
                if len(keep)>=3:
                    scores[i[1],j[1]] = signals(keep,mode)
            report(a,b,mode,scores)

def report(a,b,mode,scores):
    def fmt(v):
        return ' '.join(f'{x:.7f}' for x in v)
    result = estimate(scores)
    total = 0
    for key in sorted(result):
        n = len(scores[key][0])
        total += n
        print('row',mode,a,b,*key,n,fmt(result[key]))
    leave = []
    for omit in sorted(scores):
        kept = {k:v for k,v in scores.items() if k!=omit}
        leave.append(np.mean(list(estimate(kept).values()),axis=0))
    print('mean',mode,a,b,len(scores),total,total-len(scores),fmt(np.mean(list(result.values()),axis=0)))
    print('low',mode,a,b,fmt(np.min(leave,axis=0)))
    print('high',mode,a,b,fmt(np.max(leave,axis=0)))


if __name__ == '__main__':
    run()
