"""Adapt #3435 at 040a3c04. Repeat the 11 single-block omissions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
from statistics import median

DIGEST = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
ORIGIN = 1449720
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


def deletions(path):
    from sample import CLOCK
    votes, common = select(streams(path), ORIGIN)
    assert len(votes) == 11 and estimate(votes)[:2] == CLOCK[1]
    for j in range(len(votes)):
        b, q, n = estimate(votes[:j]+votes[j+1:])
        assert abs(q-1)*10**6 <= 50
        yield CLOCK[0], (b, q)
