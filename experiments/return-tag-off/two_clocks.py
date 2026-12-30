"""Sensitivity of #4686 to the two clocks for the later parts of S19A line 3228."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from fractions import Fraction as F
from io import StringIO
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from annotation import AMENDED, alternative, flags, read
from recheck import archive, audit

REC = 'sw106a002_9999'
PARTS = {3134:3960, 3135:3961}


def gather(data, folder, clock, bouts, transfer):
    with redirect_stdout(StringIO()):
        src, groups, _, labels, train, test, _, late, _ = audit(data, clock, bouts, transfer)
        _, bad = clock['read']([src])
    original = read(src, clock['HASHES'][0])
    amended = {k:read(folder/(k+'.csv'), AMENDED[k]) for k in ('aligned','split')}
    by_rec = {k:[x for x in v if x.row not in late] for k,v in groups.items()}
    by_rec = {k:v for k,v in by_rec.items() if v}
    for i,j in PARTS.items():
        one = original[i]
        for table in amended.values():
            two = table[j]
            if (one['REC']!=REC or two['REC']!=REC or one['Whale']!=two['Whale']
                    or D(two['Focal'])!=0 or D(one['nClicks'])!=D(two['nClicks'])
                    or any(abs(D(one[f'ICI{k}'])-D(two[f'ICI{k}']))>clock['EPS']
                           for k in range(1,int(D(one['nClicks']))))):
                raise ValueError(('Part mismatch', i, j))
        if D(one['TsTo'])!=D(amended['aligned'][j]['TsTo']):
            raise ValueError('S01 start')
    return by_rec, bad, labels, [x for x in train if not late.intersection(x.rows)], test, amended


def match(train, calls, table, clock):
    groups, _ = alternative(table, True, clock)
    used = set()
    matches = 0
    same = 0
    for x in train:
        links = [y for y in groups[x.day] if all(abs(D(table[j]['TsTo'])-calls[i].start)
                 <= clock['EPS'] for i,j in zip(x.rows,y.rows,strict=True))]
        if len(links)==1 and links[0].rows not in used:
            used.add(links[0].rows)
            matches+=1
            same+=flags(links[0])==(*x.cell, x.tempo, x.early)
    print('S01 / S19A / unique onset links / same four flags',len(train),
          sum(map(len,groups.values())),matches,same)


def rebuild(groups, bad, clock, transfer):
    calls = {x.row:x for part in groups.values() for x in part}
    trials = list(clock['events'](groups,bad,views=()))
    train = []
    for x in trials:
        if x.lag<=1:
            continue
        b,a,t = (calls[i] for i in x.rows)
        age = a.start-b.start
        lead = age-sum(b.gaps[:4]) if len(b.gaps)>=4 else None
        train.append(transfer['Case'](x.rec,x.rows,x.cell,x.lag,x.span,age,lead,x.close))
    return trials,train,calls


def evaluate(trials, train, labels, test, bouts, transfer):
    cases = bouts['fit'](trials)
    if len(cases)!=len(train):
        raise ValueError('Two training counts differ')
    print('eligible, at A5, 500 ms, both',len(trials),sum(x.lag<=x.span for x in trials),
          sum(x.lag<=D('.5') for x in trials),sum(x.lag<=min(D('.5'),x.span) for x in trials))
    print('group n early movable informative history adjusted gain shuffle tail decimal minimum')
    for k,lab,rot in [('REC',{},False),('Bout',labels,False),('rotation',labels,True)]:
        bouts['report'](k,cases,lab,rotate=rot)
    by_day = defaultdict(list)
    for r in cases:
        by_day[r.rec[2:6]].append(r.gain)
    gains = {d:mean(v) for d,v in by_day.items()}
    ps = {}
    for cell in product((False,True),repeat=2):
        values = [x.early for x in train if x.cell==cell]
        ps[cell] = F(1+sum(values),2+len(values))
    threshold = median(x.age-x.lead for x in train if x.lead is not None)
    print('p00 p01 p10 p11 and elapsed cutoff', *ps.values(), threshold)
    print('test n, tempo wins, H / tempo / progress / down / elapsed, progress minus tempo')
    for part in [test,[x for x in test if x.tempo!=x.progress]]:
        by_day = defaultdict(list)
        wins = 0
        for x in part:
            p = ps[x.cell]
            losses = transfer['losses']
            h,a,b = losses(x,p)
            wins+=a<b
            by_day[x.day].append((h,a,b,losses(x,p,False)[1],losses(x,p,x.age>threshold)[1]))
        columns = transfer['columns']
        errors = columns([columns(v) for v in by_day.values()])
        print(len(part),wins,transfer['fmt'](errors),errors[2]-errors[1])
    return gains


def breakpoints(rows, starts, clock, bad):
    """Partition [0,1] at every possible switch. Zero is the S19A gap clock."""
    roots = {F(0), F(1)}
    def line(x):
        t = F(starts.get(x.row,x.start))
        return t, F(x.start)-t
    for x,y in combinations(rows,2):
        a,b = line(x)
        c,d = line(y)
        if b==d:
            continue
        # Time order, B-A age, history, A5 and B5, early and scored returns.
        cuts = {0,1,2,3,8,F(1,2),F(sum(x.gaps[:4])),F(sum(y.gaps[:4]))}
        edges = cuts | {-t for t in cuts}
        for m,n in product(accumulate(map(F,x.gaps),initial=F(0)),
                           accumulate(map(F,y.gaps),initial=F(0))):
            for eps in (-F(clock['EPS']),F(clock['EPS'])):
                edges.add(n-m+eps)
        roots.update(t for z in edges if 0<=(t:=(z-a+c)/(b-d))<=1)

    def state(t):
        calls = {x.row:x._replace(start=line(x)[0]+line(x)[1]*t,
                                   gaps=tuple(map(F,x.gaps))) for x in rows}
        def key(x):
            b,a,_ = (calls[i] for i in x.rows)
            progress = len(b.gaps)>=4 and a.start-b.start>sum(b.gaps[:4])
            return (x.rows,x.later,x.lag>1,x.lag<=x.span,x.lag<=F(1,2),
                    flags(x),progress,x.close)
        return [key(x) for x in clock['events']({REC:list(calls.values())},bad,views=())]

    points = sorted(roots)
    probes = sorted(roots | {(x+y)/2 for x,y in pairwise(points)})
    table = [state(t) for t in probes]
    columns = ('rows','later','scored','A5','half','flags','progress','close')
    if any(len(t)!=len(table[0]) for t in table):
        raise ValueError('Eligibility changes')
    print('clock fraction from split to aligned, breakpoints and probes',len(roots),len(probes))
    for versions in zip(*table,strict=True):
        for name,seq in zip(columns,zip(*versions),strict=True):
            if len(set(seq))>1:
                print('varying',versions[0][0],name,sorted(set(seq)))
                if name=='close':
                    # A closed set is the union of closed 2 ms neighbourhoods.
                    mask = [False, *seq, False]
                    for j,t in enumerate(probes,1):
                        if mask[j] and not mask[j-1]:
                            start=t
                        if mask[j] and not mask[j+1]:
                            print(' close',start,t)
    x = next(x for x in rows if x.row==3134)
    y = next(x for x in rows if x.row==3136)
    cut = (F(y.start)-3-line(x)[0])/line(x)[1]
    print('first early at',cut,'=',float(cut))


def main(data, folder):
    clock, bouts, transfer = archive()
    groups, bad, labels, base, test, tables = gather(data,folder,clock,bouts,transfer)
    baseline = {x.rows:x._replace(rec=x.rec.split('/')[0]) for x in base}
    starts = {i:D(tables['split'][j]['TsTo']) for i,j in PARTS.items()}
    ref = None
    for name in ('aligned','split','omit'):
        sample = dict(groups)
        if name=='split':
            sample[REC] = [x._replace(start=starts.get(x.row,x.start)) for x in groups[REC]]
        trials, train, calls = rebuild(sample,bad,clock,transfer)
        if name=='omit':
            trials = [x for x in trials if not PARTS.keys() & set(x.rows)]
            train = [x for x in train if not PARTS.keys() & set(x.rows)]
        changes = [x for x in train if baseline.get(x.rows)!=x]
        print(name,'missing', sorted(baseline.keys()-{x.rows for x in train}),
              'new or different',[x.rows for x in changes])
        if name=='aligned' and (len(train)!=len(base) or changes):
            raise ValueError('Reconstruction changed original')
        if name!='omit':
            match(train,calls,tables[name],clock)
            for x in train:
                if PARTS.keys() & set(x.rows):
                    print(x.rows,'age / span / lead / lag / early / near',
                          x.age,x.span,x.lead,x.lag,x.early,x.close)
        gain = evaluate(trials,train,labels,test,bouts,transfer)
        if ref is None:
            ref = gain
        else:
            delta = {k:(gain[k]-ref[k])/len(ref) for k in ref}
            print('gain change vs S01, from 106a / all other dates',delta['106a'],
                  sum(delta.values())-delta['106a'])
    breakpoints(groups[REC],starts,clock,bad)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('amendments',type=Path)
    args=p.parse_args()
    main(args.data,args.amendments)
