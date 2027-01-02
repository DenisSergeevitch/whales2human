"""Reconcile window flags and count distinct isolated indices in clean spans."""
from collections import defaultdict
import csv
from pathlib import Path
import sys

parent = Path(__file__).resolve().parent.parent/'weaker-arrivals'
methods = ('base','recent','level')


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def union(starts):
    indices = {i for start in starts for i in range(start,start+6)}
    merged = []
    for s in sorted(starts):
        if not merged or s > merged[-1][1]:
            merged.append((s,s+6))
        else:
            merged[-1] = merged[-1][0], s+6
    assert len(indices) == sum(b-a for a,b in merged)
    return indices


def main(path):
    roster = read(parent/'held.csv')
    bounds = {}
    for pair in range(1,7):
        clips = [r for r in roster if int(r['pair'])==pair]
        for side, r in zip('AB',clips,strict=True):
            bounds[pair,side] = int(r['marks']), int(r['histories'])
    groups = defaultdict(lambda: defaultdict(set))
    for row in read(path):
        key = int(row['pair']), row['side']
        s = int(row['start'])
        assert 0<=s<=bounds[key][0]-6 and s not in groups[key]['eligible']
        groups[key]['eligible'].add(s)
        for method in methods:
            assert row[method] in ('0','1')
            if row[method]=='1':
                groups[key][method].add(s)
    assert groups.keys()==bounds.keys()
    for key,(_,n) in bounds.items():
        assert len(groups[key]['eligible'])==n
    summary = []
    for ref in read(parent/'held-results.csv'):
        p = int(ref['id'])
        clips = [groups[p,side] for side in 'AB']
        changes = [sum(len(c[m]) for c in clips) for m in ('eligible','base')]
        assert changes == [int(ref['histories']),int(ref['clean'])]
        for m,label in [('recent','recent_past'),('level','loud_past')]:
            changes += [sum(len(c[m]-c['base']) for c in clips),
                        sum(len(c['base']-c[m]) for c in clips)]
            assert changes[-2:]==[int(ref[label+'_'+k]) for k in ('restored','spoiled')]
        marks = {m:{(i,x) for i,c in enumerate(clips) for x in union(c[m])}
                 for m in ('eligible',*methods)}
        counts = [len(v) for v in marks.values()]
        for m in ('recent','level'):
            counts.extend([len(marks[m]-marks['base']),len(marks['base']-marks[m])])
        summary.append((p,changes+counts))
    assert sorted(p for p,_ in summary)==list(range(1,7))
    print('pair windows clean recent_restored recent_spoiled level_restored level_spoiled',
          'eligible_indices base recent level recent_added recent_lost level_added level_lost')
    for p,row in summary:
        print(p,*row)
    print('total',*map(sum,zip(*(row for p,row in summary))))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
