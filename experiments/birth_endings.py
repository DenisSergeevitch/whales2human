"""Retest T-983 and T-986. Reuse T-983 features, donors, ridge and rounding."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, pairwise, accumulate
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


def change(g):
    def labels(v):
        return tuple(i for i,x in enumerate(v) if x==max(v)),sum(
            a<b>c for a,b,c in zip(v,v[1:],v[2:]))
    def diff(v):
        return [int(a!=b) for a,b in zip(native,labels(v))]
    scale = lcm(2,*(x.denominator for x in g))
    ticks = [int(x*scale) for x in g]
    native = labels(ticks)
    direct = diff([(v+scale//2)//scale for v in ticks])
    times = list(accumulate(ticks,initial=0))
    cuts = sorted({0,scale,*((-v-scale//2)%scale for v in times)})
    length = [0,0]
    for u,v in pairwise(cuts):
        t = [(x+scale//2+u)//scale for x in times]
        for j,z in enumerate(diff([b-a for a,b in pairwise(t)])):
            length[j] += z*(v-u)
    return [(flag,Fraction(x,scale)) for flag,x in zip(direct,length)]



HERE = Path(__file__).resolve().parent
BIRTH = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
SHEETS = "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
PREVIOUS = "b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce"
TASKS = "assign-single", "deletion-both", "deletion-tolerance"


def inventory(paths):
    _, _, birth, *folders = paths
    assert sha256(birth.read_bytes()).hexdigest() == BIRTH
    def manifest(name, pin):
        m = HERE / (name + ".sha256")
        assert sha256(m.read_bytes()).hexdigest() == pin
        return {Path(p).name: h for line in m.read_text().splitlines()
                for h, p in [line.split()] if p.endswith(".xls")}
    sheets = manifest("paired-opening", SHEETS)
    prev = manifest("coda-sonar", PREVIOUS)
    assert len(sheets) == 33 and len(prev) == 12 and prev.items() <= sheets.items()
    result = []
    for name in sorted(sheets, key=lambda n: (n not in prev, n)):
        path = next(root / name for root in folders if (root / name).is_file())
        assert sha256(path.read_bytes()).hexdigest() == sheets[name]
        result.append((name in prev, path))
    return result


def extension(paths, train):
    tallies, groups = defaultdict(Counter), defaultdict(list)
    known = {tuple(a+b) for t in train.values() for a,b in zip(t[4], t[5])}
    earlier, prior, segments = set(), defaultdict(list), set()
    def keep(key, name, i, g):
        u = tuple(g[:6])
        tallies[key]["training_match"] += u in known
        tallies[key]["prior_match"] += u in earlier
        groups[key].append((name, i, *encode(g[:6])))

    for old, path in inventory(paths):
        key = "earlier" if old else path.stem[:6]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(sheet.nrows):
            tally = tallies[key]
            tally["all"] += 1
            t = [Fraction(str(v)) for v in sheet.row_values(i) if v != ""]
            g = [b-a for a,b in pairwise(t)]
            if len(g)<6 or min(g[:6])<=0:
                tally["ineligible"] += 1
                continue
            if old:
                earlier.add(tuple(g[:6]))
            elif any(p!=path and all(abs(a-b)<Fraction(1,500) for a,b in zip(z,g))
                     for p,z in prior[len(g)]):
                tally["possible_copy"] += 1
                continue
            else:
                keep(key, path.stem, i+1, g)
            prior[len(g)].append((path, g))

    with paths[2].open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            name = row["Recording"]
            segments.add(name)
            tallies["S05"]["all"] += 1
            g = [Fraction(row[f"ICI{j}"]) for j in range(1,7)]
            if min(g) <= 0:
                tallies["S05"]["ineligible"] += 1
                continue
            keep("S05", name, i, g)
    assert len(segments) == 17
    result = {}
    for key, tally in sorted(tallies.items()):
        group = groups[key]
        print("audit", key, dict(tally), "kept", len(group))
        if len(group)<2:
            continue
        names, lines, x, y, a, b = zip(*group)
        result[key] = names, lines, np.array(x), np.array(y), a, b
    return result, sorted(segments)


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument("paths", type=Path, nargs="+", help="S01 S02 S05 Remote [Remote...]")
    return p.parse_args().paths


def drop(values, names, segments):
    # Keep all other calls pooled. These ranges do not give sampling intervals.
    out = np.array([values[np.array(names)!=s].mean(0) for s in segments
                    if any(t!=s for t in names)])
    return np.round(np.c_[out.min(0), out.max(0)].ravel(), 9)


def main(paths):
    calendar, train = set(), {}
    for key, path in zip(("S01", "S02"), paths):
        train.update(read(key, path, calendar))
    assert "2023-07-08" not in calendar
    tests, segments = extension(paths, train)
    for dst, test in tests.items():
        names, lines, x, y, before, after = test
        print("test", dst, len(lines), "files", len(set(names)), "features",
              *(len(x)-max(Counter(c).values()) for c in x[:,29:].T), "events", *y.sum(0))
        if dst == "CETI23":
            for file, i, row, a, b in zip(names, lines, y, before, after):
                if any(row[1:]):
                    print("rare", file, i, *row, "min-ms", float(1000*min(a+b)))
        clock, from_names, whole = [], [], 0
        for file, a, b in zip(names, before, after):
            gaps = [v*1000 for v in a+b]
            if min(gaps) >= 1:
                clock.append(list(map(float, change(gaps)[1])))
                from_names.append(file)
                whole += all(v.denominator==1 for v in gaps)
        if len(clock)>=2:
            moves = np.array(clock)
            print("maxima", dst, len(clock), "whole-ms", whole, "count", *np.round(moves.sum(0),9),
                  "share", *np.round(moves.mean(0),9))
            if dst=="S05":
                print("omit-maxima", *drop(moves, from_names, segments))
        for src, data in train.items():
            near = donors(data, test)[:,0,:]
            for j, key in enumerate(TASKS):
                p, beta = model(data, test, j)
                scores = np.c_[p, near[:,j]]
                loss = (scores-y[:,j,None])**2
                print("loss", dst, src, key, "sparse", round(beta,9), *np.round(loss.mean(0),9))
                if dst=="S05":
                    print("omit-gains", src, key,
                          *drop(loss[:,[0,2,3]]-loss[:,[1]], names, segments))
                i = np.argmax(loss[:,1]-loss[:,3])
                print("miss", names[i], lines[i], y[i,j], *np.round(scores[i,[1,3]],9))


if __name__ == "__main__":
    main(arguments())
