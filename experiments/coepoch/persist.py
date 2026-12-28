"""Count synchronized angular runs without exporting individual cases."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent


def samples(parent):
    counts, records = Counter(), []
    test = set()
    for group, station, prefix in parent['GROUPS']:
        edges, _, cases, *_ = parent['audit'](group, station, prefix)
        if group != '2022':
            test.update(edges)
        pairs = Counter()
        for a,b,_ in cases:
            assert a.week == b.week and a.recording == b.recording
            ids = sorted([int(a.whale),int(b.whale)])
            pairs[a.recording,a.week,*ids] += 1
        if not pairs:
            continue
        tracks = {(r,i):{} for r,w,a,b in pairs for i in [a,b]}
        for row in parent['rows'](f'experiments/aeon/{prefix}tracks.csv.gz'):
            if row['station_day'][:-8]!=station or row['tilt']!='0':
                continue
            key = row['recording'],int(row['whale'])
            if key not in tracks:
                continue
            second = Decimal(row['second'])
            assert second not in tracks[key]
            tracks[key][second] = Decimal(row['bearing'])
        for (r,week,a,b),n in pairs.items():
            x,y = tracks[r,a],tracks[r,b]
            def wrap(d):
                return ((d+180)%360+360)%360-180
            shared = {t:wrap(y[t]-x[t]) for t in x.keys() & y.keys()}
            panel = 'development' if group=='2022' else 'test'
            counts[panel] += n
            records.append((panel,group,week,r,n,shared))
    assert counts == {'development':29,'test':21}
    assert parent['support'](test)[::2] == (407,274,57)
    return records


def classify(series,angle,duration):
    runs = [[series[t+k] for k in range(0,duration+1,30)] for t in series
            if all(t+k in series for k in range(0,duration+1,30))]
    unsigned = any(min(map(abs,w))>=angle for w in runs)
    ordered = any(all(angle <= sign*v < 180 for v in w) for w in runs for sign in (-1,1))
    return bool(runs),unsigned,ordered


def summary(data,panel,angle,duration,unit):
    counts = Counter()
    groups, recordings = set(),set()
    by_week = defaultdict(Counter)
    for p,g,w,r,n,series in data:
        if p!=panel:
            continue
        available,unsigned,ordered = classify(series,angle,duration)
        weight = n if unit=='case' else 1
        row = dict(total=weight,available=weight*available,unsigned=weight*unsigned,ordered=weight*ordered)
        counts.update(row)
        by_week[w].update(row)
        if ordered:
            groups.add(g)
            recordings.add((g,r))
    rates = [(counts['ordered']-c['ordered'])/(counts['total']-c['total'])
             for c in by_week.values() if counts['total']>c['total']]
    return dict(panel=panel,angle=angle,duration=duration,unit=unit,**counts,
                groups=len(groups),recordings=len(recordings),weeks=len(by_week),
                omit_min=f'{min(rates):.6f}' if rates else '',
                omit_max=f'{max(rates):.6f}' if rates else '')


if __name__ == '__main__':
    data = samples(runpy.run_path(str(HERE.parent/'recheck-company-identity/score.py')))
    rows = [summary(data,p,a,t,u) for p in ('test','development')
            for a in (15,30) for t in (60,120) for u in ('case','pair')]
    with (HERE/'persist.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
