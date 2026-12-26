"""A single registration from off-target point coincidences. Times in ms."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
from statistics import median

DIGEST = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
ORIGIN = 1449720
SHIFTS = (-60, -30, -10, 10, 30, 60)
OMIT = (((12000, 13000), (28700, 29600)), ((10500, 11600), (27200, 28200)))
S = 10**20  # integer ticks per millisecond


def streams(path):
    with Path(path).open('rb') as f:
        assert file_digest(f, 'sha256').hexdigest() == DIGEST
    times = [set(), set()]
    with Path(path).open('rb') as f:
        next(f)
        for line in f:
            if b'sw15_090' not in line:
                continue
            _, t, label, _ = line.split()
            tag = label.strip(b'"')
            if tag in (b'sw15_090a', b'sw15_090b'):
                side = int(tag.endswith(b'b'))
                time = F(t.decode())
                if not any(l <= time <= h for l, h in OMIT[side]):
                    tick = time*1000*S
                    assert tick.denominator == 1
                    times[side].add(int(tick))
    return [sorted(t) for t in times]


def best(left, right, origin):
    """Only candidates with at least one edge could reach the block gate."""
    buckets = defaultdict(list)
    for a in left:
        for b in right:
            delta = a-b-origin*S
            if abs(delta) > 503*S:
                continue
            low = max(-500, -(-delta//S)-3)
            high = min(500, delta//S+3)
            for k in range(low, high+1):
                buckets[k].append((a, b))
    chosen, score = [], (0, 0, 0)
    for k, pairs in buckets.items():
        ca, cb = [Counter(side) for side in zip(*pairs)]
        keep = [(a, b) for a, b in pairs if ca[a] == cb[b] == 1]
        key = (-len(keep), abs(k), k)
        if key < score:
            score, chosen = key, keep
    return chosen, origin+score[2]


def select(times, origin):
    groups = [defaultdict(list), defaultdict(list)]
    for side, seq in enumerate(times):
        for t in sorted(set(seq)):
            groups[side][(t+side*origin*S)//(30000*S)].append(t)
    common = sorted(set(groups[0]) & set(groups[1]))
    votes = []
    for i in common:
        a, b = groups[0][i], groups[1][i]
        if min(len(a), len(b)) < 12:
            continue
        chosen, _ = best(a, b, origin)
        n = len(chosen)
        if n >= 12 and 2*n >= max(len(a), len(b)):
            x = median(F(t, S) for _, t in chosen)
            y = median(F(s-t, S) for s, t in chosen)
            votes.append((x, y, n))
    return votes, len(common)


def estimate(votes):
    slopes = [(v-y)/(u-x) for (x, y, _), (u, v, _) in combinations(votes, 2)
              if abs(u-x) >= 3_600_000]
    if not slopes:
        return None
    m = median(slopes)
    b = median(y-m*x for x, y, _ in votes)
    return b, 1+m, len(slopes)


def calibrate(times):
    votes, common = select(times, ORIGIN)
    controls = [len(select(times, ORIGIN+1000*i)[0]) for i in SHIFTS]
    print('deduplicated outside exclusions', *map(len, times), 'common blocks', common)
    print('voting blocks', len(votes), 'edges', sum(n for x, y, n in votes),
          'displaced', *controls)
    fit = estimate(votes)
    deleted = []
    for i in range(len(votes)):
        other = estimate(votes[:i]+votes[i+1:])
        if other is not None:
            deleted.append(other[:2])
    rates = [(q-1)*10**6 for _, q in deleted]
    if rates:
        print('delete-one ppm', f'{float(min(rates)):.9f}', f'{float(max(rates)):.9f}')
    print('deletions without long pairs', len(votes)-len(rates))
    if fit is None or len(votes) < 4 or len(votes) <= max(controls):
        return None, [], []
    b, q, n = fit
    print('clock exact', b, q)
    print('long pairs', n, 'slope ppm', f'{float((q-1)*10**6):.9f}',
          'intercept ms', f'{float(b):.9f}')
    if abs(q-1)*10**6 > 50:
        return None, [], []
    return (b, q), deleted, votes
