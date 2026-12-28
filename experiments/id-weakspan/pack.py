"""Exact packing on original mark indices. No input windows are exported."""
from bisect import bisect_right
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
METHODS = ('base', 'recent', 'level')


def maximum(indices):
    starts = sorted(indices)
    dp = [0]
    greedy = next_free = 0
    for i, s in enumerate(starts):
        eligible = bisect_right(starts, s-6, 0, i)
        dp.append(max(dp[-1], 1+dp[eligible]))
        if s >= next_free:
            greedy += 1
            next_free = s+6
    assert greedy == dp[-1]
    return dp[-1]


def main(path):
    clips = defaultdict(dict)
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            clip = clips[int(r['pair']), r['side']]
            s = int(r['start'])
            assert s >= 0 and s not in clip
            assert all(r[m] in ('0','1') for m in METHODS)
            clip[s] = {m for m in METHODS if int(r[m])}
    assert len(clips)==12 and sum(map(len,clips.values()))==749
    parent = HERE.parent/'weaker-arrivals'
    with (parent/'held-results.csv').open(newline='') as f:
        reference = {int(r['id']):r for r in csv.DictReader(f)}
    scores = defaultdict(list)
    print('pair method A B sum min')
    for pair,r in sorted(reference.items()):
        both = [clips[pair,side] for side in 'AB']
        assert all(both) and sum(map(len,both))==int(r['histories'])
        expected = [int(r['clean'])]
        for label in ('recent_past','loud_past'):
            expected.append(expected[0]+int(r[label+'_restored'])-int(r[label+'_spoiled']))
        assert expected==[sum(m in obs for clip in both for obs in clip.values()) for m in METHODS]
        for m in ('capacity',*METHODS):
            z = [maximum(s for s,obs in clip.items() if m=='capacity' or m in obs) for clip in both]
            print(pair,m,*z,sum(z),min(z))
            scores[m].append(sum(z))
            scores[m+'_min'].append(min(z))
    print('method total both_nonempty sum_min')
    for m in ('capacity',*METHODS):
        print(m,sum(scores[m]),sum(v>0 for v in scores[m+'_min']),sum(scores[m+'_min']))
    for m in ('base','level'):
        delta = [a-b for a,b in zip(scores['recent'],scores[m],strict=True)]
        gain = mean(Fraction(d,c) for d,c in zip(delta,scores['capacity'],strict=True))
        print('recent minus',m,'by pair',*delta,'mean percentage points',f'{100*float(gain):+.6f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
