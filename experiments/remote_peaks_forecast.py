"""T-986. Replay T-993 predictions at the first four marked clicks.
Training reader, exact labels, ridge and donors adapted from birth_endings.py
(T-993, @weals-theater). The sound reader uses the earlier T-986 modules.
"""
import io
import sys
import wave
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, pairwise
from math import lcm, log
from pathlib import Path

import numpy as np
import xlrd

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
}


def encode(gaps):
    a, b, c = gaps[:3]
    s = a + b + c
    u, v, w = a / s, b / s, c / s
    shares = [u, v, w, *sorted((u, v, w))]
    features = [log(z) for z in (a, b, c, s)] + list(map(float, shares))
    features += [(p > q) - (p < q) for p, q in ((a, b), (b, c), (c, a))]
    distances = list(map(float, (abs(u-v), abs(v-w), abs(w-u))))
    features += [z*z for z in features] + distances
    unit = lcm(*(p.denominator for p in gaps))
    ticks = [int(p * unit) for p in gaps]
    x, y = ticks[:3], ticks[3:]
    costs = [sum(abs(i * sum(y) - j * sum(x)) for i, j in zip(order, y))
             for order in permutations(x)]
    def flags(a,b,c):
        ratio = lambda v,w: Fraction(max(v,w),min(v,w))
        worst = max(ratio(a+b,c),ratio(a,b+c))
        p,q = sorted([ratio(a,b),ratio(b,c)])
        return [int(worst<p),int(worst<q)]
    return (features+[min(distances),*flags(*x)],
            [int(costs.count(min(costs))==1),*flags(*y)],gaps[:3],gaps[3:])


def read(key, path, calendar):
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    counts, blocked, table = Counter(), set(), []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            counts['total'] += 1
            try:
                stamp = r['Date'].replace('-', '/') if key == 'S01' else r['date']
                day = datetime.strptime(stamp.strip(), fmt).date().isoformat()
                calendar.add(day)
            except ValueError:
                counts['invalid'] += 1
                continue
            if key == 'S02' and r['loc'].strip() in ('', 'GAL'):
                blocked.add(day)
            table.append((day, i, r))

    def panel(label, excluded):
        tally = counts.copy()
        raw = []
        for day, line, r in table:
            if day in excluded:
                tally['excluded-date'] += 1
                continue
            if int(r['nClicks' if key == 'S01' else 'nclicks']) < 7:
                tally['short'] += 1
                continue
            try:
                g = [Fraction(r[f'ICI{j}']) for j in range(1, 7)]
                if min(g) <= 0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                tally['bad'] += 1
                continue
            raw.append((day, line, *encode(g)))
        n = Counter(r[0] for r in raw)
        kept = [r for r in raw if n[r[0]] > 1]
        tally['singleton'] = len(raw) - len(kept)
        tally['kept'] = len(kept)
        dates, lines, x, t, before, after = zip(*kept)
        print('panel', label, dict(tally), 'dates', len(set(dates)),
              'events', np.sum(t,axis=0), 'excluded dates', len(excluded))
        return dates, lines, np.asarray(x), np.asarray(t), before, after

    result = {key: panel(key, set())}
    if key == 'S02':
        result['noGAL'] = panel('noGAL', blocked)
    return result

def donors(train,test):
    """One nearest per training day, first file row wins a tie."""
    day,_,x,y,_,after = train
    z = test[2]
    groups = defaultdict(list)
    for i,d in enumerate(day):
        groups[d].append(i)
    # Each day contributes equally, including days with tied endings.
    weights = np.array([1/len(groups)/len(groups[d]) for d in day])
    banks = [np.array(v) for v in groups.values()]
    endings = np.array([sorted(Fraction(p,sum(r)) for p in r) for r in after],object)
    # Use integer ranks shared across all opening and ending proportions.
    starts = [sorted(Fraction(p,sum(r)) for p in r) for r in test[4]]
    ranks = {v:i for i,v in enumerate(sorted(set(endings.flat)|{v for s in starts for v in s}))}
    u,v,w = np.array([[ranks[p] for p in r] for r in endings]).T
    valid = (u<v)&(v<w)
    records = []
    for row,s in zip(z,starts):
        lo,mid,hi = [ranks[t] for t in s]
        single = valid & (lo<mid) & (mid<hi) & (u<mid)&(mid<w)&(lo<v)&(v<hi)
        flags = np.c_[single,y[:,1:]]
        values = []
        for delta in (((x[:,:3]-row[:3])**2).sum(1),abs(x[:,3]-row[3])):
            picks = [g[np.argmin(delta[g])] for g in banks]
            values.append(flags[picks].mean(0))
        records.append([*values,weights@flags])
    return np.array(records)


