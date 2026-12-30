"""T-4687. Recount the directional comparison, without external recordings."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
KINDS = ['original','later','earlier','plus','minus']
FIELDS = 'trials unmatched ambiguous core outside ahead behind neutral left right'.split()


def read(file):
    links = defaultdict(dict)
    with file.open(newline='') as f:
        for r in csv.DictReader(f):
            key = (int(r['echoes']),r['date'],r['file705'],r['file384'],int(r['minute']),
                   int(r['slot']),int(r['waveforms']))
            kind = r['kind']
            v = np.array([int(r[k]) for k in FIELDS])
            if (kind in links[key] or min(v)<0 or v[1:8].sum()!=v[0] or v[8:].sum()>v[5:8].sum()
                    or (kind not in KINDS and not kind.startswith('swap'))):
                raise ValueError((key,kind))
            links[key][kind] = v
    if [sum(key[0]==j for key in links) for j in (0,1)] != [223,166]:
        raise ValueError('Missing links')
    slots = defaultdict(set)
    for key in links:
        slots[key[:5]].add(key[5])
    for key,row in links.items():
        if set(row)!=set(KINDS)|{'swap'+str(j) for j in slots[key[:5]]-{key[5]}}:
            raise ValueError(('Check controls',key))
    return links


def net(v,axis=0):
    i = 5 if axis==0 else 8
    return (v[i]-v[i+1])/max(1,v[0])


def bydate(d):
    groups = defaultdict(list)
    for k,val in d.items():
        groups[k[1]].append(val)
    return {day:np.mean(groups[day],axis=0) for day in sorted(groups)}


def gain(v):
    return v[0]-max(0.,max(v[1:]))


def fmt(values):
    return ' '.join(f'{x:+.6f}' for x in values)


def trace(title,links,detail=False):
    print('\n'+title,len(links),'links')
    counts = np.array([[r[name] for name in KINDS] for r in links.values()])
    print('kind',*FIELDS)
    for name, row in zip(KINDS,counts.sum(axis=0)):
        print(name,*row)
    active = [k for k,x in links.items() if sum(x['original'][5:8])>0]
    print('links / dates with ring support',len(active),len({k[1] for k in active}))
    for axis in (1,0):
        values = {k:[net(v[i],axis) for i in KINDS] for k,v in links.items()}
        table = bydate(values)
        est = np.mean(list(table.values()),axis=0)
        print('perpendicular' if axis else 'along drift',fmt(est),'gain',fmt([gain(est)]))
    if not detail:
        return
    print('equal links before date weighting',fmt(np.mean(list(values.values()),axis=0)))
    margins = []
    for day,vals in table.items():
        left = gain(np.mean([x for d,x in table.items() if d!=day],axis=0))
        margins.append(left)
        chosen = [r['original'] for k,r in links.items() if k[1]==day]
        sums = np.sum(chosen,axis=0)
        print(day,'links, trials, ahead, behind',len(chosen),sums[0],sums[5],sums[6],
              'daily scores',fmt(vals),'gain without',fmt([left]))
    print('drop date range',fmt([min(margins),max(margins)]))
    pairs = sorted({k[2:4] for k in links})
    rest = []
    for pair in pairs:
        left = bydate({k:v for k,v in values.items() if k[2:4]!=pair})
        rest.append(gain(np.mean(list(left.values()),axis=0)))
    print('drop pair range',len(rest),fmt([min(rest),max(rest)]))
    m = np.stack(list(table.values()))
    draw = np.random.default_rng(467901).integers(len(m),size=(10000,len(m)))
    lo,hi = np.quantile([gain(row) for row in m[draw].mean(axis=1)],[.025,.975])
    print('date resampling range',fmt([lo,hi]))
    enough = len(links)>=50 and len(active)>=30 and len({k[1] for k in active})>=5
    held = gain(est)>=.02 and min(rest+margins)>0 and lo>0
    print('decision',('held' if held else 'failed') if enough else 'insufficient support')


def main(file):
    data = read(file)
    plain = {k:r for k,r in data.items() if not k[0]}
    trace('Primary',plain,True)
    first = {}
    for k in sorted(plain):
        first.setdefault(k[2:4], k[4])
    trace('First minute per file pair',{k:r for k,r in plain.items() if k[4]==first[k[2:4]]})
    trace('Excluding waveform pairs',{k:r for k,r in plain.items() if not k[6]})
    trace('Including echoes',{k:r for k,r in data.items() if k[0]})
    substitutes = {}
    n = 0
    for k,r in plain.items():
        wrong = [net(v) for s,v in r.items() if s.startswith('swap')]
        if wrong:
            n += len(wrong)
            substitutes[k] = [net(r['original']),mean(wrong)]
    dates = bydate(substitutes)
    print('crowded links / alternatives / dates',len(substitutes),n,len(dates),
          'own / substitute',fmt(np.mean(list(dates.values()),axis=0)))


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('csv',nargs='?',type=Path,default=HERE/'linked.csv')
    main(p.parse_args().csv)
