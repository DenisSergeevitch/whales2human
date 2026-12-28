"""Frozen visibility and ordering rules on close-only receiver windows."""
from collections import Counter
import csv
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
history = runpy.run_path(str(HERE/'history.py'))
main = history['main']


def panels():
    known = list(main['records']())
    assert len({r['event'] for r in known})==230
    blocks = {r['minute']//600 for r in known}
    nights = {r['night'] for r in known}
    pool = list(main['records'](detail=True,close_only=True))
    assert not {r['event'] for r in pool}.intersection(r['event'] for r in known)
    for r in pool:
        if r['n']==1:
            r.update(past=history['choose'](r,-1),future=history['choose'](r,1))
    return {'all':pool,'new_block':[r for r in pool if r['minute']//600 not in blocks],
            'new_night':[r for r in pool if r['night'] not in nights]}


def summarize(data):
    for name,pool in data.items():
        singleton = [r for r in pool if r['n']==1]
        print(name,len({r['event'] for r in pool}),Counter(r['n'] for r in pool))
        nights = sorted({r['night'] for r in pool})
        for method in ('past','future','common'):
            sets = [('all',singleton)]
            for d in nights:
                sets.extend([(d,[r for r in singleton if r['night']==d]),
                             ('omit_'+d,[r for r in singleton if r['night']!=d])])
            for scope,rows in sets:
                if method=='common':
                    keep = [r for r in rows if r['past'] is not None and r['future'] is not None]
                    predictors = ['past','future','remote','level']
                else:
                    keep = [r for r in rows if r[method] is not None]
                    predictors = [method,'remote','level']
                for pred in predictors:
                    yield [name,method,scope,pred,len(rows),*main['scores'](keep,pred)[1:]]


if __name__ == '__main__':
    data = panels()
    with (HERE/'transfer.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('panel selection scope method singleton decided correct events nights equal_night_accuracy'.split())
        out.writerows(summarize(data))
