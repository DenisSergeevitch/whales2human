"""Within-event pulse trace agreement conditional on comparable partner means."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys

HERE = Path(__file__).resolve().parent
TABLE = HERE.parents[1]/'tools/coda-pairs.csv'
PINS = ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')


def read(path,pin):
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError('input digest mismatch')
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def pulse(row,n):
    try:
        values = [Decimal(row[f'IPI{i}']) for i in range(1,n+1)]
    except InvalidOperation:
        return ()
    if not all(v.is_finite() and v>Decimal('2.72') and v!=65535 for v in values):
        return ()
    return tuple(int((120*v).to_integral_value(rounding=ROUND_HALF_UP)) for v in values)


def links(path,counts=None):
    rows = dict(enumerate(read(path,PINS[0]),2))
    out = []
    for r in read(TABLE,PINS[1]):
        if r['table']!='S19A':
            continue
        a,b = r['tag'],r['other_tag']
        assert a[:-1]==b[:-1]
        stats = counts[a[:-1]] if counts is not None else Counter()
        stats['links'] += 1
        if int(r['part']) or r['click_twice']:
            continue
        stats['whole'] += 1
        i,j = int(r['line']),int(r['other_line'])
        u,v = rows[i],rows[j]
        assert (u['Tag'],v['Tag'])==(a,b)
        n = int(r['clicks'])
        if not (n==int(r['other_clicks'])==int(r['together'])==int(u['nClicks'])==int(v['nClicks'])):
            continue
        stats['aligned'] += 1
        if n<4:
            continue
        stats['length'] += 1
        x,y = pulse(u,n),pulse(v,n)
        if not x or not y:
            continue
        stats['eligible'] += 1
        out.append((a,b,i,j,x,y))
    return out


def distances(x,y):
    n = len(x)
    d = sum(x)-sum(y)
    def centered(z):
        return sum(abs(n*(u-v)-d) for u,v in zip(x,z))
    return centered(y),abs(d),sum(abs(u-v) for u,v in zip(x,y)),centered(reversed(y))


def comparisons(edges):
    groups = defaultdict(list)
    for a,b,i,j,x,y in edges:
        groups[a,b].append((i,j,x,y))
        groups[b,a].append((j,i,y,x))
    for (a,b),rows in sorted(groups.items()):
        for i,j,x,y in rows:
            options = [(k,l,z) for k,l,_,z in rows if not {i,j}&{k,l} and
                       len(y)==len(z) and abs(sum(y)-sum(z))<=12*len(y)]
            if options:
                yield a,b,i,j,x,y,options


def write(name,rows):
    with (HERE/name).open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(path):
    counts = defaultdict(Counter)
    edges = links(path,counts)
    strata = defaultdict(list)
    for a,b,i,j,x,y,choices in comparisons(edges):
        counts[a[:-1]]['queries'] += 1
        counts[a[:-1]]['comparisons'] += len(choices)
        target = distances(x,y)
        rivals = [distances(x,z) for _,_,z in choices]
        strata[a,b].append(tuple(mean(Fraction(1+(u[c]>v)-(u[c]<v),2)
                                             for u in rivals) for c,v in enumerate(target)))
    names = ['links','whole','aligned','length','eligible','queries','comparisons']
    write('support.csv',[dict(group=g,**{k:c[k] for k in names}) for g,c in sorted(counts.items())])
    assert sum(c['links'] for c in counts.values())==461
    out = []
    dates = sorted({a[:-1] for a,b in strata})
    for mode,group in [('all','')]+[(m,g) for g in dates for m in ['only','omit']]:
        selected = [d for d in dates if mode=='all' or (d==group)==(mode=='only')]
        row = dict(scope=mode,group=group,dates=len(selected))
        for c,name in enumerate(('centered','mean_gap','raw','reverse')):
            row[name] = float(mean(mean(mean(v[c] for v in trials)
                              for (a,b),trials in strata.items() if a[:-1]==d) for d in selected))
        out.append(row)
    write('scores.csv',out)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
