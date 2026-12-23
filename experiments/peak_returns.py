"""T-974 follow-up. T-947 thresholds and T-972 energy and step peaks."""

import sys
from bisect import bisect_left, bisect_right
from itertools import pairwise, accumulate
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import xlrd


MAY = ("2018-05-20", "2018-05-23")
SKIP = {"sw140b_Coda_27", "sw143a_Coda_8"}


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    gaps: tuple
    role: int
    identity: int

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(table, folder, pins):
    if sha256(table.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Check S19A version")
    days = defaultdict(list)
    with table.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            assert day.timetuple().tm_yday == int(tag[2:5])
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{j}"] or 0)*10**7) for j in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            ident = int(r["IDN"])
            role = 1 if r["Focal"] == "1.0" and r["Whale"] == "1" and ident > 0 else (
                0 if r["Focal"] == "0.0" and r["Whale"] == "2" and ident == 0 else -1)
            days[day.isoformat()].append(Call(i, tag, r["REC"], round(float(r["TsTo"])*10**7),
                                              gaps, role, ident))
    for digest, name in may_rows(pins):
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        rec = path.stem
        day = {"sw140": MAY[0], "sw143": MAY[1]}[rec[:5]]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = [round(v*60000) for v in r[4:] if v != ""]
            assert len(times) == r[0] and times == sorted(set(times))
            gaps = tuple(b-a for a, b in zip(times, times[1:]))
            role = int(r[1]) if r[1] in (0, 1) else -1
            days[day].append(Call(i+1, rec[:6], rec, times[0], gaps, role, 1))
    assert len({c.rec for d in MAY for c in days[d]}) == 27
    return days


def fit(x, y, train):
    mean, scale = x[train].mean(axis=0), x[train].std(axis=0)
    scale[scale < 1e-12] = 1
    z = (x[train]-mean)/scale
    m = y[train].mean()
    b = np.linalg.solve(z.T@z + 10*np.eye(z.shape[1]), z.T@(y[train]-m))
    return lambda v: m + ((v-mean)/scale)@b, b[-1]


def select(days, gate, thin, verbose):
    kept = {}
    for d, calls in sorted(days.items()):
        may = d in MAY
        sec = 60000 if may else 10**7
        counts = Counter(c.tag for c in calls if c.gaps and c.role==1 and
                         c.identity!=9999 and "_" in c.rec)
        chosen = max(sorted({c.tag for c in calls}),key=lambda k:counts[k])
        veto = set()
        for x,y in combinations(calls,2):
            if x.tag==y.tag or not x.gaps or len(x.gaps)!=len(y.gaps):
                continue
            if not may and not x.role==y.role==1:
                continue
            if all(abs(u-v)<sec//500 for u,v in zip(x.gaps,y.gaps)):
                veto.update((x,y))
        recs = defaultdict(list)
        for c in calls:
            if may or (c.tag==chosen and "_" in c.rec):
                recs[c.rec].append(c)
        stats = Counter()
        eligible = []
        for rec,seq in sorted(recs.items()):
            seq.sort(key=lambda c:(c.start,c.row))
            starts = Counter(c.start for c in seq)
            for p,a,b in zip(seq,seq[1:],seq[2:]):
                old = b.start-a.end >= sec//20
                if rec in SKIP:
                    stats["disputed"]+=1
                elif any(c in veto or starts[c.start]>1 or len(c.gaps)<3
                         or min(c.gaps[:3])<sec//100 for c in (p,a,b)):
                    stats["quality"]+=1
                elif (p.role,a.role,b.role)!=(1,0,1) or p.identity!=b.identity or p.identity==9999:
                    stats["roles"]+=1
                elif p.end >= a.start or max(a.start-p.start,b.start-a.start)>30*sec:
                    stats["history"]+=1
                elif gate=="end" and not old:
                    stats["gate"]+=1
                elif b.start+sum(b.gaps[:2])-a.start-sum(a.gaps[:3])<sec//20:
                    assert not old
                    stats["gate"]+=1
                else:
                    order = (rec,b.start) if may else (b.start,rec)
                    eligible.append((order,p,a,b,old))
        seen = set()
        group = []
        for _,p,a,b,old in sorted(eligible):
            if thin and not seen.isdisjoint((p,a,b)):
                stats["reuse"]+=1
                continue
            seen.update((p,a,b))
            group.append((sec,p,a,b,old))
        if len(group)>=2:
            kept[d] = group
            stats['kept'] = len(group)
        else:
            stats['single'] = len(group)
        if verbose:
            print("selection",gate,thin,d,len(recs),sum(stats.values()),dict(stats))
    return kept


def design(case,rule):
    sec,p,a,b,old = case
    m = median(p.gaps[:3])
    ta,tb = ((m,m) if rule=="median" else (max(a.gaps[:2]),max(b.gaps[:2])))
    values = (*p.gaps[:3],sum(p.gaps),*a.gaps[:2],*b.gaps[:2],a.start-p.start,
              b.start-a.start,m)
    x = [log(v/sec) for v in values]+[log(1+len(p.gaps))]
    for v in b.gaps[:2]:
        x.extend((log(v/tb),int(v>tb)))
    loc = (b.rec,p.row,a.row,b.row)
    return loc,x,int(b.gaps[2]>tb),a.gaps[2]/sec,ta/sec,not old


def extras(a,threshold):
    return np.column_stack((np.log(a),np.log(a/threshold),a>threshold))


HERE = Path(__file__).resolve().parent
SHIFTS = (0, -1020, 1020)
FLANK = np.array([s*i*60 for i in range(5, 13) for s in (-1, 1)])


def may_rows(manifest, suffix='xls'):
    # Only these 27 named recordings belong to the study.
    clips = {
        'sw140a': (2, 3, 15, 16),
        'sw140b': (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
        'sw143a': range(1, 10),
    }
    wanted = {f'S04/{tag}_Coda_{i}.{suffix}' for tag in clips for i in clips[tag]}
    expected = {
        'xls': '95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c',
        'flac': '79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86',
    }[suffix]
    rows = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in wanted:
            rows.append((parts[1], parts[0]))
    rows.sort()
    canonical = ''.join(f'{h}  {path}\n' for path, h in rows)
    if sha256(canonical.encode()).hexdigest() != expected:
        raise ValueError(f'Changed or missing entries in {manifest.name}')
    return [(h, path) for path, h in rows]


def files(root, manifests):
    groups = []
    for name, suffix in [('inputs.sha256', 'xls'), ('may-audio.sha256', 'flac')]:
        paths = {}
        for digest, filename in may_rows(manifests/name, suffix):
            path = root/filename
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError('Check '+filename)
            paths[path.stem] = path
        groups.append(paths)
    sheets, sounds = groups
    assert len(sheets)==27 and sheets.keys()==sounds.keys()
    for stem in sorted(sheets):
        yield sheets[stem], sounds[stem]


def detect(x):
    """Whole-file detector. Integer PCM. Blocks overlap by all necessary context."""
    out = [[], []]
    n = len(x)
    for a in range(0, n, 500_000):
        b = min(a+500_000,n)
        start = max(a-727,0)
        v = x[start:b+726].astype(np.int64)
        delta = np.diff(v,prepend=v[0])
        power = np.convolve(delta**2,np.ones(13,dtype=np.int64),'same')
        for keep,signal in zip(out,(power,abs(delta))):
            # Each side has 120 samples. Checking both strictly excludes all ties.
            mx = maximum_filter1d(signal,120)
            j = np.flatnonzero((signal[120:-120]>mx[60:-180]) &
                               (signal[120:-120]>mx[181:-59]))+120
            j = j[(j+start>=max(a,727)) & (j+start<min(n-726,b))]
            floor = np.median(signal[j[:,None]+FLANK],axis=1)
            keep.extend((j[signal[j]>=4*floor]+start).tolist())
    return out


def train(times,peaks,shift):
    picks = []
    for t in times:
        k = bisect_left(peaks,t+shift-60)
        if bisect_right(peaks,t+shift+60)!=k+1:
            return ()
        picks.append(peaks[k])
    return tuple(picks) if min(b-a for a,b in pairwise(picks))>=60 else ()



def inventory(days):
    """Upper limits for the questions needing unobserved labels."""
    sec = 60000
    for day in MAY:
        calls = days[day]
        records = defaultdict(list)
        veto = set()
        for c in calls:
            records[c.rec].append(c)
            if any(c.tag!=v.tag and len(c.gaps)==len(v.gaps)
                   and all(abs(x-y)<120 for x,y in zip(c.gaps,v.gaps)) for v in calls):
                veto.add(c)
        pulses, labels = [], []
        for file,g in records.items():
            if file in SKIP:
                continue
            seq = sorted(g,key=lambda c:c.start)
            count = Counter(c.start for c in seq)
            def good(c):
                return count[c.start]==1 and len(c.gaps)>=2 and min(c.gaps)>0
            for j in range(1,len(seq)-1):
                p,a,b = seq[j-1:j+2]
                if not (good(a) and good(b) and b.start-a.end>=sec//20):
                    continue
                if ((p.role,a.role,b.role)==(1,0,1) and good(p)
                        and p.end<a.start and max(a.start-p.start,b.start-a.start)<=30*sec
                        and all(c not in veto and min(c.gaps[:2])>=600 for c in (p,a,b))):
                    pulses.append((b.gaps[0]-b.gaps[-1])*(p.gaps[0]-p.gaps[-1])<0)
                if (a.role==1 and b.role==0 and len(a.gaps)==4 and a not in veto
                        and b.start-a.end<=10*sec):
                    prior = [c for c in seq[:j] if c.role==0 and good(c)
                             and sec//20<=a.start-c.end<=60*sec]
                    if prior:
                        z = max(prior,key=lambda c:c.end).gaps
                        h = b.gaps
                        labels.append((b.start-a.end,log(h[1]/h[0])-log(z[1]/z[0]),
                                       len(h)==2,h[0]>z[0] and h[1]>z[1]))
        print("inventory",day,len(calls),len(records),"pulse",len(pulses),sum(pulses),
              "label",len(labels),[len(set(v)) for v in zip(*labels)],
              sum(z[2] for z in labels),sum(z[3] for z in labels))


def retime(days,root,manifests,wanted):
    """Return first four peak locations by detector and shift."""
    calls = defaultdict(dict)
    for day in MAY:
        for b in days[day]:
            calls[b.rec][b.row] = tuple(accumulate(b.gaps,initial=b.start))
    result = {}
    for table,audio in files(root,manifests):
        loc = table.stem
        columns = xlrd.open_workbook(str(table)).sheet_by_index(0).row_values(0)
        assert [v.strip() for v in columns if v.strip()]==[
            'Coda size','Focal','Intensity [V]','IPI [ms]','ToA [sec]']
        targets = [i for i in calls[loc] if (loc,i) in wanted]
        if not targets:
            continue
        x,fs = sf.read(audio,dtype='int16')
        assert fs==60000 and x.ndim==1 and sf.info(audio).subtype=='PCM_16'
        peaks = detect(x)
        for i in targets:
            first = calls[loc][i][:4]
            if first[0]<1807 or first[-1]>=len(x)-1806:
                res = 'edge'
            elif any(abs(u-v)<=120 for j,other in calls[loc].items() if i!=j
                     for u in first for v in other):
                res = 'rival'
            else:
                res = tuple(train(first,p,s) for s in SHIFTS for p in peaks)
            result[loc,i] = res
    assert set(result)==wanted
    return result


def forecasts(panel,rule):
    cases = [(d,*design(c,rule)) for d in panel for c in panel[d]]
    dates,loc,x,y,a,t,added = zip(*cases)
    dates,x,y,a,t = map(np.asarray,(dates,x,y,a,t))
    e = extras(a,t)
    train = ~np.isin(dates,MAY)
    for day in MAY:
        idx = np.flatnonzero(dates==day)
        pred = []
        for z in (x,np.c_[x,e[:,2]],np.c_[x,e[:,:2]],np.c_[x,e]):
            fn,beta = fit(z,y,train)
            pred.append(fn(z[idx]).clip(0,1))
        pred.append(np.full(len(idx),y[train].mean()))
        for k in range(1,len(idx)):
            repl = extras(np.roll(a[idx],k),t[idx])
            pred.append(fn(np.c_[x[idx],repl]).clip(0,1))
        losses = []
        for label in (0,1):
            v = (np.column_stack(pred)-label)**2
            losses.append(np.c_[v[:,:5],v[:,5:].mean(1)])
        yield day,{loc[i]:(y[i],np.stack([v[j] for v in losses]))
                   for j,i in enumerate(idx)}


def classify(peaks,p,rule):
    if not peaks:
        return -1
    u,v,w = [b-a for a,b in pairwise(peaks)]
    return int(w>(max(u,v) if rule=='maximum' else median(p.gaps[:3])))


def evaluate(panel,rule,timing):
    for day,scores in forecasts(panel,rule):
        for _,p,a,b,_ in panel[day]:
            key = b.rec,p.row,a.row,b.row
            y,loss = scores[key]
            found = timing[b.rec,b.row]
            if isinstance(found,str):
                marks = (-1,)*6
                why = found
            else:
                marks = tuple(classify(peaks,p,rule) for peaks in found)
                why = "linked" if min(marks[:2])>=0 else "missing"
            yield day,key,(int(y),*marks),why,loss


def report(gate,thin,rule,rows):
    for day in MAY:
        data = [r for r in rows if r[0]==day]
        _,keys,tags,why,L = zip(*data)
        labels = np.asarray(tags)
        y,e,s = labels.T[:3]
        both = (e==s)&(e>=0)
        moved = np.any(labels[:,3:]>=0,axis=1)
        loss = np.array(L)
        print("panel",gate,thin,rule,day,len(data),dict(Counter(why)),
              "valid",(labels>=0).sum(0),"positives",(labels>0).sum(0),
              "agree",sum(both),"clean",sum(both&~moved))
        for name,keep,v in (("all",y>=0,y),("energy",e>=0,e),("step",s>=0,s),
                            ("paired-sheet",both,y),("paired-peak",both,e)):
            if not keep.any():
                continue
            z = loss[keep,v[keep]]
            worst = np.argmax(z[:,3]-z[:,2])
            print(name,len(z),sum(v[keep]),"flips",sum(v[keep]!=y[keep]),
                  *np.round(z.mean(0),8),"worst",keys[np.flatnonzero(keep)[worst]],
                  round(z[worst,3]-z[worst,2],8))
        for i,(v,w,f) in enumerate(zip(y,e,s)):
            if (w>=0 and v!=w) or (f>=0 and v!=f):
                print("flip",keys[i],v,w,f)
        gain = loss[:,:,[0,1,2,4,5]]-loss[:,:,3:4]
        for name,known in (("paired",both),("strict",both&~moved)):
            fixed = gain[np.arange(len(data)),e]
            ends = np.array([np.where(known[:,None],fixed,fn(gain,axis=1)).mean(0)
                             for fn in (np.min,np.max)])
            print("bounds",name,*np.round(ends.T.ravel(),9))


def main(table,root,manifests=HERE):
    days = read(table,root,manifests/'inputs.sha256')
    inventory(days)
    wide = select(days,"opening",False,False)
    timing = retime(days,root,manifests,
                    {(b.rec,b.row) for day in MAY for _,_,_,b,_ in wide[day]})
    print("distinct returns",len(timing))
    for gate in ("end","opening"):
        for thin in (False,True):
            panel = select(days,gate,thin,True)
            for rule in ("median","maximum"):
                rows = list(evaluate(panel,rule,timing))
                report(gate,thin,rule,rows)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
