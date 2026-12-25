"""Second calculation. Queue eligible pairs until a matching donor arrives."""
from collections import deque,defaultdict
from decimal import Decimal
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path
from statistics import median
from fractions import Fraction
import sys

path = Path(sys.argv[1])
with path.open('rb') as f:
    if file_digest(f,'sha256').hexdigest()!='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('Unexpected S429C')
streams = {k:set() for k in
           '16_126a 16_130a 16_131a 16_134a 16_134b 16_135a 16_136a '
           '17_180a 17_182a 17_182b 17_184a 17_186a 17_186b 17_188a 17_191a'.split()}
with path.open() as f:
    next(f)
    for s in f:
        _,elapsed,tag,_ = s.split()
        key = tag[3:-1]
        if key in streams and tag.startswith('"sw'):
            streams[key].add(round(Decimal(elapsed).scaleb(9)))


def classify(times,delay):
    a,b,c = times[-3:]
    expected = Fraction(median([y-x for x,y in pairwise(times[:-2])]))
    before = abs(c-b-expected)
    after = abs(c-a-expected)
    assert b-a==delay
    return before-after,-after/expected,-before/expected


for tag,values in sorted(streams.items()):
    t = sorted(values)
    waiting = defaultdict(deque)
    found = {}
    for k in range(4,len(t)-1):
        d = t[k+1]-t[k]
        previous = [t[j]-t[j-1] for j in range(k-3,k+1)]
        if not all(200_000_000<=x<=1_500_000_000 for x in previous):
            continue
        queue = waiting[int(median(previous)//50_000_000)]
        if d>=200_000_000:
            while queue and t[k]-t[queue[0]]>=60_000_000_000:
                i = queue.popleft()
                delay = t[i+1]-t[i]
                obs = t[i-4:i+3]
                copy = t[k-4:k+1]+[t[k]+delay,t[k+1]]
                a,b = classify(obs,delay),classify(copy,delay)
                votes = [int(x>y)+int(x>=y) for x,y in zip(b,a)]
                found[i] = k,delay,votes
        elif d>=2_000_000 and k+2<len(t):
            queue.append(k)
    seen = set()
    for i,(k,delay,votes) in sorted(found.items()):
        print('case','sw'+tag,i,k,int(k not in seen),int(delay<50_000_000),*votes)
        seen.add(k)
