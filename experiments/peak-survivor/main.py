"""Which train is represented in a singleton window? Report only aggregates."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal
import io
from pathlib import Path
import runpy
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'who-clicks'
p = runpy.run_path(str(HERE.parent/'peak-restarts/audit.py'))


def records(detail=False,close_only=False):
    export = p['Exports'](None,None)
    with redirect_stdout(io.StringIO()):
        minutes,_ = p['load'](DATA,export)
        events = list(p['opportunities'](minutes,export))
    anchor = {line:local[0] for group in minutes.values() for line,local,_,_ in group}
    level = {i:Decimal(row['level']) for i,row in enumerate(p['read'](DATA,'voices'),2)}
    for t,site,key,targets in events:
        rows = list(p['coverage'](t,'M',targets))
        if {arm for _,arm,_,_ in rows}!=({'C'} if close_only else {'C','W'}):
            continue
        a,b,i,j = key
        local = anchor[a][i-1]<anchor[b][j-1]
        higher = level[a]>level[b] if level[a]!=level[b] else None
        for r,arm,h,k in rows:
            remote = targets[r][0].time<targets[r][1].time
            row = dict(night=p['evening'](t),event=key,arm=arm,n=int(h>0)+int(k>0),
                       hit=h>0,remote=remote,local=local,level=higher,receiver=r,minute=t)
            if detail:
                row.update(trains=minutes[t,site],projections=targets[r])
            yield row


def scores(rows,method):
    by_event = defaultdict(list)
    for row in rows:
        if row[method] is not None:
            by_event[row['night'],row['event']].append(int(row[method]==row['hit']))
    dates = defaultdict(list)
    for (night,_),values in by_event.items():
        dates[night].append(mean(values))
    n = sum(map(len,by_event.values()))
    correct = sum(map(sum,by_event.values()))
    score = mean(mean(v) for v in dates.values()) if dates else None
    return [len(rows),n,correct,len(by_event),len(dates),f'{score:.7f}' if dates else '']


def summary(rows):
    for arm in 'CW':
        pool = [r for r in rows if r['arm']==arm]
        freq = Counter(r['n'] for r in pool)
        print(arm,'none one both',*[freq[k] for k in range(3)])
        assert (len(pool),freq[2])==dict(C=(270,1),W=(301,190))[arm]
        one = [r for r in pool if r['n']==1]
        nights = sorted({r['night'] for r in pool})
        for method in ('remote','local','level'):
            counts = {(r['event'],r['night']) for r in one if r[method] is not None}
            sizes = Counter(d for e,d in counts)
            tests = [('all',one),('ten',[r for r in one if sizes[r['night']]>=10]),
                     ('reversed',[r for r in one if r['local']!=r['remote']])]
            for d in nights:
                tests.append((d,[r for r in one if r['night']==d]))
                tests.append(('omit_'+d,[r for r in one if r['night']!=d]))
            for name,test in tests:
                yield [arm,method,name,*scores(test,method)]


if __name__ == '__main__':
    rows = list(records())
    assert len({r['event'] for r in rows})==230
    data = list(summary(rows))
    with (HERE/'scores.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('arm method scope opportunities decided correct events nights equal_night_accuracy'.split())
        out.writerows(data)
