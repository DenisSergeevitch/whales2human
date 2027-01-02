"""Frozen policy comparison from side-only predictions and four-channel outcomes."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = ['both','first','second','median','last','mirror','skip1','skip2']


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def load(folder):
    forecasts = read(HERE/'predictions.csv')
    outcomes = read(folder/'outcomes.csv')
    seen = set()
    merged = []
    for r,obs in zip(forecasts,outcomes,strict=True):
        key = tuple(r[c] for c in ('file_date','target','anchor'))
        if key in seen or key!=tuple(obs[c] for c in ('file_date','target','anchor')):
            raise ValueError('Unexpected or duplicate outcome')
        seen.add(key)
        event = int(obs['detected']) if obs['detected'] else None
        gap = event-int(r['anchor']) if event else None
        state = 'missing' if gap is None else 'early' if gap<5600 else 'valid'
        if obs['state']!=state or (gap is not None and not 2400<=gap<=19200):
            raise ValueError('Invalid outcome')
        merged.append(dict(r,observed=event if state=='valid' else None,coverage=state))
    return merged


def hit(row,method):
    return int(row['observed'] is not None and abs(int(row[method])-row['observed'])<=64)


def scores(rows,methods=METHODS):
    return np.asarray([[hit(r,s) for s in methods] for r in rows],float).reshape(len(rows),len(methods))


def means(rows,methods=METHODS):
    days = defaultdict(list)
    for r in rows:
        days[r['group']].append(r)
    return {d:scores(days[d],methods).mean(axis=0) for d in sorted(days)}


def gain(values):
    return values[...,0]-values[...,1:5].max(axis=-1)


def unique(rows):
    obs=set()
    ordered=sorted(rows,key=lambda r:(r['file_date'],r['target'],int(r['anchor'])))
    for r in ordered:
        if r['observed'] is None:
            yield r
            continue
        k=r['file_date'],r['target'],r['observed']
        if k not in obs:
            yield r
            obs.add(k)


def fmt(vals):
    return ' '.join(f'{v:.6f}' for v in vals)


def describe(label,rows,detail=False):
    if not rows:
        print(label, 'no support')
        return
    days=means(rows)
    table=np.stack(list(days.values()))
    total=scores(rows).sum(axis=0).astype(int)
    rate=table.mean(axis=0)
    print(label,'n',len(rows),'groups',len(days),'hits',*total)
    print('  equal groups',fmt(rate),'gain',f'{gain(rate):+.6f}')
    if detail:
        print('  day group, anchors, valid targets, counts by method')
        for date in days:
            same=[r for r in rows if r['group']==date]
            print(date,len(same),sum(r['observed'] is not None for r in same),
                  *scores(same).sum(axis=0).astype(int))
    return table


def primary(selected):
    table=describe('Primary',selected,True)
    if table is None:
        print('No primary coverage')
        return
    rate=table.mean(axis=0)
    single = 'first' if rate[1]>=rate[2] else 'second'
    count=Counter(r['coverage'] for r in selected)
    distinct=sum(r['observed'] is not None for r in unique(selected))
    print('target states',sorted(count.items()),'distinct valid marks',distinct)
    for method in METHODS[1:5]:
        wins=sum(hit(r,'both')>hit(r,method) for r in selected)
        losses=sum(hit(r,'both')<hit(r,method) for r in selected)
        print('both against',method,'wins losses ties',wins,losses,len(selected)-wins-losses)
    changed=[r for r in selected if hit(r,'both')!=hit(r,single)]
    groups=len({r['group'] for r in changed})
    print('difference from best single',single,len(changed),'on',groups,'groups')
    left=[gain(np.delete(table,i,axis=0).mean(axis=0)) for i in range(len(table))] if len(table)>1 else []
    print('gains in group omission order',fmt(left))
    draw=np.random.default_rng(468300).integers(len(table),size=(10000,len(table)))
    lo,hi=np.quantile(gain(table[draw].mean(axis=1)),[.025,.975],method='linear')
    print('date resampling',fmt([lo,hi]))
    support=len(selected)>=50 and len(table)>=5 and distinct>=30 and len(changed)>=10 and groups>=3
    passed=(gain(rate)>=.05 and left and min(left)>0 and lo>0 and rate[0]>rate[5])
    print('decision','inconclusive' if not support else 'passed' if passed else 'failed')


def report(rows):
    print('methods',*METHODS)
    selected=[r for r in rows if r['state']=='pair']
    assigned={r['group'] for r in selected}
    print('empty groups',sorted({r['date_group'] for r in read(HERE/'sections.csv')}-assigned))
    print('anchors and accepted pairs',len(rows),len(selected))
    primary(selected)
    print('Other counts, no new decision')
    fallback = [r if r['state']=='pair' else dict(r,last=r['median']) for r in rows]
    describe('All anchors, median outside cohort',fallback)
    in_file={r['file_date']:[int(s) for s in r['seconds_in_section'].split()]
             for r in read(HERE/'emissions.csv')}
    if set(in_file)!={s['file'][:10] for s in read(HERE/'sections.csv')}:
        raise ValueError('Check the transmission catalogue')
    clean=[r for r in selected if not in_file[r['file_date']]]
    marked=[r for r in selected if any(-5<=int(r['anchor'])/16000-s<26
            for s in in_file[r['file_date']])]
    describe('Excluding sections with transmissions',clean)
    describe('Around a marked transmission',marked)
    describe('Distinct target events plus misses',list(unique(selected)))
    first={}
    for r in sorted(selected,key=lambda t:int(t['anchor'])):
        first.setdefault((r['file_date'],r['target'],int(r['anchor'])//160000),r)
    describe('First per 10 s',list(first.values()))
    describe('Two offers',[r for r in selected if r['next1'] and r['next2']])
    for state in ['agree','conflict','first','second','neither']:
        describe(state,[r for r in selected if r['policy']==state])
    rivals=[r for r in selected if r['alternative']]
    if rivals:
        methods=['first','alternative','median']
        v=np.stack(list(means(rivals,methods).values()))
        print('rival support / groups / offers',len(rivals),len(v),sum(bool(r['rival_offer']) for r in rivals))
        print('first, alternate, local median hits',*scores(rivals,methods).sum(axis=0).astype(int))
        print('rival comparison, equal groups',fmt(v.mean(axis=0)))
    else:
        print('No competing-train support')
    for number,method in enumerate(['first','second'],1):
        key='next'+str(number)
        use=[r for r in selected if r[key] and r['observed'] is not None]
        print(method,'later witness mark',sum(int(r[key])>r['observed'] for r in use),'of',len(use))
    fused=[r for r in selected if r['observed'] is not None and r['policy'] in ('first','second','agree')]
    print('later mark in combined estimate',sum(max(int(r[c] or 0) for c in ('next1','next2'))>r['observed']
                                               for r in fused),'of',len(fused))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',type=Path,default=HERE)
    args=p.parse_args()
    for line in (HERE/'predictions.lock').read_text().splitlines():
        pin,name=line.split()
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=pin:
            raise ValueError('Check prediction version')
    report(load(args.folder))
