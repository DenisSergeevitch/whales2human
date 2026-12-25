"""Frozen check on May records and competing marks on prior dates."""
import sys
from pathlib import Path
from collections import defaultdict
from statistics import mean
import xlrd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dialogue import masked, openings, records


def may(root):
    views = defaultdict(list)
    for name in sorted(k for k in masked.PINS if k.startswith('S04/')):
        path = masked.checked(root, name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        calls = []
        for j in range(1, sheet.nrows):
            v = sheet.row_values(j)
            times = tuple(round(t*1e6) for t in v[4:4+int(v[0])])
            role = {1:1, 0:2}.get(v[1],0)
            calls.append(masked.Call(f'{path.stem}:{j+1}', role, times))
        if path.stem in ('sw140b_Coda_27','sw143a_Coda_8') or not all(c.good for c in calls):
            print('Excluded file', path.stem, len(calls))
            continue
        views[path.stem[:6]].extend((path.stem,c) for c in calls)
    masked.screen(views)
    blocks = defaultdict(list)
    for tag, seq in views.items():
        for rec, call in seq:
            blocks[tag[2:5],rec].append(call)
    return {k:sorted(v,key=lambda c:(c.start,c.key)) for k,v in sorted(blocks.items())}


def position(c):
    a,b,d = c.us[:3]
    return (b-a)/(d-a)


def summarize(blocks, focal, details=False):
    data = defaultdict(list)
    used = set()
    for day, rec, role, calls in openings(blocks):
        if focal and role != 1:
            continue
        ids = tuple(c.key for c in calls)
        clean = not any(c.start-10000 <= t <= c.us[2]+10000 for c in calls
                        for other in blocks[day,rec] if other != c for t in other.us)
        fresh = used.isdisjoint(ids)
        if fresh:
            used.update(ids)
        old, recent, cue, y = map(position, calls)
        mid = (old+recent)/2
        def select(v):
            return mid if abs(v-old)<abs(v-recent) else recent
        predictions = recent, mid, select(.5), select(cue)
        loss = [(v-y)**2 for v in predictions]
        data[day].append((clean,fresh,predictions[2]!=predictions[3],*loss))
        if details or ids[-1]=='S01:3203':
            print('case', *ids, 'clean',clean,'fresh',fresh,'errors',*loss)
    for day, group in data.items():
        for label, rows in [('all',group),('clean',[v for v in group if v[0]]),
                            ('fresh',[v for v in group if v[1]])]:
            if rows:
                print(day,label,len(rows),sum(r[2] for r in rows),
                      *[round(mean(col),9) for col in list(zip(*rows))[3:]])
            else:
                print(day,label,0)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for blocks in records(root):
        summarize(blocks,False)
    blocks = may(root)
    print('May focal')
    summarize(blocks,True,True)
    print('May pooled roles')
    summarize(blocks,False)
