"""First crossing after two returns. See first-down-plan.md."""
import argparse
import csv
import hashlib
import math
import runpy
from collections import Counter
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import rdata

TRAIN = {'199': ('199a', '199b', '199c'), '182': ('182a', '182b'), '186': ('186a', '186b')}
TEST = {'241': ('241a', '241b'), '244': ('244a', '245a'),
        '255': ('255b', '255c'), '259': ('259a', '259b')}
STOP = {'182': '2017-07-01T22:18', '186': '2017-07-06T04:12'}
PINS = [('S148M/Manuscript_mtab_etab.Rd',
         '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
        ('S160W/Supplementary_data.Rdata',
         'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')]


class Series(NamedTuple):
    ticks: np.ndarray  # tenths of seconds
    rows: np.ndarray
    z: np.ndarray
    x: np.ndarray


def load(root):
    # Same sources and restrictions as #553. Leave missing marks missing.
    for new, (name, pin) in enumerate(PINS):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        data = rdata.read_rda(path)
        m = data['mtab']
        if new:
            m['keep'] = data['fitBool_baseline']
            col,time,marks = 'ind','datetime','BUZZ_pres'
        else:
            m['keep'] = m.Session == 'Baseline'
            col,time,marks = 'Tag_ID','Start_UTC','nBUZZ'
        for group, ids in (TEST if new else TRAIN).items():
            tracks = {}
            for who in ids:
                prefix = 'sw19_' if new else ('sw05_' if group == '199' else 'sw17_')
                s = m[m[col] == prefix+who].sort_values(time)
                t,z,x = s[[time,'depth_first',marks]].to_numpy(dtype=float,na_value=np.nan).T
                keep = s.keep.to_numpy(bool,na_value=False)
                if group in STOP:
                    limit = datetime.fromisoformat(STOP[group]).replace(tzinfo=UTC)
                    keep &= t + 60 <= limit.timestamp()
                ticks = np.rint(t*10).astype(np.int64)
                if not len(t) or np.any(np.diff(ticks) != 600) or max(abs(t*10-ticks)) > .0001:
                    raise ValueError(who)
                tracks[who] = Series(ticks,s.index.to_numpy(int),np.where(keep,z,np.nan),
                                     np.where(np.isfinite(x),x > 0,np.nan))
            yield group,tracks
    read = runpy.run_path(str(Path(__file__).with_name('gulf_ascent.py')))['gulf']
    yield 'Gulf',{r.tag:Series(r.time//100,r.source,r.depth,r.buzz)
                  for r in read(root / 'S174G/3041.pdf')}


def ascents(s,limit):
    last = None
    deep = False
    for i,z in enumerate(s.z):
        if not math.isfinite(z):
            last,deep = None,False
        elif z <= limit:
            if deep and last is not None:
                yield i,last+1
            last,deep = i,False
        elif z >= 100:
            deep = True


def freeze(tracks, limit, counts):
    # Each newly arrived whale meets an already shallow partner, or both arrive now.
    starts = {n:dict(ascents(t,limit)) for n,t in tracks.items()}
    events = sorted((tracks[n].ticks[i],n,i) for n in starts for i in starts[n])
    active,used = {},set()
    for t,n,i in events:
        active[n] = i
        for a,b in combinations(sorted(active),2):
            if n not in (a,b):
                continue
            pair = (a,b)
            keys = [(who,active[who]) for who in pair]
            values = []
            for who,j in keys:
                s = tracks[who]
                k = int(np.searchsorted(s.ticks,t,side='right'))-1
                if t-s.ticks[k] >= 600 or not (s.z[j:k+1] <= limit).all():
                    break
                start = starts[who][j]
                # The j-2 bin ends 60 s before j. Never extend into an earlier dive.
                marks = s.x[max(start,j-16):j-1]
                u = (t-s.ticks[j])/3000 - (j-start)/40 + s.z[k]/10
                values.append((s.rows[j],t-s.ticks[k],u,marks))
            if len(values) != 2:
                continue
            if used.intersection(keys):
                counts['reused'] += 1
                continue
            used.update(keys)
            if any(not len(v[3]) or not np.isfinite(v[3]).all() for v in values):
                counts['history'] += 1
                continue
            x,y = values
            yield dict(t=int(t),age=max(x[1],y[1])/10,a=a,b=b,arow=x[0],brow=y[0],
                       ua=x[2],ub=y[2],ma=int(sum(x[3])),mb=int(sum(y[3])))


def hit(s,t):
    for i in range(int(np.searchsorted(s.ticks,t,side='right')),len(s.z)):
        if s.ticks[i] > t+9000 or not math.isfinite(s.z[i]):
            break
        if s.z[i] >= 30:
            return int(s.ticks[i]-t)
    return None


def prob(u):
    return 1/(1+math.exp(-u))


def resolve(r,tracks):
    t = r['t']
    z = r['ua']-r['ub']
    delta = (r['mb']-r['ma'])/10
    r.update(p=prob(z),q=prob(z+delta),rev=prob(z-delta))
    a,b = (hit(tracks[r[k]],t) for k in ('a','b'))
    r.update(a_hit_s=None if a is None else a/10,b_hit_s=None if b is None else b/10,y=None)
    if a is None or b is None:
        return 'incomplete'
    if min(a,b) < 600:
        return 'possibly underway'
    if abs(a-b) < 600:
        return 'overlap'
    r['y'] = int(a < b)
    return 'ordered'


def losses(rows):
    def loss(field):
        return mean((r[field]-r['y'])**2 for r in rows)
    n = len(rows)
    rotated = mean((prob(r['ua']-r['ub']+(other['mb']-other['ma'])/10)-r['y'])**2
                   for i,r in enumerate(rows) for j,other in enumerate(rows) if n == 1 or i != j)
    return loss('p'),loss('q'),loss('rev'),rotated


def show(name,rows):
    if not rows:
        print(name,0)
        return
    a,b,c,d = losses(rows)
    print(name,len(rows),'motion, update, reverse, rotated, gain',
          *(f'{v:.9f}' for v in (a,b,c,d,a-b)))
    if len(rows)>1:
        for i,r in enumerate(rows):
            x,y,*_ = losses(rows[:i]+rows[i+1:])
            print(' omit',r['a'],r['arow'],r['b'],r['brow'],f'{x-y:+.9f}')


def sensitivity(rows):
    # Follow-up on the predeclared scores. Do not fill in a missing observation.
    scored = [r for r in rows if r['status'] == 'ordered']
    ambiguous = [r for r in rows if r['status'] == 'overlap']
    def gain(r,y):
        return (r['p']-y)**2 - (r['q']-y)**2
    if ambiguous:
        fixed = sum(gain(r,r['y']) for r in scored)
        options = [[gain(r,y) for y in (0,1)] for r in ambiguous]
        n = len(scored)+len(ambiguous)
        print('including ambiguous',n,'gain bounds',*[
            (fixed+sum(map(which,options)))/n for which in (min,max)])
    if scored:
        print('changed choice',sum((r['p'] >= .5) != (r['q'] >= .5) for r in scored))
        pairs = sorted({(r['a'],r['b']) for r in scored})
        if len(pairs) > 1:
            # Extra check. Primary rotations pool all dyads of a deployment.
            separate = [[r for r in scored if (r['a'],r['b']) == pair] for pair in pairs]
            print('rotate inside dyads',sum(len(s)*losses(s)[3] for s in separate)/len(scored))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--details',type=Path)
    args = parser.parse_args()
    groups = dict(load(args.data))
    details = []
    for limit in (10,5,20):
        other = []
        for group,tracks in groups.items():
            counts = Counter()
            rows = list(freeze(tracks,limit,counts))
            for r in rows:
                r.update(group=group,limit=limit,status=resolve(r,tracks))
                counts[r['status']] += 1
            details.extend(rows)
            scored = [r for r in rows if r['y'] is not None]
            print(group,limit,dict(counts))
            show(group,scored)
            sensitivity(rows)
            show('age<=30s',[r for r in scored if r['age'] <= 30])
            if scored and group not in ('241','Gulf'):
                x,y,*_ = losses(scored)
                other.append(x-y)
        if other:
            print(limit,'other Norway groups',len(other),'mean gain',f'{mean(other):+.9f}')
    if args.details:
        with args.details.open('x',newline='') as f:
            w = csv.DictWriter(f,fieldnames=list(details[0]),delimiter='\t',lineterminator='\n')
            w.writeheader()
            w.writerows(details)


if __name__ == '__main__':
    main()
