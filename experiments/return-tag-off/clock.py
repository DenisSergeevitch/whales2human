"""Supplement to the return correction. Reuse #270's clocks and exclusions."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
import csv
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from recheck import OFF, archive


def alternate(clock, source, end):
    # Same intake as target_clock.reannotate. Keep line numbers in the release.
    tags = clock['DAYS'][:-1]
    echo = defaultdict(list)
    groups = defaultdict(list)
    disputed, broken = set(), set()
    with source.open(newline='') as f:
        for j,r in enumerate(csv.DictReader(f),2):
            rec = r['REC']
            tag = rec[2:6]
            if tag[:3] not in {d[:3] for d in tags}:
                continue
            start = D(r['TsTo'])
            if end and tag=='106a' and start>=OFF:
                continue
            gaps = tuple(D(r.get(f'ICI{k}','0')) for k in range(1,int(D(r['nClicks']))))
            focal = D(r['Focal'])==1
            if any(x<=0 for x in gaps):
                broken.add(j)
                gaps = ()
            elif focal and gaps:
                pool = echo[tag[:3],len(gaps)]
                for view, other, sequence in pool:
                    if view!=tag and all(abs(a-b)<=clock['EPS'] for a,b in zip(gaps,sequence)):
                        disputed.update((j, other))
                pool.append((tag,j,gaps))
            if tag in tags:
                groups[rec].append(clock['Call'](j,focal,start,gaps))
    by_day = {d:[] for d in tags}
    for x in clock['events'](groups,disputed,views=(),broken=broken):
        by_day[x.rec[2:6]].append(x)
    print('Alternate annotation, complete training dates')
    clock['predict'](by_day,False)


def repeat(clock, folder, end):
    s19 = folder/'S19A/sw103a.csv'
    groups,bad = clock['read']([folder/'S01/sperm-whale-dialogues.csv',s19])
    if end:
        groups = {rec:[c for c in seq if rec[2:6]!='106a' or c.start<OFF]
                  for rec,seq in groups.items()}
        groups = {rec:seq for rec,seq in groups.items() if seq}
    print('Cut at 30625 s' if end else 'Published')
    days = {d:[] for d in clock['DAYS']}
    for x in clock['events'](groups,bad):
        days[x.rec[2:6]].append(x)
    may = ['140b','143a']
    days.update({d:[] for d in may})
    for x in clock['events'](clock['may'](folder/'S04'),set(),may):
        days[x.rec[2:6]].append(x)
    dev = [x for d in clock['DAYS'][:-1] for x in days[d]]
    clock['summarize'](days)
    clock['compare'](days,draws=9999)
    clock['compare'](days,block=5,draws=9999)
    for offset in [-clock['EPS'],clock['EPS']]:
        print('clock flips',offset,sum((x.lag<=x.span)!=(x.lag<=x.span+offset) for x in dev))
        clock['compare'](days,offset=offset)
    clock['predict'](days,False)
    clock['challenge'](days)
    clean = {d:[x for x in xs if not x.close] for d,xs in days.items()}
    print('Near-mark guard, including training')
    clock['summarize'](clean)
    clock['compare'](clean)
    clock['predict'](clean,False)
    print('Near-mark guard, May only')
    pred = clock['forecasts'](days)
    for d in may:
        points = [clock['loss'](x,pred[x],x.span<clock['HALF']) for x in clean[d] if x in pred]
        print(d, len(points), *map(mean,zip(*points)))
    alternate(clock,s19,end)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    args = p.parse_args()
    clock,_,_ = archive()
    for flag in (False,True):
        repeat(clock,args.folder,flag)
