"""T-991. Remote transfer of the single open delayed-bin separation rule."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys
import wave
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MS = 96
LEFT, RIGHT = 1312, 2020


def manifest(name, digest):
    p = HERE/(name+'.sha256')
    assert sha256(p.read_bytes()).hexdigest()==digest
    return {Path(s).name:h for h,s in map(str.split,p.read_text().splitlines())}


def dates(ipi):
    # T-983's filename join, retaining all conflicting dates for an assertion.
    pins = manifest('coda-sonar','b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce')
    assert sha256(ipi.read_bytes()).hexdigest()=='8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
    seen = defaultdict(set)
    with ZipFile(ipi) as z:
        labels = [''.join(c.itertext()).strip() for c in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for j in range(1,8):
            for _,row in ET.iterparse(z.open(f'xl/worksheets/sheet{j}.xml')):
                if not row.tag.endswith('}row'):
                    continue
                if len(row)>=4 and row[3].get('t')=='s':
                    fields = [c.findtext('{*}v') for c in row[:4]]
                    f = labels[int(fields[3])]
                    if f.startswith('CETI23-'):
                        seen[f].add((date(1899,12,30)+timedelta(days=int(fields[2]))).isoformat())
                row.clear()
    return {k:next(iter(v)) for k,v in seen.items() if len(v)==1 and k+'.xls' in pins}


def inputs(ipi,roots):
    days = dates(ipi)
    pins = manifest('paired-opening','db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a')
    assert len(days)==12 and len(set(days.values()))==8
    for name in sorted(f for f in pins if f.endswith('.xls')):
        p = next(d/name for d in roots if (d/name).is_file())
        assert sha256(p.read_bytes()).hexdigest()==pins[name]
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        rows = {}
        for i in range(sheet.nrows):
            v = [x*1000 for x in sheet.row_values(i) if x!='']
            assert all(abs(x-round(x))<1e-5 for x in v)
            rows[i+1] = tuple(round(x) for x in v)
        day = days.get(p.stem,'other' if p.stem.startswith('CETI23') else 'stereo')
        yield p.stem,day,rows,pins[p.stem+'.WAV']


def load(roots,name,digest,rows):
    p = next(d/(name+'.WAV') for d in roots if (d/(name+'.WAV')).is_file())
    with p.open('rb') as f:
        h = sha256()
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
        assert h.hexdigest()==digest
        f.seek(0)
        with wave.open(f,'rb') as w:
            n,c = w.getnframes(),w.getnchannels()
            assert (c,w.getsampwidth(),w.getframerate())==(1+name.startswith('CETI22'),2,96000)
            out = {}
            for t in rows.values():
                if len(t)<5:
                    continue
                for k in t[:5]:
                    if LEFT<=k*MS<=n-RIGHT and k not in out:
                        w.setpos(k*MS-LEFT)
                        out[k] = np.frombuffer(w.readframes(LEFT+RIGHT),'<i2').reshape(-1,c)
    return n,out


def detect(x):
    """Reuse the S04 timescales at 96 kHz, with 21 differences."""
    v = np.diff(x.astype(np.int64),prepend=np.int64(x[0]))
    e = np.convolve(v*v,np.ones(21,dtype=np.int64),'same')
    area = e[LEFT-288:LEFT+289]
    windows = np.lib.stride_tricks.sliding_window_view(area,385)
    high = windows[:,192]
    strict = (high>windows[:,:192].max(1)) & (high>windows[:,193:].max(1))
    cand = np.flatnonzero(strict)+LEFT-96
    flank = MS*np.array([s*i for i in range(5,13) for s in (-1,1)])
    peaks = cand[e[cand]>=4*np.median(e[cand[:,None]+flank],axis=1)]
    if len(peaks)!=1:
        return None
    peak = int(peaks[0])
    delayed = x[peak+287:peak+1920]
    rail = bool(np.isin(delayed,[-32768,32767]).any())
    power = (np.diff(delayed.astype(np.int64))**2).reshape(17,MS).sum(1)
    if power.sum()==0:
        return None
    a,b = np.argsort(-power,kind='stable')[:2]
    return peak-LEFT,int(abs(a-b)),rail


def select(rows,prior,strict):
    times = {}
    omit = Counter()
    for i,t in rows.items():
        if len(t)<5 or min(np.diff(t[:8]))<1:
            omit['short']+=1
            continue
        if t[:5] in times:
            omit['repeat']+=1
            continue
        times[t[:5]]=i
    # All marked rows, including short ones, may compete at a shared time.
    veto = defaultdict(set)
    for i,t in rows.items():
        owner = i if strict else times.get(t[:5],i)
        for k in t:
            for u in range(k-2,k+3):
                veto[u].add(owner)
    accepted = {}
    history = []
    for t,i in times.items():
        g = np.diff(rows[i])
        if any(len(g)==len(z) and max(abs(g-z))<2 for z in prior):
            omit['file']+=1
            continue
        history.append(g)
        if any(veto[k]-{i} for k in t):
            omit['rival']+=1
            continue
        accepted[i]=t
    prior.extend(history)
    return accepted,omit


def extract(roots,ipi,loader=load,detector=detect,screen=select):
    kept = defaultdict(list)
    past = defaultdict(list)
    for stem,day,rows,digest in inputs(ipi,roots):
        n,w = loader(roots,stem,digest,rows)
        for strict in (False,True):
            eligible,c = screen(rows,past[day,strict],strict)
            for channel in range(2 if day=='stereo' else 1):
                counts = c.copy()
                group = day+str(channel+1) if day=='stereo' else day
                for i,t in eligible.items():
                    # Same 38 ms edge guard as in S04 plus the energy margin.
                    if t[0]*MS<3660 or t[-1]*MS>=n-3659:
                        counts['edge']+=1
                        continue
                    z = [detector(w[k][:,channel]) for k in t]
                    if None in z:
                        counts['peak']+=1
                        continue
                    marks = [k*MS+a[0] for k,a in zip(t,z)]
                    if min(np.diff(marks))<40*MS:
                        counts['close']+=1
                        continue
                    rail = any(a[2] for a in z)
                    counts['rail' if rail else 'clear']+=1
                    item = (marks[0],i,tuple(a[1] for a in z))
                    if not strict:
                        kept['all',group,stem].append(item)
                        if not rail:
                            kept['clean',group,stem].append(item)
                    else:
                        kept['strict',group,stem].append(item)
                assert sum(counts.values())==len(rows)
                print('screen',int(strict),group,stem,len(rows),sorted(counts.items()))
    return kept


def measure(items):
    ordered = sorted(items)
    series = np.asarray([a[2] for a in ordered])
    med = np.median(series[:,:4],axis=1)
    estimators = np.column_stack((med,series[:,3],series[:,:4].mean(1),
                                  np.roll(med,1),np.ones(len(items))))
    err = abs(estimators-series[:,4,None])
    # A second loss calculation uses integer quarters of a millisecond.
    for r,(_,_,z) in enumerate(ordered):
        u = sorted(z[:4])
        v = sorted(ordered[r-1][2][:4])
        predictions = [2*(u[1]+u[2]),4*z[3],sum(u),2*(v[1]+v[2]),4]
        assert list(err[r])==[abs(x-4*z[4])/4 for x in predictions]
    return err


def brief(x):
    return ' '.join('%.6f'%v for v in x)


def report(kept):
    for variant in ('all','clean','strict'):
        stats = defaultdict(list)
        for (rule,day,f),items in sorted(kept.items()):
            if rule!=variant:
                continue
            if len(items)<2:
                print('singleton',rule,day,f)
                continue
            e = measure(items)
            delta = e[:,0]-e[:,1]
            stats[day].append((len(items),e.mean(0)))
            w = int(np.argmax(delta))
            print('file',rule,day,f,len(items),brief(e.mean(0)),
                  'wins ties losses',sum(delta<0),sum(delta==0),sum(delta>0),
                  'max excess',delta[w],sorted(items)[w][1:])
            if variant=='all':
                print('worse rows',f,[x[1] for x,d in zip(sorted(items),delta) if d>0])
        dated = []
        for d,items in sorted(stats.items()):
            n = sum(x[0] for x in items)
            val = np.mean([x[1] for x in items],0)
            print('block',variant,d,len(items),n,brief(val))
            if d.startswith('2023'):
                dated.append((n,val))
                if n>=30 and len(items)>=2:
                    print('day gate',d,brief(val[1:4]-val[0]))
        m = len(dated)
        n = sum(x[0] for x in dated)
        if m<2:
            print('insufficient',variant,m,n)
            continue
        errors = np.stack([v for _,v in dated])
        gain = errors[:,1:]-errors[:,:1]
        leave = (gain.sum(0)-gain)/(m-1)
        idx = np.random.default_rng(47017).integers(m,size=(9999,m))
        low,high = np.quantile(gain[idx].mean(1),[.025,.975],axis=0)
        print('pooled',variant,m,n,brief(errors.mean(0)))
        print('gain',brief(gain.mean(0)),'leave min',brief(leave.min(0)))
        print('interval',brief(low),brief(high))
        verdict = ('open' if m<5 or n<30 else 'retire' if min(gain.mean(0)[:3])<=0
                   else 'advance' if min(low[:3])>0 and leave[:,:3].min()>0 else 'open')
        print('result',variant,verdict)


if __name__=='__main__':
    report(extract(list(map(Path,sys.argv[2:])),Path(sys.argv[1])))
