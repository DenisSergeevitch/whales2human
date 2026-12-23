"""Audit missing and differently marked starts. Does apparent adjacency survive?"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import argparse
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from coordination import DEV, US, read_views, windows, matrices, fmt
from coordination import book, write


def hits(rows):
    if len(rows)<6:
        return set()
    ok, repeat, close = windows(*matrices(rows))
    return {tuple(x.line for x in rows[i:i+6]) for i in np.flatnonzero(repeat[0])}


def overlaps(rows,i):
    a = rows[i]
    return int(any(b.line!=a.line and a.time<b.time+round(b.dur*US)
                   and b.time<a.time+round(a.dur*US) for b in rows))


def minimum(starts,length):
    # For equal-length intervals, taking the earliest right end is optimal.
    chosen = []
    for i in sorted(starts):
        if not chosen or chosen[-1]<i:
            chosen.append(i+length-1)
    return chosen


def longest(q,starts):
    best = []
    for i in starts:
        j = i
        while j+1 in starts:
            j += 1
        if j+6-i>len(best):
            best = q[i:j+6]
    return best


def archive(folder):
    views = defaultdict(list)
    for r in book(folder/'Results.xlsx','allcodas'):
        if r['Tag'] in DEV and r['TsTo'] is not None:
            views[r['Tag']].append((round(float(r['TsTo'])*US),int(r['Whale']),
                                   int(r['nClicks']),r['REC'],r['codaNUM2018']))
    return views


def versions(rows, pool):
    additions = [line for t,w,n,rec,line in pool if rows[0].time<t<rows[-1].time
                 and min(abs(x.time-t) for x in rows)>2000]
    matches = [[v for v in pool if abs(v[0]-x.time)<=2000] for x in rows]
    exact = all(len(m)==1 and m[0][1:3]==(x.role,x.n) for x,m in zip(rows,matches))
    same_rec = exact and len({m[0][3] for m in matches})==1
    return (fmt(sorted(additions)),int(exact),int(same_rec))


def adjacent(q,i):
    # Re-evaluate the whole view, including ties on either boundary.
    new = q[:i]+q[i+1:]
    return hits(new)


def other_views(rows, views):
    # Local onset alignment from the earlier five non-wearer triples.
    offsets = {'sw078a':2466886600,'sw078b':1242615700,'sw078c':0}
    left = rows[0].time-offsets['sw078a']
    right = rows[-1].time-offsets['sw078a']
    for tag in ('sw078b','sw078c'):
        hits = []
        starts = []
        candidates = []
        for y in views[tag]:
            t = y.time-offsets[tag]
            if left-200000 <= t <= right+200000:
                candidates.append(y.line)
            nearest = [x for x in rows if abs(x.time-t-offsets['sw078a'])<=200000]
            if not nearest and left+200000 < t < right-200000:
                starts.append(y.line)
            for x in nearest:
                if x.n==y.n and len(x.gaps)==len(y.gaps)==x.n-1 and all(
                        abs(a-b)<=.002000001 for a,b in zip(x.gaps,y.gaps)):
                    hits.append((x.line,y.line))
        order = len(hits)==6 and [a for a,b in hits]==[x.line for x in rows]
        order &= len({b for a,b in hits})==6
        yield (tag,fmt(candidates),fmt(starts),fmt(f'{x}/{y}' for x,y in hits),int(order))


def main(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    data = dict(read_views(folder))
    allcodas = archive(folder)
    deletion,windows_out,cross,margins,placement = [],[],[],[],[]
    for tag in DEV:
        q = data['S19A'][tag]
        s01 = [(x.time,x.role,x.n,x.rec,x.line) for x in data['S01'][tag]]
        original = hits(q)
        _,b,c = windows(*matrices(q))
        seq = list(np.flatnonzero(b[0]))
        for i in seq:
            rows = q[i:i+6]
            line = fmt(x.line for x in rows)
            windows_out.append((tag,line,int(c[0,i]),*versions(rows,s01),*versions(rows,allcodas[tag])))
            if tag=='sw078a':
                for record in other_views(rows,data['S01']):
                    cross.append((line,*record))
        for kind,flags in [('all',b),('close',c)]:
            indices = list(np.flatnonzero(flags[0]))
            for width in (5,6):
                places = minimum(indices,width)
                assert all(any(i<=p<i+width for p in places) for i in indices)
                margins.append((tag,kind,len(indices),'gap_after' if width==5 else 'relabel',
                                len(places),fmt(q[j].line for j in places)))
        for i,x in enumerate(q):
            new = adjacent(q,i)
            lost,added = original-new,new-original
            assert len(lost)==sum(x.line in a for a in original)
            deletion.append((tag,x.line,x.role,x.n,overlaps(q,i),len(original),len(lost),
                             len(added),len(new),';'.join(fmt(z) for z in sorted(added))))
        run = longest(q,seq)
        if run:
            active = [r for r in original if set(r)<={x.line for x in run}]
            for count in range(3):
                for cuts in combinations(range(len(run)-1),count):
                    remaining = sum(all(run[j].line not in r[:-1] for j in cuts) for r in active)
                    placement.append((tag,len(run),count,fmt(run[j].line for j in cuts),remaining))
            print(tag,'run',len(run),'starts',fmt(x.line for x in run))
        by_tag = [r for r in deletion if r[0]==tag]
        print(tag,'marks, repeats, deletions creating, gaining, losing',
              len(q), len(original),sum(r[7]>0 for r in by_tag),
              sum(r[8]>r[5] for r in by_tag),sum(r[8]<r[5] for r in by_tag))
    print('versions windows',len(windows_out),'S01/S82R without extra, aligned, in one REC',
          [tuple(sum(int(not r[j]) if i==0 else r[j+i] for r in windows_out)
                 for i in range(3)) for j in (3,6)])
    for flag in (0,1):
        pool = [r for r in deletion if r[4]==flag]
        print('overlap',flag,'starts, creating, new, destroyed',len(pool),
              sum(r[7]>0 for r in pool),sum(r[7] for r in pool),sum(r[6] for r in pool))
    print('placements, any intact',Counter((r[0],r[2],r[4]>0) for r in placement))
    write(out,'versions.csv','tag lines close S01_extra S01_match S01_single_REC S82R_extra '
          'S82R_match S82R_single_REC',windows_out)
    write(out,'other-tags.csv','S19A_lines other S01_candidates S01_interior_extra S19A_S01_matches '
          'all_six_in_order',cross)
    write(out,'minimum.csv','tag type windows change minimum example_lines',margins)
    write(out,'cuts.csv','tag run_length hidden after_lines surviving',placement)
    write(out,'deletions.csv','tag removed role n overlap initial lost created final created_lines',deletion)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    a = p.parse_args()
    main(a.inputs,a.output)
