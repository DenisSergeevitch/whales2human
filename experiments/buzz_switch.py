"""Two marked slots and a third wearer. See buzz-switch-plan.md."""
import argparse
import csv
import hashlib
import math
import runpy
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import rdata

PIN = [
    ('S148M/Manuscript_mtab_etab.Rd',
     '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
    ('S160W/Supplementary_data.Rdata',
     'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')]
gulf = runpy.run_path(str(Path(__file__).with_name('gulf_ascent.py')))['gulf']


class Track(NamedTuple):
    time: np.ndarray  # tenths of seconds
    row: np.ndarray
    depth: np.ndarray
    mark: np.ndarray  # unavailable, including outside mask, is NaN


def norway(folder, newer):
    name, pin = PIN[newer]
    p = folder / name
    if hashlib.sha256(p.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    d = rdata.read_rda(p)
    m = d['mtab']
    if newer:
        m['base'] = d['fitBool_baseline']
        ids, names, clock, cue = m.ind, ('255b','255c','255d'), 'datetime','BUZZ_pres'
    else:
        m['base'] = m.Session == 'Baseline'
        ids, names, clock, cue = m.Tag_ID, ('199a','199b','199c'), 'Start_UTC','nBUZZ'
    # Inventory all tags, before the masks. Confirm contiguous minute grids.
    spans = {}
    for key in sorted(set(ids)):
        stamps = sorted(m.loc[ids == key,clock])
        if any(abs(y-x-60) > 1e-5 for x,y in zip(stamps,stamps[1:])):
            raise ValueError(key)
        spans[key] = stamps[0],stamps[-1]+60
    print('archive rows, tags',len(m),len(spans))
    for triple in combinations(spans,3):
        start = max(spans[k][0] for k in triple)
        end = min(spans[k][1] for k in triple)
        if start < end:
            print('shared coverage',*triple,'min',round((end-start)/60,2))
    out = {}
    for n in names:
        a = m[ids == ('sw19_' if newer else 'sw05_')+n].sort_values(clock)
        t, z, x = a[[clock,'depth_first',cue]].to_numpy(dtype=float,na_value=np.nan).T
        ticks = np.rint(t*10).astype(np.int64)
        if not len(t) or max(abs(t*10-ticks)) > 1e-4 or np.any(np.diff(ticks) != 600):
            raise ValueError(n)
        ok = a.base.to_numpy(bool,na_value=False) & np.isfinite(x)
        out[n] = Track(ticks, a.index.to_numpy(int), z, np.where(ok, x > 0, np.nan))
    return out


def panels(folder, strict=False, move=None, dx=0):
    p = folder / 'S174G/3041.pdf'
    return {r.tag:Track(r.time//100, r.source, r.depth, r.buzz)
            for r in gulf(p, threshold=36 if strict else 31, offset=dx*240/717)
            if move is None or r.tag == move}


class Trial(NamedTuple):
    b: str
    index: int
    row: int
    early: str
    early_row: int
    late: str
    late_row: int
    overlap: bool
    z: float
    rise: float
    y: int
    p: float

    def changed(self):
        return self.early != self.late


def trials(tags, plot):
    drops = Counter()
    rows = []
    for who, b in tags.items():
        others = [n for n in tags if n != who]
        # Last donor start whose entire 60 s bin ended by decision minus 60 s.
        ends = {n:np.searchsorted(tags[n].time, b.time-1200, side='right')-1
                for n in others}
        for i in range(len(b.time)):
            if i < 3 or not np.isfinite(b.mark[i]) or b.mark[i-3:i].sum() != 0:
                drops['B history or coverage'] += 1
                continue
            js = [ends[n][i] for n in others]
            if any(j < 1 or b.time[i]-tags[n].time[j] >= 1800 for n,j in zip(others,js)):
                drops['donor timing'] += 1
                continue
            flags = np.array([tags[n].mark[j-1:j+1] for n,j in zip(others,js)])
            if not np.isfinite(flags).all():
                drops['donor coverage'] += 1
                continue
            if not np.all(flags.sum(axis=0) == 1):
                drops['other history'] += 1
                continue
            h,k = flags.argmax(axis=0)
            a,c = others[h],others[k]
            u,v = js[h]-1,js[k]
            overlap = bool(tags[a].time[u]+600 > tags[c].time[v])
            z, rise = b.depth[i], b.depth[i-3]-b.depth[i]
            visible = math.isfinite(z+rise) and (plot or np.isfinite(b.depth[i-3:i+1]).all())
            p = .10 if z < 100 or rise >= 50 else .25
            if not visible or who == '255d':
                p = math.nan
            rows.append(Trial(who,i,b.row[i],a,tags[a].row[u],c,tags[c].row[v],
                              overlap,z,rise,int(b.mark[i]),p))
    return rows,drops


def distance(a,b):
    return abs(a.z-b.z)/100 + abs(a.rise-b.rise)/50 + abs(a.index-b.index)/30


def match(rows, same):
    for a in rows:
        if not a.changed() or not math.isfinite(a.p):
            continue
        choices = [b for b in rows if b.b == a.b and not b.changed() and
                   math.isfinite(b.p) and (not same or a.late == b.late)]
        if choices:
            yield a,min(choices,key=lambda b:(distance(a,b),b.index))


def score(rows, pairs):
    if not pairs:
        return 'no pairs'
    def loss(change, repeat):
        return mean(((x.p+change-x.y)**2+(y.p+repeat-y.y)**2)/2 for x,y in pairs)
    pools = defaultdict(list)
    index = {}
    for r in rows:
        index[r.b,r.row] = len(pools[r.b])
        pools[r.b].append(r.y)

    def shifted(r, j):
        pool = pools[r.b]
        return pool[(index[r.b,r.row]+j) % len(pool)]
    diffs = [sum(shifted(x,j)-shifted(y,j) for x,y in pairs)
             for j in range(max(map(len,pools.values())))]
    n = len(pairs)
    tail = sum(d >= diffs[0] for d in diffs)
    return (f'{sum(a.y for a,b in pairs)}/{n} vs {sum(b.y for a,b in pairs)}/{n}'
            f' unique={len({(b.b,b.row) for a,b in pairs})} contrast={diffs[0]/n:+.6f}'
            f' Brier={loss(0,0):.8f} change={loss(.1,0):.8f} repeat={loss(0,.1):.8f}'
            f' alignment={tail}/{len(diffs)}')


def report(group, tags, details, full=True):
    rows,drops = trials(tags,group.startswith('Gulf'))
    pairs = list(match(rows,False))
    print(group,score(rows,pairs))
    if not full:
        return
    print('excluded',dict(drops),'raw',len(rows),'overlap',sum(r.overlap for r in rows),
          'unpaired changes',sum(r.changed() for r in rows)-len(pairs))
    mates = {(a.b,a.row):b for a,b in pairs}
    for r in rows:
        other = mates.get((r.b,r.row))
        details.append((group,*r,other.row if other else '',distance(r,other) if other else ''))
    for who in tags:
        raw = [r for r in rows if r.b == who]
        print(who,'change, repeat',*[f'{sum(r.y for r in raw if r.changed()==c)}/'
              f'{sum(r.changed()==c for r in raw)}' for c in (True,False)])
        print('omit', who,score([r for r in rows if r.b != who],
                               [(a,b) for a,b in pairs if a.b != who]))
    ordered = [r for r in rows if not r.overlap]
    print('ordered',score(ordered,list(match(ordered,False))))
    print('same last source',score(rows,list(match(rows,True))))
    starts = {(r.b,r.index) for r in rows if r.changed()}
    print('post hoc change runs',sum((b,i-1) not in starts for b,i in starts))
    for state in (.10,.25,None):
        keep = [r for r in rows if r.p == state or (state is None and math.isnan(r.p))]
        print('post hoc',state,'change, repeat',*[f'{sum(r.y for r in keep if r.changed()==c)}/'
              f'{sum(r.changed()==c for r in keep)}' for c in (True,False)])
    if pairs:
        a,b = max(pairs,key=lambda pair:distance(*pair))
        print('largest distance',a.b,a.row,b.row,distance(a,b),'absolute gaps',
              abs(a.z-b.z),abs(a.rise-b.rise),abs(a.index-b.index))
    print('matched stratum counts',dict(Counter((a.p,b.p) for a,b in pairs)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--details',type=Path)
    args = parser.parse_args()
    details = []
    for i,g in enumerate(['199','255']):
        report(g,norway(args.data,i),details)
    base = panels(args.data)
    report('Gulf',base,details)
    report('Gulf strict',panels(args.data,strict=True),details,False)
    for name in base:
        for step in (-1,1):
            changed = base | panels(args.data,move=name,dx=step)
            report(f'Gulf {name} {step:+d}',changed,details,False)
    if args.details:
        with args.details.open('x',newline='') as f:
            writer = csv.writer(f,delimiter='\t',lineterminator='\n')
            writer.writerow(('group',*Trial._fields,'matched_repeat','distance'))
            writer.writerows(details)


if __name__ == '__main__':
    main()
