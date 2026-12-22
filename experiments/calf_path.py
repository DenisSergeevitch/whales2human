"""T-1136. Check paired click paths and the onset of slower ascent."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat, wavfile
from scipy.optimize import linprog
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calf_stay import CORRECTION, MS, S, calls, ns


def checked(root, manifest):
    pins = {p: h for h, p in map(str.split, (HERE/manifest).read_text().splitlines())}

    def read(name):
        path = root/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        return path
    return read


def links(rows, roles, shift=0):
    a, b = [[r for r in rows if r.tag == tag and len(r.clicks)>=4]
            for tag in ('133a','133b')]
    raw = [(x,y) for x in a for y in b
           if round((y.clicks[0]-x.clicks[0])/S)==-109+shift
           and max(abs(i-j) for i,j in zip(x.gaps[:3],y.gaps[:3]))<=MS]
    degree = Counter(r.row for pair in raw for r in pair)

    def clear(r):
        end = r.clicks[3]
        return not any(abs(t-u)<=2*MS for z in rows if z.tag==r.tag and z.row!=r.row
                       for t in z.clicks if t<=end for u in r.clicks[:4])

    kept = []
    for x,y in raw:
        if degree[x.row]!=1 or degree[y.row]!=1:
            reason = 'ambiguous'
        elif not x.wearer or y.wearer or roles[x.tag,x.clicks[0]]!=[('1.0','1')] or (
                roles[y.tag,y.clicks[0]]!=[('', '2')]):
            reason = 'credit'
        elif not clear(x) or not clear(y):
            reason = 'competition'
        else:
            kept.append((x,y))
            reason = 'keep'
        if not shift:
            print('link',x.row,y.row,reason)
    return kept, len(raw)


def pressure(path, rate):
    m = loadmat(path, squeeze_me=True, variable_names=['p','fs'])
    assert m['fs']==rate
    p = m['p']
    def depth(t):
        i = int(t*rate//S)
        if i<4 or i>=len(p) or not np.isfinite(p[i-4:i+1]).all():
            raise ValueError('missing pressure')
        return float(np.median(p[i-4:i+1]))
    return depth


def brake(depth, y, shift):
    a, d = y.clicks[0]+shift, y.clicks[3]+shift
    if a-7*S<2430*S or d+4*S>16309*S:
        return 'coverage', []
    v = (depth(a-6*S)-depth(a-2*S))/4
    rises = [depth(t-S)-depth(t) for t in
             [a-S,a,d,*(d+k*S for k in range(1,5))]]
    if v<.3:
        label = 'slow'
    elif min(rises[:3])<v/2:
        label = 'prior'
    else:
        label = next((str(i+1) for i in range(3) if max(rises[3+i:5+i])<v/2),'no')
    return label, np.round([v,*rises],4).tolist()


def geometry(pairs, adult, calf):
    # d = C + drift*t + range/1500. Minimize the maximum required range.
    records = []
    for x,y in pairs:
        for a,b in zip(x.clicks[:4],y.clicks[:4]):
            records.append((a/S,(b-a)/S,abs(adult(a)-calf(b))))
    t,d,gap = np.array(records).T
    print('lag and depth gaps', min(d),max(d),min(gap),max(gap))
    for ppm in (0,100):
        design = np.column_stack([np.ones(len(t)),t-t[0]])
        # C + drift*t <= d - minimum travel time, and >= d - maximum travel time.
        matrix = np.vstack([np.c_[design,np.zeros(len(t))],np.c_[-design,-np.ones(len(t))]])
        rhs = np.r_[d-np.maximum(0,gap-20)/1500,-d]
        fit = linprog([0,0,1], A_ub=matrix,b_ub=rhs,
                      bounds=[(None,None),(-ppm/1e6,ppm/1e6),(0,None)])
        assert fit.success
        print('path ppm, min upper m, feasible at 1 km, fitted ppm',
              ppm,fit.fun*1500,fit.fun*1500<=1000,fit.x[1]*1e6)


def search(root, pairs, control):
    read = checked(root,'lead-runs/clips.sha256')
    targets = [r for pair in pairs for r in pair]+[control]
    hits, fifth, clipped = defaultdict(set), defaultdict(set), set()
    for num in range(1204,1423):
        fs,x = wavfile.read(read(f'S07/{num}.wav'))
        assert fs==120000 and x.shape[1]==2
        if x.min() == -32768 or x.max() == 32767:
            clipped.add(num)
        band = butter(4,(2000,18000),btype='bandpass',fs=fs,output='sos')
        z = abs(sosfiltfilt(band,x[:,0].astype(float)))
        peaks = find_peaks(z,height=8*np.median(z))[0]
        for r in targets:
            for swap in (False,True):
                g,h,k = r.gaps[:3]
                offsets = np.cumsum([g,k,h] if swap else [g,h,k])*fs/S
                choices = peaks
                for delta in offsets:
                    u = choices+delta
                    choices = choices[peaks.searchsorted(u-24)<peaks.searchsorted(u+24,'right')]
                    if not len(choices):
                        break
                if len(choices):
                    hits[r.row,swap].add(num)
                    if len(r.gaps)>=4:
                        u = choices+sum(r.gaps[:4])*fs/S
                        if np.any(peaks.searchsorted(u-24)<peaks.searchsorted(u+24,'right')):
                            fifth[r.row,swap].add(num)
    for r in targets:
        print('clips',r.row,*(len(m[r.row,k]) for m in (hits,fifth) for k in (False,True)),
              'fifth files',sorted(fifth[r.row,False]), 'clipped',len(clipped & fifth[r.row,False]))
    print('control 1258',1258 in hits[control.row,False],1258 in fifth[control.row,False])
    for m in (hits,fifth):
        print('target and decoy file counts',*(sum(len(m[r.row,k]) for r in targets[:-1])
                                                for k in (False,True)))


def run(root):
    read = checked(root,'calf-stay.sha256')
    series = list(calls(read('sperm-whale-dialogues.csv'),['133a','133b','061b'],CORRECTION))
    control, = [r for r in series if r.row==56]
    rows = [r for r in series if r.tag!='061b']
    roles = defaultdict(list)
    with read('dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            roles[r['Tag'][2:],ns(r['TsTo'])].append((r['Focal'],r['Whale']))
    for tag in ('133a','133b'):
        g = [r for r in rows if r.tag==tag]
        print(tag,len(g),sum(len(r.clicks) for r in g),sum(len(r.clicks)>=4 for r in g))
    pairs,n = links(rows,roles)
    trimmed = [r._replace(clicks=r.clicks[:4]) for r in rows]
    other,_ = links(trimmed,roles)
    assert [(a.row,b.row) for a,b in pairs] == [(a.row,b.row) for a,b in other]
    print('decoy candidates',sum(links(rows,roles,k)[1] for k in range(-10,11) if k))
    adult = pressure(read('sw16_133aprh10.mat'),10)
    calf = pressure(read('sw16_133bprh13.mat'),12.5)
    for x,y in pairs:
        print('trial',x.row,y.row,y.clicks[0]/S,y.clicks[3]/S,
              'adult prior rise',adult(x.clicks[0]-6*S)-adult(x.clicks[0]))
        for ms in (0,-500,500):
            print('check',y.row,ms,*(brake(calf,y,ms*MS-k*S) for k in (0,15,30)))
        # Every floor(t/80 ms) is constant between these breakpoints.
        shifts = {-500*MS,500*MS}
        for anchor in (y.clicks[0], y.clicks[3]):
            for sec in range(-6,5):
                t = anchor+sec*S
                first = (t-500*MS+80*MS-1)//(80*MS)
                shifts.update(range(first*80*MS-t,500*MS+1,80*MS))
        print('sweep',y.row,len(shifts),sorted({brake(calf,y,s)[0] for s in shifts}))
    if pairs:
        geometry(pairs,adult,calf)
    search(root,pairs,control)


if __name__=='__main__':
    run(Path(sys.argv[1]))
