"""Independent S01 offer lists and increasing four-click comparisons."""
from collections import defaultdict, Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
panel = runpy.run_path(str(HERE.parent/'coda-sequence-links/panel.py'))
LINES = {'sw119': ('4692.779','1870.173133','-1.181'),
         'sw090': ('5987.938','1449.802221','-5.789'),
         'sw091': ('8222.427','2011.473146','-6.208')}
WIDTHS = (10,50,100,250,500,1000)


def offers(path):
    lists = defaultdict(dict)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag = r['REC'].strip()[:6]
            if tag[:-1] not in LINES or tag[-1] not in 'ab':
                continue
            try:
                n = int(r['nClicks'])
                if n not in (4,5,6):
                    continue
                start = D(r['TsTo'])
                gaps = [D(r[f'ICI{k}']) for k in range(1,n)]
            except (ValueError,TypeError,InvalidOperation):
                continue
            if not start.is_finite() or not all(v.is_finite() and v>0 for v in gaps):
                continue
            if panel['parent'].touches(tag,start,start+sum(gaps)):
                continue
            if tag=='sw091a' and start>6432:
                start += D('11.23')
            t0,offset,ppm = map(D,LINES[tag[:-1]])
            if tag[-1]=='a':
                start -= offset+(start-t0)*ppm/D(1000000)
            marks = list(accumulate(gaps,initial=D(0)))
            lists[tag][i] = start, list(combinations(marks,4))
    return lists


def shape(a,b):
    for x,y in product(a,b):
        delta = [u-v for u,v in zip(x,y)]
        if max(delta)-min(delta)<=D('.001'):
            return True
    return False


def main(path):
    with redirect_stdout(None):
        rows,refs,_,_ = panel['rebuild'](path)
    lists = offers(path)
    assert all(i in lists[r.tag] for i,r in rows.items())
    counts = defaultdict(Counter)
    for pair in refs:
        for side in (0,1):
            q,truth = pair[side],pair[1-side]
            start,patterns = lists[rows[q].tag][q]
            date = panel['parent'].TAG_DATE[rows[q].tag]
            options = []
            for j,(other,p) in lists[rows[truth].tag].items():
                gap = abs(start-other)*1000
                if gap<=max(WIDTHS):
                    options.append((j,gap,shape(patterns,p)))
            for width in WIDTHS:
                timed = {j for j,gap,_ in options if gap<=width}
                four = {j for j,gap,ok in options if gap<=width and ok}
                for method,choices in [('time',timed),('four',four)]:
                    k = len(choices-{truth})
                    values = dict(n=1,inside=int(truth in choices),rivals=int(k>0),
                                  multiple=int(k>1),correct=int(choices=={truth}),
                                  other=int(len(choices)==1 and truth not in choices),
                                  abstain=int(len(choices)!=1),hidden=int(k==1))
                    for scope in (date,'all'):
                        for subset in ('all','rivals'):
                            counter = counts[width,scope,'AB'[side],subset,method]
                            if subset=='all' or timed-{truth}:
                                counter.update(values)
    with (HERE/'neargap.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['ms','date','query','subset','method',*values])
        for key,c in sorted(counts.items()):
            assert c['correct']+c['other']+c['abstain']==c['n']
            assert c['rivals']-c['multiple']==c['hidden']
            out.writerow([*key,*(c[k] for k in values)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
