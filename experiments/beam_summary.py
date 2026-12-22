"""Count reused arrivals and compare the forecasts after assignment challenges."""
from ast import literal_eval
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np
from .beam_pace import aggregate


def compare(folder, label):
    valid, seen, first, native = {}, set(), defaultdict(dict), defaultdict(dict)
    counts, dates = Counter(), defaultdict(Counter)
    for line in (folder/(label+'-check.log')).read_text().splitlines():
        p = line.split()
        if p[0]=='wave':
            valid[p[1],p[2]] = int(p[3])
    pooled, warned, files = [], set(), set()
    for line in (folder/(label+'.log')).read_text().splitlines():
        p = line.split()
        if p[0]=='file':
            raw = literal_eval(line.split(' ',3)[-1])
            counts.update(raw)
            dates[p[1][10:18]].update(files=1, **raw)
        if p[0]!='trial' or p[2]!='1' or p[3]=='underway':
            continue
        name, tag, day = p[1], int(p[4]), p[1][10:18]
        a, b = p[10], p[14]
        forecasts = np.array(p[20:],float)
        actual = None
        if p[3]=='scored':
            actual = (int(p[15])-int(b))/96
            loss = abs(forecasts-actual)
            pooled.append(loss)
            files.add(name)
            dates[day]['kept'] += 1
            dates[day]['warn'] += tag
            if tag:
                warned.add((name,a))
                print('alert',name,a,b,valid[name,b],*loss[[0,2,3,7]].round(4))
            if valid[name,b]:
                native[day].setdefault(name,[]).append((1,tag,forecasts,actual))
        if (name,a) not in seen:
            first[day].setdefault(name,[]).append((1,tag,forecasts,actual))
            seen.add((name,a))
    print('files',len(files),'distinct triggers',len(warned),'total',len(pooled),counts)
    print('pooled',np.mean(pooled,axis=0).round(5))
    for day, c in sorted(dates.items()):
        print('coverage', day, *(c[k] for k in ('files','regular','scored','kept','warn')))
    for kind,group in [('first',first),('native',native)]:
        scored = [q for d in group.values() for f in d.values() for q in f if q[3] is not None]
        print(kind,len(scored),sum(q[1] for q in scored))
        aggregate(group,1)


if __name__ == '__main__':
    compare(Path(sys.argv[1]),sys.argv[2])
