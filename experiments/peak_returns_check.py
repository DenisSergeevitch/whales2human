"""Decimal and QR reconstruction from T-947, local T-972 searches and label bounds."""

import sys
from statistics import median
from itertools import accumulate
import soundfile as sf
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import fmean, pstdev

import numpy as np
import xlrd


def may_rows(manifest):
    # Only these 27 named recordings belong to the study.
    clips = {
        'sw140a': (2, 3, 15, 16),
        'sw140b': (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
        'sw143a': range(1, 10),
    }
    wanted = {f'S04/{tag}_Coda_{i}.xls' for tag in clips for i in clips[tag]}
    expected = '95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c'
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


def records(table, root, manifest):
    digest = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if sha256(table.read_bytes()).hexdigest() != digest:
        raise ValueError("Expected the pinned S19A data")
    dates = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            year = int(r["Date"][-4:])
            day = date(year, 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
            name = int(r["IDN"])
            focal = (r["Focal"], r["Whale"]) == ("1.0", "1") and name > 0
            other = (r["Focal"], r["Whale"], name) == ("0.0", "2", 0)
            n = int(r["nClicks"])
            gaps = []
            if 3 <= n <= 41:
                gaps = [round(Decimal(r[f"ICI{j}"] or "0")*10**7) for j in range(1, n)]
                if any(t <= 0 for t in gaps):
                    gaps = []
            dates[day].append(dict(tag=r["Tag"], rec=r["REC"], row=i, first=round(Decimal(r["TsTo"])*10**7),
                                   g=gaps, wearer=focal, other=other, animal=name))
    sheets = 0
    for hashval, filename in may_rows(manifest):
        path = root / filename
        if sha256(path.read_bytes()).hexdigest() != hashval:
            raise ValueError(path.name)
        book = xlrd.open_workbook(str(path))
        sheet = book.sheet_by_name(book.sheet_names()[0])
        day = date(2018, 1, 1) + timedelta(days=int(path.stem[2:5])-1)
        for j in range(1, sheet.nrows):
            marks = [round(sheet.cell_value(j, k)*60000) for k in range(4, sheet.ncols)
                     if sheet.cell_value(j, k) != ""]
            flag = sheet.cell_value(j, 1)
            dates[day].append(dict(tag=path.stem[:6], rec=path.stem, row=j+1, first=marks[0],
                                   g=[b-a for a, b in pairwise(marks)], wearer=flag == 1,
                                   other=flag == 0, animal=1))
        sheets += 1
    assert sheets == 27
    return dates


def cases(day,rows,gate,thin):
    may = day.year==2018
    tick = 60000 if may else 10**7
    weights = Counter(r["tag"] for r in rows if r["wearer"] and r["animal"]!=9999
                      and r["g"] and "_" in r["rec"])
    tag = min((r["tag"] for r in rows),key=lambda t:(-weights[t],t))
    recordings = defaultdict(list)
    for c in rows:
        if may or (c["tag"]==tag and "_" in c["rec"]):
            recordings[c["rec"]].append(c)
    queue = []
    for rec,group in recordings.items():
        if rec in ("sw140b_Coda_27","sw143a_Coda_8"):
            continue
        seq = sorted(group,key=lambda r:r["first"])
        onsets = [r["first"] for r in seq]
        for k in range(2,len(seq)):
            p,a,b = tri = seq[k-2:k+1]
            if not (p["wearer"] and a["other"] and b["wearer"]):
                continue
            if p["animal"]!=b["animal"] or p["animal"]==9999:
                continue
            if any(onsets.count(c["first"])!=1 or len(c["g"])<3 or
                   100*min(c["g"][:3])<tick for c in tri):
                continue
            pa = a["first"]-p["first"]
            ab = b["first"]-a["first"]
            if pa<=sum(p["g"]) or max(pa,ab)>30*tick:
                continue
            new = 20*(ab-sum(a["g"]))<tick
            boundary = ab-sum(a["g"][:3])+sum(b["g"][:2])
            if gate=="end" and new or gate=="opening" and 20*boundary<tick:
                continue
            if any(c["tag"]!=v["tag"] and (may or c["wearer"] and v["wearer"])
                   and len(c["g"])==len(v["g"])
                   and 500*max(abs(x-y) for x,y in zip(c["g"],v["g"]))<tick
                   for c in tri for v in rows):
                continue
            key = (rec,*(r["row"] for r in tri))
            order = (rec,b["first"]) if may else (b["first"],rec)
            queue.append((order,key,tuple(c["g"] for c in tri),pa,ab,new,tick))
    seen,output = set(),{}
    for order,key,*case in sorted(queue):
        items = {(key[0],i) for i in key[1:]}
        if thin and seen & items:
            continue
        seen |= items
        output[key] = case
    return output


def row(case,rule,donor=None):
    (p,a,b),pa,ab,new,tick = case
    if donor is None:
        donor = a[2]
    ref = sorted(p[:3])[1]
    control = [ref,ref] if rule=="median" else [max(a[:2]),max(b[:2])]
    def event(intervals,gap):
        earlier = p[:3] if rule=="median" else intervals[:2]
        return int(sum(v<gap for v in earlier)>=2)
    z = [log(v)-log(tick) for v in p[:3]+[sum(p)]+a[:2]+b[:2]+[pa,ab,ref]]
    z.append(log(len(p)+1))
    for v in b[:2]:
        z.extend([log(v)-log(control[1]),int(v>control[1])])
    flag = event(a,donor)
    smooth = [log(donor)-log(tick),log(donor)-log(control[0])]
    return (z,z+[flag],z+smooth,z+smooth+[flag]),event(b,b[2]),flag


def fit(train,k):
    x = [r[0][k] for r in train]
    sd = [s if s>=1e-12 else 1 for s in map(pstdev,zip(*x))]
    mat = np.c_[np.ones(len(x)),x]
    penalty = np.diag([0]+sd)*np.sqrt(10)
    rhs = [v[1] for v in train]+[0]*(len(sd)+1)
    q,r = np.linalg.qr(np.vstack((mat,penalty)))
    beta = np.linalg.solve(r,q.T@rhs)
    return lambda features: min(1.,max(0.,np.dot([1]+features[k],beta))),beta[-1]*sd[-1]


def local_peak(x,c,step):
    # If a peak within 60 samples is unique within 120 of itself,
    # it must win against the entire 121-sample search window.
    diff = np.diff(x[c-787:c+787].astype(np.int64))
    if step:
        sig = np.abs(diff[6:-6])
    else:
        cs = np.r_[0,np.cumsum(diff*diff)]
        sig = cs[13:]-cs[:-13]
    idx = 720+int(sig[720:841].argmax())
    v = int(sig[idx])
    if v<=max(sig[idx-120:idx].max(),sig[idx+1:idx+121].max()):
        return None
    background = [int(sig[idx+j]) for j in range(-720,721,60) if abs(j)>=300]
    return c+idx-780 if v>=4*median(background) else None


def search(x,times,shift,step=False):
    picks = []
    for t in times:
        p = local_peak(x,t+shift,step)
        if p is None or (picks and p<picks[-1]+60):
            return ()
        picks.append(p)
    return tuple(picks)


def inventory(rows):
    """Rebuild the two upper pools from consecutive starts in each sheet."""
    def end(c):
        return c['first']+sum(c['g'])
    def veto(c):
        return any(u['tag']!=c['tag'] and len(u['g'])==len(c['g']) and
                   max(abs(a-b) for a,b in zip(u['g'],c['g']))<120 for u in rows)
    pulse,lab = [],[]
    for key in sorted({(r['rec'],r['first']) for r in rows}):
        name,t = key
        if name in ('sw140b_Coda_27','sw143a_Coda_8'):
            continue
        v = [c for c in rows if c['rec']==name]
        def good(c):
            return len(c['g'])>=2 and sum(d['first']==c['first'] for d in v)==1
        group = sorted(v,key=lambda c:c['first'])
        i = next(j for j,c in enumerate(group) if c['first']==t)
        if i==0 or i+1==len(v):
            continue
        p,a,b = group[i-1:i+2]
        if not good(a) or not good(b) or b['first']-end(a)<3000 or veto(a):
            continue
        if a['wearer'] and b['other'] and len(a['g'])==4 and b['first']-end(a)<=600000:
            earlier = [c for c in group if c['other'] and good(c) and 3000<=t-end(c)<=3600000]
            if earlier:
                u,w = max(earlier,key=end)['g'],b['g']
                lab.append((b['first']-end(a),w[1]*u[0]/(w[0]*u[1]),len(w)==2,
                            min(w[0]-u[0],w[1]-u[1])>0))
        if (p['wearer'] and a['other'] and b['wearer'] and good(p) and end(p)<t
                and t-p['first']<=1800000 and b['first']-t<=1800000
                and not veto(p) and not veto(b)
                and min(p['g'][:2]+a['g'][:2]+b['g'][:2])>=600):
            z,h = p['g'],b['g']
            pulse.append(z[0]<z[-1] and h[0]>h[-1] or z[0]>z[-1] and h[0]<h[-1])
    return (len(pulse),sum(pulse),len(lab),*[len(set(v)) for v in zip(*lab)],
            sum(v[2] for v in lab),sum(v[3] for v in lab))


def check(table,root,manifests=Path(__file__).resolve().parent):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import peak_returns as first
    data = records(table,root,manifests/'inputs.sha256')
    source = first.read(table,root,manifests/'inputs.sha256')
    may = sorted(day for day in data if day.year==2018)
    assert [inventory(data[d]) for d in may]==[
        (18,0,17,17,17,1,2,0,9),(16,2,19,19,19,1,2,0,5)]
    print("verified outcome pools")
    requested = {(k[0],k[-1]) for d in may for k in cases(d,data[d],"opening",False)}
    got = first.retime(source,root,manifests,requested)
    own = {}
    for rec in sorted({f for f,_ in requested}):
        sound,rate = sf.read(root/'S04'/(rec+'.flac'),dtype='int32')
        assert rate==60000 and not (sound%65536).any()
        x = sound//65536
        allmarks = {c['row']:list(accumulate(c["g"],initial=c["first"])) for d in may
                    for c in data[d] if c['rec']==rec}
        for i,t in allmarks.items():
            if (rec,i) not in requested:
                continue
            times = t[:4]
            assert times[0]>=1807 and times[-1]<len(x)-1806
            assert all(abs(a-b)>120 for j,marks in allmarks.items() if i!=j
                       for a in times for b in marks)
            own[rec,i] = tuple(search(x,times,s,k) for s in (0,-1020,1020) for k in (0,1))
    assert own==got
    print('verified waveform searches',6*len(own))
    for gate in ('end','opening'):
        for thin in (False,True):
            other = {d:cases(d,r,gate,thin) for d,r in data.items()}
            allrows = first.select(source,gate,thin,False)
            for rule in ('median','maximum'):
                train = [row(case,rule) for d,trial in other.items()
                         if d.year<2018 and len(trial)>=2 for case in trial.values()]
                models = [fit(train,k)[0] for k in range(4)]
                fixed = fmean(q[1] for q in train)
                found = {(d,k):(labels,L) for d,k,labels,_,L in first.evaluate(allrows,rule,got)}
                count = 0
                for day in may:
                    trial = other[day]
                    for key,case in trial.items():
                        f,y,_ = row(case,rule)
                        donor = [models[3](row(case,rule,r[0][1][2])[0]) for k,r in trial.items() if k!=key]
                        pred = [m(f) for m in models]+[fixed]
                        tags,L = found[day.isoformat(),key]
                        labels = [y]
                        for peaks in own[key[0],key[-1]]:
                            if not peaks:
                                labels.append(-1)
                                continue
                            g = [v-u for u,v in pairwise(peaks)]
                            vals = case[0][0][:3] if rule=='median' else g[:2]
                            labels.append(int(sum(a<g[-1] for a in vals)>=2))
                        assert tuple(labels)==tags
                        for outcome in (0,1):
                            err = [(q-outcome)**2 for q in pred]+[fmean((v-outcome)**2 for v in donor)]
                            assert max(abs(v-w) for v,w in zip(L[outcome],err,strict=True))<1e-9
                        count+=1
                assert count==len(found)
                print('verified',gate,thin,rule,count,'answers and losses for both binary labels')


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
