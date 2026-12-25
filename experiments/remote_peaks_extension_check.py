"""T-986. Recompute the T-993 CETI23 extension from the original files."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np
import xlrd

EXP = Path(__file__).resolve().parent
MS = 96


def manifest(filename,pin):
    path = EXP/filename
    assert sha256(path.read_bytes()).hexdigest()==pin
    return {Path(line.split()[1]).name:line.split()[0] for line in path.read_text().splitlines()}


def sheets(roots):
    pins = manifest('paired-opening.sha256','db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a')
    first = manifest('coda-sonar.sha256','b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce')
    all_calls = []
    for label in sorted(k for k in pins if k.endswith('.xls')):
        path = next(p/label for p in roots if (p/label).is_file())
        assert sha256(path.read_bytes()).hexdigest()==pins[label]
        workbook = xlrd.open_workbook(str(path))
        sheet = workbook.sheet_by_name(workbook.sheet_names()[0])
        for row in range(sheet.nrows):
            points = np.array([c.value for c in sheet.row(row) if c.value!=''],float)
            if len(points)<7 or np.any(np.diff(points[:7])<=0):
                continue
            t = np.rint(points*1000).astype(np.int64)
            assert np.max(abs(t-points*1000))<1e-5
            all_calls.append((label,row+1,t))
    panel = {}
    for label,index,t in all_calls:
        if label in first or not label.startswith('CETI23'):
            continue
        # Reverse cross-file search across the entire inventory.
        for other,_,u in all_calls:
            if label!=other and len(t)==len(u):
                assert np.max(abs(np.diff(t-u)))>=2
        panel.setdefault(Path(label).stem,{})[index] = t[:7]*MS
    assert len(panel)==17 and sum(map(len,panel.values()))==146
    return panel,pins


def load(roots,stem,pin,calls):
    # Read the complete PCM track once and index it by absolute sample.
    name = stem+'.WAV'
    path = next(root/name for root in roots if (root/name).is_file())
    digest = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1<<20), b''):
            digest.update(block)
        assert digest.hexdigest()==pin
        f.seek(0)
        with wave.open(f,'rb') as wav:
            assert wav.getnchannels()==1 and wav.getsampwidth()==2
            assert wav.getframerate()==96000 and wav.getcomptype()=='NONE'
            n = wav.getnframes()
            track = np.frombuffer(wav.readframes(n),dtype='<i2')
            assert len(track)==n
    return {(row,slot):track[k-3500:k+3501] for row,t in calls.items()
            for slot,k in enumerate(t) if 3500<=k<n-3500}


def signals(raw):
    x = raw.astype(np.int64)
    # prefix[n] integrates the squared differences through sample n.
    prefix = np.r_[0,np.cumsum(np.diff(x)**2)]
    energy = np.zeros_like(prefix)
    energy[11:-10] = prefix[21:] - prefix[:-21]
    return abs(x),energy


def pick(power,shift):
    centre = 3500+shift*MS
    sub = power[centre-144:centre+145]
    high = int(sub.max())
    if high<=0:
        return None
    j = centre-144+int(np.flatnonzero(sub==high)[0])
    surrounding = sorted(int(power[j+d*MS]) for d in range(-12,13) if 5<=abs(d))
    if high < 2*(surrounding[7]+surrounding[8]):
        return None
    return j-3500


def align(times,parts,detector,shift):
    if len(parts)!=7:
        return None
    diffs = [pick(w[detector],shift) for w in parts]
    if None in diffs:
        return None
    peaks = times+np.array(diffs)
    return peaks if np.diff(peaks).min()>0 else None


def peak_count(g):
    # Compare all internal gaps against the larger of their neighbours.
    return np.sum(g[...,1:-1] > np.maximum(g[...,:-2],g[...,2:]),axis=-1)


def flags(t):
    if t is None:
        return None
    g = np.diff(t)
    # For L1 matching, sorted order is optimal. The optimal assignment
    # is strict precisely when swapping either adjacent rank incurs cost.
    x = np.sort(g[:3]) * sum(g[3:])
    y = np.sort(g[3:]) * sum(g[:3])
    unique = np.all(np.maximum(x[:-1],y[:-1]) < np.minimum(x[1:],y[1:]))
    a,b,c = map(int,g[-3:])
    # Compare absolute log ratios by cross-products. No float ties.
    def ratio(m,n):
        return max(m,n),min(m,n)
    tests = []
    for h,l in (ratio(a,b), ratio(b,c)):
        tests.append(all(u*l<h*v for u,v in (ratio(a+b,c),ratio(a,b+c))))
    actual = peak_count(g)
    rounded = np.floor(g/MS+.5).astype(np.int64)
    # All 96 shared offsets after a circular shift by half a period.
    all_ticks = (np.arange(MS)[:,None]+t)//MS
    changes = np.sum(peak_count(np.diff(all_ticks,axis=1))!=actual)
    return tuple(map(int,(unique,all(tests),any(tests),actual,peak_count(rounded)!=actual,changes)))


def summary(lines,rows,d,clean):
    data = [(name,s,pk[d] if not(clean and ctrl) else None) for name,s,pk,ctrl in rows]
    observed = [(s,p) for _,s,p in data if p is not None]
    lines.append(f'panel {d} {clean} {len(observed)} of {len(rows)}')
    for j,key in enumerate(('unique','both','tolerance','maxima')):
        counts = Counter((s[j],p[j]) for s,p in observed)
        changed = sum(n for (a,b),n in counts.items() if a!=b)
        lines.append(f'{key} {dict(sorted(counts.items()))} {changed} changes')
    files = sorted({z[0] for z in data})
    for j,label,scale in ((4,'direct',1),(5,'common',96)):
        # All rates obtained as count ratios, first by file then combined.
        counts = np.array([[sum(1 for f,s,p in data if f==file),
                            sum(1 for f,s,p in data if f==file and p is None),
                            sum(p[j] for f,s,p in data if f==file and p is not None)]
                           for file in files])
        def interval(record):
            n,missing,changed = map(int,record)
            return changed/(n*scale),(changed+missing*scale)/(n*scale)
        full = counts.sum(axis=0)
        low_high = [interval(r) for r in full-counts]
        ranges = [(min(c),max(c)) for c in zip(*low_high)]
        lines.append(f'{label} bounds {interval(full)} omit ranges {ranges}')


def replay(roots,loader=load):
    panel,pins = sheets(roots)
    rows,lines = [],[]
    for name,calls in panel.items():
        windows = loader(roots,name,pins[name+'.WAV'],calls)
        assert all(row in calls and 0<=j<7 for row,j in windows)
        for i,t in calls.items():
            sheet = flags(t)
            assert sheet[-2:]==(0,0)
            parts = [signals(windows[i,j]) for j in range(7) if (i,j) in windows]
            peaks = [flags(align(t,parts,d,0)) for d in (0,1)]
            controls = [align(t,parts,d,s) is not None for d in (0,1) for s in [-17,17]]
            rows.append((name,sheet,peaks,any(controls)))
            lines.append(f'row {name} {i} {sheet} {peaks[0]} {peaks[1]} {controls}')
    lines.append('controls '+str(sum(ctrl for _,_,_,ctrl in rows)))
    pairs = [p for _,_,p,_ in rows if None not in p]
    differences = (np.array(pairs)[:,0]!=np.array(pairs)[:,1]).sum(axis=0).tolist()
    lines.append(f'paired {len(pairs)} differences {differences}')
    lines.append('worksheet '+str(Counter(s[:3] for _,s,_,_ in rows)))
    for d in (0,1):
        for clean in (False,True):
            summary(lines,rows,d,clean)
    print(*lines,sep='\n')


if __name__=='__main__':
    replay(list(map(Path,sys.argv[1:])))