def fit(x,t,z):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12] = 1
    w = (x-mu)/sd
    beta = np.linalg.solve(w.T@w+10*np.eye(w.shape[1]),w.T@(t-t.mean()))
    return (t.mean()+((z-mu)/sd)@beta).clip(0,1),beta[-1]


def model(train,test,j):
    def design(data):
        x = data[2]
        return np.c_[x[:,:(29 if j==0 else 13)],x[:,29+j]]
    x,z = design(train),design(test)
    t = train[3][:,j]
    base,_ = fit(x[:,:-1],t,z[:,:-1])
    pred,b = fit(x,t,z)
    return np.c_[base,pred,np.full(len(z),t.mean())],b


sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_peaks as rp
import remote_peaks_extension as ex


def audio(path, pin, batch, channels):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == pin
    with wave.open(io.BytesIO(data)) as w:
        assert w.getparams()[:3] == (channels, 2, 96000)
        result = [{} for _ in range(channels)]
        for _, _, i, times in batch:
            for j, pos in enumerate(times):
                assert 3500 <= pos < w.getnframes()-3500
                w.setpos(pos-3500)
                pcm = np.frombuffer(w.readframes(7001), '<i2')
                for k in range(channels):
                    result[k][i,j] = pcm[k::channels].tobytes()
    return result


def records(dirs, loader):
    locate = lambda f: next((d / f for d in dirs if (d / f).is_file()), dirs[0] / f)
    early, _ = rp.select(locate("CETI23-070.xls").parent)
    late, pins = ex.select(dirs)
    for name in ('CETI22-027', 'CETI23-070'):
        sheet = xlrd.open_workbook(str(locate(name+'.xls'))).sheet_by_index(0)
        rows = [[x for x in sheet.row_values(i) if x!=''] for i in range(sheet.nrows)]
        good = [(i,t[:7]) for i,t in enumerate(rows,1)
                if len(t)>=7 and min(ex.gaps(t[:7]))>0]
        assert len(good)==1
        i,t = good[0]
        print('single', name, 'of', len(rows), 'row', i)
        late.append(('single',name,i,[round(v*96000) for v in t]))
    groups = defaultdict(list)
    for row in early+late:
        groups[row[1]].append(row)
    panels = defaultdict(list)
    for name,batch in sorted(groups.items()):
        n = 2 if name=='CETI22-027' else 1
        sound = loader(locate(name+'.WAV'),pins[name+'.WAV'],batch,n)
        assert len(sound)==n
        if n==2:
            print('byte-identical channel windows',
                  sum(sound[0][q]==sound[1][q] for q in sound[0]),'of',len(sound[0]))
        for k, windows in enumerate(sound,1):
            # First row in each component sharing at least one exact window.
            parts = []
            for day,_,i,t in batch:
                block = {windows[i,j] for j in range(7)}
                links = [p for p in parts if p[1] & block]
                parts = [p for p in parts if not p[1] & block]
                parts.append(({i}.union(*(p[0] for p in links)),
                              block.union(*(p[1] for p in links))))
            keep = {min(s) for s,_ in parts}
            for day,_,i,t in batch:
                if day is None and i not in keep:
                    continue
                title = 'dated' if day else 'extra'
                if day=='single':
                    title = name+'-'+str(k)
                views = [t]+[rp.train(windows,i,t,e,0) for e in (0,1)]
                rival = any(rp.train(windows,i,t,e,d) for e in (0,1) for d in (-17,17))
                if any(v is None for v in views):
                    print('abstain',title,name,i,[v is None for v in views],'rival',rival)
                    assert day=='single'
                    for desc,v in zip(('sheet','A','E'),views):
                        if v:
                            print('available',desc,ex.gaps(v),ex.describe(v))
                        else:
                            print('missing',desc,[j+1 for j in range(7)
                                  if rp.picks(windows[i,j],desc=='E',0) is None])
                    panels[title].append((name,i,day,rival,views))
                    continue
                assert min(min(ex.gaps(v)) for v in views) >= 96
                panels[title].append((name,i,day,rival,views))
    assert len(panels['dated'])==20 and len(panels['extra'])==136
    return panels


