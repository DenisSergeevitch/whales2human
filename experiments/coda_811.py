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

def read():
    rows,marks = {},{}
    for file in files:
        sheet = xlrd.open_workbook(str(ROOT/(file+'.xls'))).sheet_by_index(0)
        allmarks = []
        for i in range(1,sheet.nrows):
            r = sheet.row_values(i)
            t = np.array([round(v*60000) for v in r[4:] if v!=''],int)
            if not len(t):
                continue
            assert len(t)==r[0] and min(np.diff(t),default=1)>0
            allmarks.extend(t)
            if len(t)>=4:
                rows[file,i+1] = t
        marks[file] = np.sort(allmarks)
        print('marks',file,len(allmarks))
    return rows,marks


def links(rows):
    degree = Counter()
    pairs = defaultdict(list)
    for x,y in product(rows,repeat=2):
        if not x[0].startswith('sw140a') or not y[0].startswith('sw140b'):
            continue
        a,b = rows[x],rows[y]
        if len(a)==len(b) and max(abs(np.diff(a)-np.diff(b)))<=120:
            degree.update([x,y])
            pairs[x[0],y[0]].append((x,y,int(b[0]-a[0])))
    for files,items in sorted(pairs.items()):
        one = [(a,b,d) for a,b,d in items if degree[a]==degree[b]==1]
        if len(one)<4:
            continue
        accepted = [(x,y) for x,y,d in one if abs(d-median(k for i,j,k in one if i!=x))<=900]
        print('links',*files,len(items),len(one),len(accepted))
        yield files,accepted


def audio(file):
    raw,fs = sf.read(ROOT/(file+'.flac'),dtype='int16')
    assert fs==60000 and raw.ndim==1
    return raw.astype(float)


def pulse(x,t,marks,mode):
    if t<1200 or t>=len(x)-1200 or np.count_nonzero(abs(marks-t)<=600)>1:
        return None
    local = x[t-120:t+121]
    strength = abs(local-local.mean())
    if mode=='screen' and (max(abs(x[t-180:t+181]))>=.999*32768 or
                           max(strength)<5*np.std(x[t-1200:t-300])):
        return None
    peak = t-120+strength.argmax()
    v = x[peak-60:peak+61]
    v = v-v.mean()
    assert np.linalg.norm(v)>0
    return v


def wave(p,q):
    u,v = p
    w,z = q
    a,b = np.convolve(u,z),np.convolve(w,v)
    return max(abs(np.correlate(a,b,'full')[225:256]))/(np.linalg.norm(a)*np.linalg.norm(b))


def row(cuts,mode):
    def tilt(x):
        window = np.hanning(122 if mode=='periodic' else 121)[:121]
        p = abs(np.fft.rfft(x*window,n=600))**2
        return 10*np.log10(sum(p[80:160])/sum(p[20:80]))
    def sign(x):
        return np.sign(x[np.argmax(abs(x))])
    f = [(20*np.log10(np.linalg.norm(b)/np.linalg.norm(a)),int(sign(a)==sign(b)),
          tilt(b)-tilt(a),tilt(b)) for a,b in cuts]
    rotated = [(p[0],q[1]) for p,q in zip(cuts,cuts[1:]+cuts[:1])]
    c = [[wave(p,q),wave(r,s),wave((p[0],q[1]),(q[0],p[1]))]
         for (p,q),(r,s) in zip(pairwise(cuts),pairwise(rotated))]
    return np.array(f),np.mean(c,axis=0)


def estimate(rows):
    out = {}
    for key,(values,waves) in rows.items():
        pool = np.concatenate([f for k,(f,w) in rows.items() if k!=key])
        base = np.median(pool,axis=0)
        gain,sign,tilt,b = values.T
        def error(x):
            return [abs(np.diff(x)).mean(),abs(x[1:]).mean()]
        out[key] = np.r_[waves,error(gain),abs(gain[1:]-base[0]).mean(),
                         (np.diff(sign)==0).mean(),0.5,(sign[1:]==(base[1]>=.5)).mean(),
                         error(tilt),abs(tilt[1:]-base[2]).mean(),abs(np.diff(b)).mean(),
                         abs(gain[1:]-gain[0]).mean(),
                         np.mean([abs(np.delete(gain,j)-gain[j]).mean() for j in range(1,len(gain))])]
    return out


def run():
    rows,marks = read()
    for (a,b),pairs in links(rows):
        x,y = audio(a),audio(b)
        for mode in ['main','screen','periodic']:
            scores = {}
            for i,j in pairs:
                cuts = [(pulse(x,t,marks[a],mode),pulse(y,u,marks[b],mode))
                        for t,u in zip(rows[i],rows[j])]
                cuts = [(p,q) for p,q in cuts if p is not None and q is not None]
                if len(cuts)>=3:
                    scores[i[1],j[1]] = row(cuts,mode)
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
