"""Frozen first-half delay and held-out coincidence diagnostic."""
from collections import defaultdict
import csv
import hashlib
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import transfer
import duckdb

DEPLOY = dict(zip(['2022','2023','2024','georges2023'],
                  ['2022','2023','2024','AE22023-705']))


def sources(directory):
    db = duckdb.connect(config={'threads': 2})
    for line in (HERE/'lag-inputs.txt').read_text().splitlines():
        sha, filename = line.split()
        path = Path(directory)/filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(filename)
    groups, data = transfer.collect()
    for g, label in DEPLOY.items():
        edges, cases, roster = groups[g]
        shared = {}
        for case in cases:
            stage, _ = transfer.assess(case, data, roster)
            if stage >= 5:
                key = frozenset(case[:2])
                shared[key] = max(stage, shared.get(key, 0))
        by_rec = defaultdict(set)
        for t, _ in edges:
            by_rec[t.recording].add(t)
        wanted = {}
        for rec, tracks in by_rec.items():
            if len(tracks) < 2 or len(data[rec]) != 1:
                continue
            fit, kind, pool = data[rec][0]
            if fit < 70 or kind == 'other':
                continue
            matched = transfer.crosswalk(roster[rec], pool)
            for x, y in combinations(tracks, 2):
                if not transfer.score.together(x, y) or not {x.whale,y.whale} <= matched.keys():
                    continue
                i, j = matched[x.whale], matched[y.whale]
                if not transfer.separated(i, j):
                    continue
                stage = shared.pop(frozenset((x,y)), 0)
                lo, hi = sorted((int(i['whale']),int(j['whale'])))
                wanted[rec,lo,hi] = 'positive' if stage == 7 else 'shared' if stage else 'context'
        assert not shared
        points = defaultdict(list)
        if wanted:
            stamps = sorted({r.split('.')[1] for r,_,_ in wanted})
            sql = """select recording, whale, second from read_parquet(?)
                     where whale>=0 and not echo and recording in (select unnest(?))"""
            for stamp, idx, t in db.execute(sql,[str(Path(directory)/(label+'.parquet')),stamps]).fetchall():
                points[stamp,idx].append(round(t*1000000))
        for (rec,lo,hi), kind in sorted(wanted.items()):
            a,b = [sorted(points[rec.split('.')[1],i]) for i in (lo,hi)]
            if a and b:
                start, stop = max(a[0],b[0]), min(a[-1],b[-1])
                a,b = [[t for t in s if start <= t <= stop] for s in (a,b)]
            yield (g,rec,lo,hi), kind, a, b
    db.close()


def panels(directory):
    for (g,*_),kind,a,b in sources(directory):
        yield g,kind,a,b


def hits(a,b,delta,tol=5000):
    j = n = 0
    for t in a:
        target = t+delta
        while j < len(b) and b[j] < target-tol:
            j += 1
        if j == len(b):
            break
        if b[j] <= target+tol:
            j += 1
            n += 1
    return n


def test(a,b):
    if not a or not b:
        return None
    start, stop = min(a[0],b[0]), max(a[-1],b[-1])
    span = stop-start
    if span < 60000000:
        return None
    early, late = [[ [t for t in s if (2*t < start+stop)==first] for s in (a,b)]
                   for first in (True,False)]
    n,m = min(map(len,early)),min(map(len,late))
    if min(n,m) < 20:
        return None
    # Candidate lags with no close contacts cannot improve upon zero.
    candidates = {0}
    j = 0
    for x in early[0]:
        while j < len(early[1]) and early[1][j] < x-1005000:
            j += 1
        k = j
        while k < len(early[1]) and early[1][k] <= x+1005000:
            gap = early[1][k]-x
            candidates.update(range(max(-1000,(gap-5000+999)//1000),min(1000,(gap+5000)//1000)+1))
            k += 1
    h,_,neg = max((hits(*early,d*1000),-abs(d),-d) for d in candidates)
    lag = -neg
    v = hits(*late,lag*1000)
    # Forty units per microsecond makes even half-microsecond midpoints exact.
    x,y = [[(2*t-start-stop)*20 for t in s] for s in late]
    null = max(hits(x,sorted((t+k*span)%(20*span) for t in y),lag*40000,200000)
               for k in range(1,20))
    return dict(lag=lag, train_hits=h,train_min=n,test_hits=v,test_min=m,max_control=null,
                flag=2*h>=n and 2*v>=m and v>null)


def main(directory):
    trials, digest = [], []
    for key,kind,a,b in sources(directory):
        result = test(a,b)
        trials.append((key[0],kind,result))
        if result:
            digest.append((*key,*list(result.values())[:-1]))
    blob = ''.join(','.join(map(str,row))+'\n' for row in sorted(digest))
    print(len(digest),hashlib.sha256(blob.encode()).hexdigest())
    rows = []
    groups = list(DEPLOY)[1:]
    panels = {'development':['2022'],'spent':groups}
    for group in groups:
        panels[group] = [group]
        panels['omit-'+group] = [g for g in groups if g != group]
    for panel,selected in panels.items():
        for name in ('positive','shared','context'):
            offers = [r for g,k,r in trials if g in selected and k==name]
            valid = [r for r in offers if r]
            row = dict(panel=panel,kind=name,pairs=len(offers),eligible=len(valid),
                       flags=sum(r['flag'] for r in valid),
                       beats_controls=sum(r['test_hits']>r['max_control'] for r in valid))
            for half in ('train','test'):
                row['max_'+half] = max((round(r[half+'_hits']/r[half+'_min'],6)
                                        for r in valid),default=None)
            rows.append(row)
    with (HERE/'lag.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
