"""Fixed reference times at other sites. No coda inventory, real caller or audio."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import file_digest
from pathlib import Path
import argparse
import csv
import gzip
import sys

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent/'whale-minutes'
sys.path.insert(0,str(HERE))
from direction import vectors, windows


def inputs(folder):
    selected = []
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name = line.split()
        pq = name.endswith('.parquet')
        path = (folder if pq else TABLES)/name
        with path.open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=digest:
                raise ValueError('Wrong release '+name)
        if pq:
            selected.append(path)
    if len(selected)!=10:
        raise ValueError('Check the ten deployments')
    return selected


def rows(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt') as f:
        return list(csv.DictReader(f))


def tracks(path,counts):
    station = path.stem
    days = {r['day'] for r in rows(TABLES/'days.csv') if
            r['recorder']==station and r['kind']=='sperm'}
    files = {}
    for r in rows(TABLES/'recordings'/(station+'.csv.gz')):
        name = r['recording']
        start = datetime.strptime(name,'%Y%m%dT%H%M%SZ')
        seconds = int(r['seconds'])
        counts['files']+=1
        if (start+timedelta(seconds=seconds-1)).date()!=start.date():
            counts['midnight']+=1
        elif station=='VAC2019-510' and '20191026'<=name[:8]<='20200714':
            counts['fault']+=1
        elif name[:8] not in days:
            counts['kind']+=1
        elif float(r['fit'] or 0)<70:
            counts['fit']+=1
        else:
            files[name]=seconds
    eligible=set()
    for r in rows(TABLES/'whales'/(station+'.csv.gz')):
        if r['recording'] in files:
            counts['labelled']+=1
            if int(r['steady'])>=60 and .5<=float(r['uneven'] or 0)<10:
                eligible.add((r['recording'],int(r['whale'])))
    counts['tracks']+=len(eligible)
    if not eligible:
        return
    with duckdb.connect(config={'threads':1}) as db:
        raw=db.execute("""
             SELECT recording,whale, second::DOUBLE AS t,
                    bearing::DOUBLE AS b, height::DOUBLE AS h
             FROM read_parquet(?)
             WHERE whale>=0 AND NOT echo AND khz < 4.6::FLOAT
               AND recording IN (SELECT unnest(?))
             ORDER BY recording,whale,second
        """,[str(path),sorted({key[0] for key in eligible})]).fetchnumpy()
    ids,labels=raw['recording'],raw['whale']
    ends=np.r_[0,1+np.flatnonzero((ids[1:]!=ids[:-1])|(labels[1:]!=labels[:-1])),len(ids)]
    for lo,hi in zip(ends[:-1],ends[1:]):
        if hi<=lo:
            continue
        name,key=ids[lo],int(labels[lo])
        if (name,key) in eligible:
            counts['with_marks']+=1
            yield name,key,files[name],raw['t'][lo:hi],vectors(raw['b'][lo:hi],raw['h'][lo:hi])


def observations(path,c):
    for name,key,seconds,t,u in tracks(path,c):
        for a in range(90,seconds-29,30):
            c['grid']+=1
            if t[0]>=a or t[-1]<a-15:
                continue
            w=next(windows(t,u,a),None)
            if w is None:
                continue
            record=dict(station=path.stem,file=name,track=key,a=a,m=w.m)
            fixed=w.gap('fixed')
            if fixed is not None:
                record['last_before_gap']=fixed
            record.update(fixed=int(fixed is not None),same=int(w.gap('all') is not None),
                          moving=int(w.gap('moving') is not None),regular=int(w.continuous()))
            yield record


def counts(group):
    return np.array([len(group),sum(r['fixed'] for r in group),sum(r['same'] for r in group),
                     sum(r['moving'] for r in group),
                     sum(r['fixed'] and not r['same'] for r in group),
                     sum(r['same'] and not r['fixed'] for r in group),
                     sum(r['fixed'] and not r['moving'] for r in group),
                     sum(r['moving'] and not r['fixed'] for r in group),
                     sum(r['regular'] for r in group),
                     sum(r['regular'] and r['fixed'] for r in group)],dtype=int)


def report(records,by_site):
    total=counts(records)
    dates={r['file'][:8] for r in records}
    files={(r['station'],r['file']) for r in records}
    tracks={(r['station'],r['file'],r['track']) for r in records}
    print('eligible tracks',len(tracks),'files',len(files),'dates',len(dates))
    if dates:
        print('first and last day',min(dates),max(dates))
        print('dates with removal',len({r['file'][:8] for r in records if r['fixed'] and not r['same']}))
    print('deployment n fixed all moving cleared_all new_all cleared_moving new_moving regular regular_fixed')
    for name,group in by_site.items():
        print(name,*counts(group))
    print('total',*total)
    if not len(records):
        return
    weeks=defaultdict(list)
    for r in records:
        day=date.fromisoformat(r['file'][:8])
        weeks[day-timedelta(days=day.weekday())].append(r)
    data=np.stack([counts(weeks[w])[:3] for w in sorted(weeks)])
    rng=np.random.default_rng(319827)
    sample=data[rng.integers(len(data), size=(3999,len(data)))].sum(axis=1)
    lo,hi=np.percentile(100*(sample[:,1]-sample[:,2])/sample[:,0],[2.5,97.5])
    def excess(x):
        return 100*(x[1]-x[2])/x[0] if x[0] else np.nan
    print('weeks',len(data),'fixed minus all (percentage points)',f'{excess(total):.6f}',f'{lo:.6f}',f'{hi:.6f}')
    print('drop deployments in order',*(f'{excess(total-counts(group)):.6f}' for group in by_site.values()))
    for label,passed in [('regular and flagged',lambda x:x['regular'] and x['fixed']),
                         ('flag removed by all',lambda x:x['fixed'] and not x['same']),
                         ('flag introduced by motion',lambda x:x['moving'] and not x['fixed'])]:
        r=next((z for z in records if passed(z)),None)
        if r:
            print(label,r['station'],r['file'],r['track'],r['a'],f"{r['m']:.6f}",
                  r['fixed'],r['same'],r['moving'],r['regular'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--rows',type=Path)
    args=p.parse_args()
    by_site={}
    records=[]
    total=Counter()
    for path in inputs(args.folder):
        c=Counter()
        group=list(observations(path,c))
        by_site[path.stem]=group
        records.extend(group)
        total.update(c)
        print('screen',path.stem,'tracks',c['tracks'],'grid',c['grid'],'eligible',len(group),flush=True)
    print('screens',sorted(total.items()))
    report(records,by_site)
    if args.rows:
        with args.rows.open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames='station file track a m last_before_gap fixed same moving regular'.split())
            writer.writeheader()
            writer.writerows(records)


if __name__=='__main__':
    main()
