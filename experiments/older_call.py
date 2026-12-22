"""T-984. Predict resemblance to the older wearer call. Selection and fit adapted from T-977."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from functools import lru_cache
from statistics import median, pstdev
from math import log
from pathlib import Path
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


def select(days, thin, verbose):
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
            for i,(p,a,b) in enumerate(zip(seq,seq[1:],seq[2:])):
                old = b.start-a.end >= sec//20
                if rec in SKIP:
                    stats["disputed"]+=1
                elif any(c in veto or starts[c.start]>1 or len(c.gaps)<2
                         or min(c.gaps[:2])<sec//100 for c in (p,a,b)):
                    stats["quality"]+=1
                elif (p.role,a.role,b.role)!=(1,0,1) or p.identity!=b.identity or p.identity==9999:
                    stats["roles"]+=1
                elif p.end >= a.start or max(a.start-p.start,b.start-a.start)>30*sec:
                    stats["history"]+=1
                elif not old:
                    stats["gate"]+=1
                else:
                    order = (rec,b.start) if may else (b.start,rec)
                    previous = [r for r in seq[:i] if r.role==1 and r.identity==p.identity]
                    if not previous:
                        stats["missing"]+=1
                        continue
                    q = previous[-1]
                    if (q in veto or starts[q.start]!=1 or len(q.gaps)<2 or
                            min(q.gaps[:2])<sec//100 or not 0<p.start-q.end<=60*sec):
                        stats["badQ"]+=1
                        continue
                    eligible.append((order,q,p,a,b))
        seen = set()
        group = []
        for _,q,p,a,b in sorted(eligible):
            if thin and not seen.isdisjoint((q,p,a,b)):
                stats["reuse"]+=1
                continue
            seen.update((q,p,a,b))
            group.append((sec,q,p,a,b))
        if len(group)>=2:
            kept[d] = group
            stats['kept'] = len(group)
        else:
            stats['single'] = len(group)
        if verbose:
            print("selection",thin,d,len(recs),sum(stats.values()),dict(stats))
    return kept


KEYS = ("duration count mean median shortest longest first last lead tail "
        "change range scatter concentration centre jumps").split()


@lru_cache(None)
def profile(g,sec):
    logs = [log(x/sec) for x in g]
    n = len(g)
    return [log(sum(g)/sec), log(n+1), log(sum(g)/n/sec), log(median(g)/sec),
            min(logs), max(logs), logs[0], logs[-1], log(g[1]/g[0]),
            log(g[-1]/g[-2]), log(g[-1]/g[0]), log(max(g)/min(g)), pstdev(logs),
            sum(t*t for t in g)/sum(g)**2,
            sum(i*t for i,t in enumerate(g))/((n-1)*sum(g)),
            sum(abs(log(u/v)) for u,v in zip(g,g[1:]))/(n-1)]


def row(day,unit,q,p,a,b):
    base = []
    for g in (p.gaps,a.gaps,q.gaps):
        y = np.log(np.array(g)/unit)
        base.extend((log(len(g)),log(sum(g)/unit),y[0],y[-1],y.mean(),y.std()))
    base += [log((a.start-p.start)/unit),log((a.start-p.end)/unit),
             log((p.start-q.end)/unit)]
    return (day,(a.rec,q.row,p.row,a.row,b.row),base,
            *(profile(c.gaps,unit) for c in (q,p,a,b)))


def belongs(day,label):
    return day not in MAY if label=='early' else label==day

def fit(x, y, train):
    """Ridge with a free intercept. Cross-check using augmented least squares."""
    mean, sd = x[train].mean(0), x[train].std(0)
    sd[sd < 1e-12] = 1
    z = (x[train]-mean)/sd
    m = y[train].mean()
    beta = np.linalg.solve(z.T@z+10*np.eye(len(sd)), z.T@(y[train]-m))
    u = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0., np.sqrt(10)*sd])
    other = np.linalg.lstsq(np.vstack([u[train],penalty]),
                            np.r_[y[train],np.zeros(len(penalty))], rcond=None)[0]
    pred = m+((x-mean)/sd)@beta
    np.testing.assert_allclose(u@other,pred,atol=1e-8,rtol=0)
    np.testing.assert_allclose(other[1:]*sd,beta,atol=1e-8,rtol=0)
    return pred, beta[-1], other[-1]


def enough(v, ds):
    return (len(v)-max(Counter(v).values()) >= 8 and
            sum(len(set(v[ds==d]))>1 for d in set(ds))>=5)


def evaluate(rows, label, key, j, thin=False, training=None, clip=False):
    d, loc, hist, Q, P, A, B = zip(*rows)
    d = np.array(d)
    q,p,a,b = (np.asarray(z)[:,j] for z in (Q,P,A,B))
    span = abs(q-p)
    x = np.c_[hist,q,p,span]
    c = abs(a-p)-abs(a-q)
    y = abs(b-p)-abs(b-q)
    # Collapse numerical noise only when counting repeated values for support.
    test = np.array([belongs(day,label) for day in d])
    if not test.any():
        print("absent",label,thin,key)
        return "low",False
    def loss(p,v):
        return abs(p-v)
    daily, slopes, misses = [], [], []
    for day in sorted(set(d[test])):
        idx = np.flatnonzero(test & (d==day))
        tr = (d!=day) if training is None else training
        assert not any(tr & (d==day))
        prev = fit(x,y,tr)[0][idx]
        pred, b, coef = fit(np.c_[x,c],y,tr)
        const = np.median(y[tr])
        moved = np.array([[abs(a[k]-p[i])-abs(a[k]-q[i]) for k in idx if k!=i] for i in idx])
        shifts = pred[idx,None]+coef*(moved-c[idx,None])
        if clip:
            u = span[idx]
            prev = np.clip(prev,-u,u)
            pred = np.clip(pred,-span,span)
            shifts = np.clip(shifts,-u[:,None],u[:,None])
            const = np.clip(const,-u,u)
        scores = np.column_stack([loss(prev,y[idx]),loss(pred[idx],y[idx]),
                                  loss(const,y[idx]),loss(np.zeros(len(idx)),y[idx]),
                                  loss(-span[idx],y[idx]),
                                  loss(shifts,y[idx,None]).mean(1)])
        daily.append(scores.mean(0))
        slopes.append(b)
        print("day",label,thin,key,day,len(idx),*daily[-1],b)
        for i,row in zip(idx,scores):
            misses.append((row[1]-row[0], str(day), str(loc[i]), y[i], prev[np.searchsorted(idx,i)], pred[i]))
    print("miss",label,thin,key,*max(misses))
    scores = np.asarray(daily)
    gains = scores[:,[0,2,3,4,5]]-scores[:,[1]]
    sd = len(daily)
    slope = np.mean(slopes)
    c,y = np.round(c,12),np.round(y,12)
    vary = sum(len(set(c[test & (d==day)]))>1 and len(set(y[test & (d==day)]))>1
               for day in set(d[test]))
    supported = (sum(test)>=30 and vary>=5 and enough(c[test],d[test]) and enough(y[test],d[test]))
    print("support",label,thin,key,vary,*[(sum(len(set(v[test & (d==day)]))>1 for day in set(d[test])),
          int(sum(test)-max(Counter(v[test]).values()))) for v in (c,y)])
    if sd==1:
        supported = label!="early" and sum(test)>=10 and len(set(c[test]))>1 and len(set(y[test]))>1
        lo = omit = float('nan')
    else:
        ix = np.random.default_rng(46977).integers(sd,size=(9999,sd))
        bounds = np.quantile(gains[ix].mean(1),(.025,.975),axis=0)
        dropped = (gains.sum(0)-gains)/(sd-1)
        lo,omit = bounds[0].min(),dropped.min()
        print("bounds",label,thin,key,*bounds.ravel(),*dropped.min(0),*dropped.max(0))
    means = scores.mean(0)
    best = min(means[[0,2,3,4,5]])
    fail = slope<=0 or means[1]>=best
    win = not fail and means[1]<=.99*best and (sd==1 or min(lo,omit)>0)
    verdict = 'low' if not supported else 'fail' if fail else 'pass' if win else 'mixed'
    print("summary",label,thin,key,sum(test),sd,*means,slope,
          sum(gains[:,0]>0),lo,omit,verdict)
    return verdict, bool(means[1]<means[0])

if __name__=='__main__':
    pins = Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('inputs.sha256')
    data = read(Path(sys.argv[1]),Path(sys.argv[2]),pins)
    panels = {}
    for thin in (False,True):
        selected = select(data,thin,True)
        rows = [row(d,*turn) for d in selected for turn in selected[d]]
        for d,turns in selected.items():
            group = {c for t in turns for c in t[1:]}
            print('counts',thin,d,len(turns),len({r.rec for r in group}),len(group),
                  'short gaps',sorted(c.row for c in group if min(c.gaps)*100 < turns[0][0]))
        print('coverage',thin,len(rows),len({(d,r[2].rec) for d in selected for r in selected[d]}),
              len({(d,c) for d in selected for turn in selected[d] for c in turn[1:]}))
        states = defaultdict(list)
        for label in ('early',*MAY):
            for j,key in enumerate(KEYS):
                if label=='early':
                    result = evaluate([r for r in rows if r[0] not in MAY],label,key,j,thin)
                else:
                    train = np.array([r[0] not in MAY for r in rows])
                    result = evaluate(rows,label,key,j,thin,train)
                states[key].append(result)
        for key,x in states.items():
            panels[thin,key] = x
            print('panels',thin,key,*(v for v,g in x))
    for key in KEYS:
        states = [v for v,g in panels[False,key]]
        good = all(g for v,g in panels[True,key])
        status = ('fail' if 'fail' in states else 'candidate' if good and states==['pass']*3
                  else 'open')
        print('result',key,status)

    # Post hoc diagnostic. Is an impossible predicted contrast driving the
    # main loss or the best-looking earlier feature? Separately omit the
    # date containing a marked 4.8 microsecond interval and refit.
    selected = select(data,False,False)
    for mode in ("bounded","omit"):
        rows = [row(d,*t) for d in selected if not (mode=="omit" and d=="2015-03-31")
                for t in selected[d]]
        for label in ("early",*MAY):
            prior = [r for r in rows if r[0] not in MAY]
            group = prior if label=="early" else rows
            tr = None if label=="early" else np.array([r[0] not in MAY for r in rows])
            for key in ("duration","centre"):
                evaluate(group,label,key,KEYS.index(key),mode,tr,mode=="bounded")
