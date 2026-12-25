"""Catalogue ranking from timing precision, using decimal gaps."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal as D, ROUND_HALF_EVEN
from hashlib import sha256
from pathlib import Path

import numpy as np

PINS = {
    'S02': ('pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
    'S03': ('codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d')
}


def rows(root, collection):
    name,digest = PINS[collection]
    fn = root / collection / name
    if sha256(fn.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    count, keys, data = Counter(), set(), []
    with fn.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            count['rows'] += 1
            if collection=='S02':
                if len(r['date'])!=10 or r['date'][:4]!=r['year'] or int(r['year'])>=2023:
                    count['date'] += 1
                    continue
                day = date.fromisoformat(r['date'])
                k = day,r['grpvar'],r['coda_number']
                if r['loc']!='GAL':
                    count['other location'] += 1
                    continue
            else:
                day = datetime.strptime(r['date'],'%Y%m%d').date()
                if day.year!=2023:
                    count['date'] += 1
                    continue
                k = day,r['codanum']
            if k in keys:
                raise ValueError('duplicate key')
            keys.add(k)
            gaps = tuple(D(r[f'ICI{j}'] or 0) for j in (1,2,3))
            if int(r.get('nclicks',4))<4 or min(gaps)<D('.015'):
                count['opening'] += 1
                continue
            data.append((i,day.isoformat(),gaps))
    print(collection,dict(count),'eligible',len(data),'dates',len({d for _,d,_ in data}))
    return data


def grid(gaps, step):
    return sorted(abs(x-x.quantize(step,rounding=ROUND_HALF_EVEN)) for x in gaps)[1]


def cues(gaps):
    common = [x.quantize(D('.001'),rounding=ROUND_HALF_EVEN) for x in gaps]
    return (grid(gaps,D('.0001')),-sum(gaps),sum(gaps),grid(gaps,D('.001')),
            grid(gaps,D('.00001')),grid(common,D('.0001')))


def cells(rows, width):
    groups = defaultdict(list)
    for line,day,gaps in rows:
        k = tuple(int((x/width).to_integral_value(rounding=ROUND_HALF_EVEN)) for x in gaps)
        groups[k].append((line,day,cues(gaps)))
    return groups


def matched(older,recent,width):
    donors = cells(older,width)
    table = []
    covered = set()
    totals = Counter()
    for cell,queries in cells(recent,width).items():
        for i,d,b in queries:
            for j,f,a in donors.get(cell,()):
                scores = [(int(x<y) + int(x<=y))/2 for x,y in zip(a,b)]
                table.append((i,d,f,scores))
                covered.add(j)
                totals[scores[0]] += 1
    print('width',width,'pairs',len(table),'historical calls',len(covered),
          'raw wins ties losses',totals[1.],totals[.5],totals[0.])
    return table


def rates(table,writer,width,simulate):
    groups = defaultdict(list)
    for i,d,f,scores in table:
        groups[i,d,f].append(scores)
    days = sorted({d for i,d,f in groups})
    refs = sorted({f for i,d,f in groups})
    queries = sorted({(i,d) for i,d,f in groups})
    per = np.full((len(queries),len(refs),6),np.nan)
    for (i,d,f),v in groups.items():
        per[queries.index((i,d)),refs.index(f)] = np.mean(v,axis=0)
    by_query = np.nanmean(per,axis=1)
    pos = np.array([days.index(d) for i,d in queries])
    by_day = np.array([by_query[pos==j].mean(axis=0) for j in range(len(days))])
    avg = by_day.mean(axis=0)
    print('matched queries recent dates historical dates',len(queries),len(days),len(refs))
    print('rank accuracy .1ms slower faster 1ms .01ms common',avg)
    print('old dates',*refs)
    print('recent dates',*days)
    assert np.all(by_query[:,-1]==.5)
    if writer is not None:
        for (i,d),v in zip(queries,by_query):
            writer.writerow([width,i,d,*v])
    if not simulate:
        return
    omit = (by_day[:,0].sum()-by_day[:,0])/(len(days)-1)
    print('omission min max',omit.min(),omit.max())
    for j,d in enumerate(days):
        print('date',d,int(np.sum(pos==j)),by_day[j,0])
    rng = np.random.default_rng(626)
    def counts(n):
        return np.bincount(rng.integers(0,n,size=n),minlength=n)
    # Resample both date lists independently. Drop queries whose matched
    # donor dates are absent, then dates without a remaining query.
    present = np.isfinite(per[:,:,0]).astype(float)
    values = np.nan_to_num(per[:,:,0])
    membership = np.eye(len(days))[pos]
    draw = []
    for _ in range(100):
        a,b = map(np.array,zip(*[(counts(len(refs)),counts(len(days))) for _ in range(100)]))
        donor_count = a @ present.T
        with np.errstate(divide='ignore',invalid='ignore'):
            q = (a @ values.T) / donor_count
            daily = (np.nan_to_num(q) @ membership)/((donor_count>0) @ membership)
            batch = (np.nan_to_num(daily)*b).sum(axis=1)/(np.isfinite(daily)*b).sum(axis=1)
        draw.extend(batch)
    print('empty',np.isnan(draw).sum(),'bootstrap',np.nanquantile(draw,[.025,.975]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--details',type=Path)
    args = p.parse_args()
    np.set_printoptions(precision=10)
    old,new = (rows(args.root,s) for s in ('S02','S03'))
    f = args.details.open('w',newline='') if args.details else None
    try:
        w = csv.writer(f,delimiter='\t',lineterminator='\n') if f else None
        if w:
            w.writerow(['bin_s','line','day','grid','slow','fast','coarse','fine','equalized'])
        for width in (D('.020'),D('.010')):
            panel = matched(old,new,width)
            if panel:
                rates(panel,w,width,width==D('.020'))
    finally:
        if f:
            f.close()


if __name__=='__main__':
    main()
