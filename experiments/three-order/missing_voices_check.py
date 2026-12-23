"""Direct independent six-row scan and dynamic program for lost adjacency."""
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import csv
import sys


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def repeats(q):
    found = set()
    for j in range(len(q)-5):
        h = q[j:j+6]
        w = [x[2] for x in h]
        if len(set(w))!=3 or w[:3]!=w[3:]:
            continue
        if h[-1][0]-h[0][0]>10 or len({x[3] for x in h})>1 or min(x[4] for x in h)<4:
            continue
        if len({x[0] for x in h})!=6:
            continue
        if j>0 and q[j-1][0]==h[0][0] or j+6<len(q) and q[j+6][0]==h[-1][0]:
            continue
        found.add(tuple(x[1] for x in h))
    return found


def needed(group):
    # Every solution must cover the first remaining interval somewhere.
    @lru_cache(None)
    def cost(intervals):
        if not intervals:
            return 0
        return 1+min(cost(tuple(s for s in intervals if p not in s)) for p in intervals[0])
    return cost(tuple(sorted(group)))


def check(folder,out):
    data = read(folder/'dswp-2014-2016-retagged-maor-2025.csv')
    tags = defaultdict(list)
    for i,r in enumerate(data,2):
        tags[r['Tag']].append((Decimal(r['TsTo']),i,r['Whale'],r['REC'],int(r['nClicks'])))
    for rows in tags.values():
        rows.sort()
    deletions = read(out/'deletions.csv')
    expected = {t:repeats(q) for t,q in tags.items()}
    for row in deletions:
        tag = row['tag']
        i = int(row['removed'])
        # Removing a start can only alter windows that cross or touch it.
        q = tags[tag]
        k = next(j for j,x in enumerate(q) if x[1]==i)
        small = q[max(0,k-8):k+9]
        dropped = [x for x in small if x[1]!=i]
        gained = repeats(dropped)-repeats(small)
        lost = repeats(small)-repeats(dropped)
        assert len(lost)==int(row['lost']) and len(gained)==int(row['created'])
        assert gained=={tuple(map(int,s.split())) for s in row['created_lines'].split(';') if s}
    assert len(deletions)==2462
    for row in read(out/'minimum.csv'):
        sets = []
        for six in expected[row['tag']]:
            t = [Decimal(data[line-2]['TsTo']) for line in six]
            p = [b-a for a,b in zip(t,t[3:])]
            if row['type']=='close' and (max(p)-min(p))*30>sum(p):
                continue
            sets.append(six if row['change']=='relabel' else six[:-1])
        assert len(sets)==int(row['windows']) and needed(sets)==int(row['minimum'])
    for row in read(out/'cuts.csv'):
        lo = 585 if row['tag']=='sw061b' else 1349
        probe = []
        for i in range(lo,lo+int(row['run_length'])):
            probe.append(data[i-2]['Whale'])
            if str(i) in row['after_lines'].split():
                probe.append('?')
        count = sum('?' not in x and x[:3]==x[3:] and len(set(x))==3
                    for j in range(len(probe)-5) for x in [probe[j:j+6]])
        assert count==int(row['surviving'])
    print('All individual losses, gains, minimum interventions and placements agreed.')


if __name__=='__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
