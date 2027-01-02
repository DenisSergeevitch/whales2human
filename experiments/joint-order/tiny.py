"""Direct edits on small blocks, with no pruning by label or order."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np

from roster import Block
from repair import packed, turns, witness, additions

LIMIT = 4


@lru_cache(maxsize=None)
def inserted(word, cap):
    """Enumerate every internal slot content up to four insertions."""
    n = len(word)
    best = [None]*(LIMIT+1)
    if n == 0:
        best[0] = Q(0)
        return best

    def append(i, bits, m):
        if i == n:
            a = sum(bits)
            gain = Q(2*a*(len(bits)-a), len(bits))-turns(bits)
            if best[m] is None or gain > best[m]:
                best[m] = gain
            return
        for k in range(min(cap, LIMIT-m)+1):
            for new in product((0, 1), repeat=k):
                append(i+1, bits+new+(word[i],), m+k)

    append(1, word[:1], 0)
    return best


def brute(p, delta, cap):
    """All partial permutations, even those changing within-role order."""
    n, t = len(p), p.times
    scores = [[None]*(LIMIT+1) for _ in range(n+1)]
    costs = {}
    for size in range(n+1):
        possible = set()
        for order in permutations(range(n), size):
            if p.fixed and order and (order[0] != min(order) or order[-1] != max(order)):
                continue
            if all(t[i]-delta < t[j] for pos, i in enumerate(order) for j in order[pos+1:]):
                possible.add(tuple(p.word[i] for i in order))
        for corrected in product((0, 1), repeat=size):
            costs[corrected] = n-size+min(sum(a != b for a, b in zip(old, corrected))
                                         for old in possible)
    for word, e in costs.items():
        for m, score in enumerate(inserted(word, cap)):
            if score is not None and (scores[e][m] is None or score > scores[e][m]):
                scores[e][m] = score
    return scores


def test(fixed=False):
    groups, cells, attained = 0, 0, 0
    for n in range(1, 6):
        for x in product((0, 1), repeat=n):
            # Include exact forbidden ties and unequal distances.
            p = Block(0, tuple(map(Q, (0, 1, 2, 4, 7)[:n])), x, fixed=fixed)
            for d in (Q(0), Q(1), Q(3, 2), Q(4), Q(8)):
                for cap in (1, 3, LIMIT):
                    groups += 1
                    direct = brute(p, d, cap)
                    a = packed(p, d, n, cap, LIMIT, trim=False)
                    best = np.maximum.accumulate(a, axis=0)
                    for m in range(LIMIT+1):
                        valid = []
                        for e in range(n+1):
                            cells += 1
                            if direct[e][m] is not None:
                                valid.append(direct[e][m])
                            if m >= a.shape[1]:
                                assert not valid
                                continue
                            v = int(best[min(e, n//2), m])
                            assert v == max(valid)*(n+m)
                            if e <= n//2 and a[e, m] == v:
                                witness(p, d, e, m, cap, v)
                                attained += 1
    print('Direct partial permutations, flips and inserted words', groups,
          'cells', cells, 'strict reconstructions', attained)


def long_test():
    """Compare the quadratic shortcut to an enumeration of minority counts."""
    checked = 0
    for n in (3, 8, 21, 59, 116):
        for b in sorted({0, 1, n//4, n//2}):
            for s in range(min(2*b, n-1)+1):
                for h in range(3):
                    if (s+h) % 2:
                        continue
                    if s == 0 and (b or h):
                        continue
                    if s == 1 and h != 1:
                        continue
                    p, q = b-(s+h)//2, n-b-(s+2-h)//2
                    if min(p, q) < 0:
                        continue
                    for cap in (1, 2, 3, 10, 600):
                        size = min((n-1)*cap, 600)
                        v = additions(n, [(0, b, h, s, 0)], cap, size)[0]
                        for m in sorted({0, 1, size//3, size//2, size-1, size}):
                            total = n+m
                            outcomes = []
                            for j in range(m+1):
                                spill = max(0, j-cap*(p+s), m-j-cap*(q+s))
                                turns_min = s+2*((spill+cap-1)//cap)
                                outcomes.append(2*(b+j)*(total-b-j)-total*turns_min)
                            assert v[m] == max(outcomes)
                            checked += 1
    print('Longer slot comparisons', checked)


if __name__ == '__main__':
    test()
    long_test()