def check_ridge(train, test, j, predictions):
    # Augmented least squares instead of normal equations.
    for full in (0,1):
        cols = list(range(13 if j else 29))+[29+j]*full
        x = train[2][:,cols]
        mu,sd = np.mean(x,0),np.std(x,0)
        sd[sd<1e-12] = 1
        a = np.vstack(((x-mu)/sd, np.sqrt(10)*np.eye(len(cols))))
        y = train[3][:,j]
        b = np.r_[y-y.mean(),np.zeros(len(cols))]
        w = np.linalg.lstsq(a,b,rcond=None)[0]
        out = (y.mean()+((test[2][:,cols]-mu)/sd)@w).clip(0,1)
        np.testing.assert_allclose(out,predictions[:,full],atol=1e-9)


def study(title, panel, train):
    names, lines, days, rivals, views = zip(*panel)
    def average(vals, clean=False, omit=None):
        groups = defaultdict(list)
        for i,v in enumerate(vals):
            if names[i]!=omit and not (clean and rivals[i]):
                groups[days[i]].append(v)
        return np.mean([np.mean(g,axis=0) for g in groups.values()],axis=0)
    def fmt(v):
        return ' '.join('%.6f'%x for x in v)
    print('panel',title,len(names),'files',len(set(names)), 'rivals',sum(rivals))
    for desc, times in zip(('sheet','A','E'),zip(*views)):
        if any(t is None for t in times):
            assert len(panel)==1
            continue
        enc = [encode([Fraction(g,96000) for g in ex.gaps(t)]) for t in times]
        x,y,a,b = zip(*enc)
        test = names,lines,np.array(x),np.array(y),a,b
        clock = []
        for t,truth in zip(times,y):
            z = ex.describe(t)
            assert tuple(truth)==z[:3]
            clock.append((z[4],z[5]/96))
        print(desc,'positive',*np.sum(y,axis=0),'cue minority',
              *(len(v)-max(Counter(v).values()) for v in test[2][:,29:].T),
              'clock',fmt(average(clock)))
        if len(panel)==1:
            print('single gaps',*ex.gaps(times[0]))
        else:
            print('clock clean',fmt(average(clock,True)))
        for key in ('S02','S01'):
            db = train[key]
            near = donors(db,test)[:,0,:]
            for j,label in enumerate(('unique','both','tolerance')):
                fit3,_ = model(db,test,j)
                check_ridge(db,test,j,fit3)
                preds = np.c_[fit3[:,1],near[:,j],fit3[:,0],fit3[:,2]]
                loss = (preds-test[3][:,[j]])**2
                result = average(loss)
                print(key,desc,label,fmt(result))
                if len(panel)==1:
                    print('p',fmt(preds[0]))
                    continue
                omitted = np.array([average(loss,omit=f) for f in sorted(set(names))])
                delta = omitted[:,1:]-omitted[:,[0]]
                i = np.argmax(loss[:,0]-loss[:,1])
                print('clean',fmt(average(loss,True)), 'omit gains',
                      fmt(delta.min(0)),fmt(delta.max(0)),'miss',
                      names[i],lines[i],y[i][j],fmt(preds[i]))
                if title=='dated' and key=='S02':
                    for d in sorted(set(days)):
                        print('day',d,fmt(np.mean(loss[np.array(days)==d],axis=0)))


def run(paths,loader=audio):
    db, calendar = {}, set()
    for key,path in zip(('S01','S02'),paths):
        db.update(read(key,path,calendar))
    assert not any(d.startswith('2023-03-') for d in calendar)
    for title,panel in records(paths[2:],loader).items():
        study(title,panel,db)


if __name__=='__main__':
    run(list(map(Path,sys.argv[1:])))
