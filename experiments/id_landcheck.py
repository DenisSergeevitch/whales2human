"""Recount attainable totals by order statistics, with unit-circle rotations."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import cmath
import csv
import gzip
import math
import sys


def unit(x):
    return cmath.rect(1, math.radians(float(x)))


def normalized(seq):
    z = sum(seq)
    assert abs(z) > 1e-12
    return z/abs(z)


def winners(rows, method):
    tracks = defaultdict(list)
    for r in rows:
        tracks[r['whale']].append(r)
    rotations = {k:normalized(unit(r['bearing_705'])/unit(r['bearing_384']) for r in group)
                 for k, group in tracks.items()}
    for k, group in tracks.items():
        for q in sorted(group, key=lambda x:x['t']):
            candidates = {}
            for r in sorted(rows, key=lambda x:abs(x['t']-q['t'])):
                if r['files']==q['files'] and abs(r['t']-q['t'])<=30:
                    candidates.setdefault(r['whale'],r)
            if len(candidates)<2:
                continue
            if method == 'angle':
                blocked = {f for r in rows if r['day']==q['day'] for f in r['files']}
                rotation = normalized(rotations[i] for i,v in tracks.items()
                                      if all(blocked.isdisjoint(r['files']) for r in v))
                expected = unit(q['bearing_384'])*rotation
                scores = {i:abs(math.degrees(cmath.phase(unit(r['bearing_705'])/expected)))
                          for i,r in candidates.items()}
            else:
                scores = {i:abs(math.log(float(r['distance_705'])/float(q['distance_384'])))
                          for i,r in candidates.items()}

            def nearest(s):
                best = min(s.values())
                indices = [i for i in s if s[i]-best <= 1e-10]
                if len(indices)!=1:
                    return math.inf, False
                return best, indices[0]==k

            d, right = nearest(scores)
            del scores[k]
            yield d, right, nearest(scores)[0]
            break


def check(rows, panel, method):
    cases = list(winners(rows,method))
    n = len(cases)
    right = sorted(d for d,ok,_ in cases if ok)
    sub = sorted(d for _,_,d in cases if math.isfinite(d))
    limit = n//10
    stop = sub[limit] if len(sub)>limit else math.inf
    best = bisect_left(right,stop)
    target = (n+1)//2
    needed = bisect_right(sub,right[target-1]) if len(right)>=target else 'impossible'
    print(panel,method,'queries',n,'unrestricted correct',len(right),
          'budget',limit,'max correct',best,'half target',target,'min false',needed)
    if method=='angle':
        issued = sum(d<=15 for d,_,_ in cases)
        hits = bisect_right(right,15)
        false = bisect_right(sub,15)
        print('15 degrees correct/wrong/held',hits,issued-hits,n-issued,
              'removed false/held',false,n-false)


if __name__=='__main__':
    source = Path(sys.argv[1])
    assert sha256(source.read_bytes()).hexdigest()=='c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee'
    with gzip.open(source,'rt',newline='') as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r['files'] = (r['recording_384'], r['recording_705'])
        r['t'] = Decimal(r['time'])
        r['day'] = datetime.fromtimestamp(int(r['t']),timezone.utc).date().isoformat()
    assert len({r['whale'] for r in rows})==len({(r['whale'],r['files']) for r in rows})==235
    for panel, pool in [('all',rows),('before',[r for r in rows if r['day']<'2019-11-05'])]:
        for method in ('angle','range'):
            check(pool,panel,method)
