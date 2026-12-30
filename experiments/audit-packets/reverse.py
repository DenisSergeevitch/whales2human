"""Cross-check one-per-gap packet costs, directly allowing deletions and empty gaps."""
from fractions import Fraction as Q
import numpy as np


def reverse(block, bound, delay):
    """Build the repaired suffix. Keep the minimum switches at cost, length, ones."""
    n = len(block)
    assert 2*n < 248
    bound = min(bound, n)
    missing = n+1
    # Suffix status distinguishes no survivors, or the smallest surviving
    # original index there, capped just above all still outstanding indices.
    start = np.zeros((2, 1, 1, 1), dtype=np.uint8)
    states = {((1 << n)-1, missing): start}
    for size in range(n):
        later = {}
        # The longest nonempty suffix of size+1 listed rows holds 2*size+1 starts.
        shape = (2, min(bound, size+1)+1, 2*size+2, 2*size+2)

        def destination(pending, first):
            if first != missing:
                first = min(first, pending.bit_length())
            key = pending, first
            if key not in later:
                later[key] = np.full(shape, 250, dtype=np.uint8)
            return later[key]

        for (pool, first), raw in states.items():
            # Contribution at the join to this suffix, conditional on the bit prepended.
            left = np.minimum(raw[0], raw[1]+1)
            right = np.minimum(raw[1], raw[0]+1)
            free = (left, right)
            k, w = min(raw.shape[1], bound), raw.shape[-1]
            latest = pool.bit_length()-1
            rest = pool
            while rest:
                i = rest.bit_length()-1
                if i < latest and block.times[latest]-block.times[i] >= delay:
                    break
                after = pool ^ (1 << i)
                rest ^= (1 << i)
                deleted = destination(after, first)
                out = deleted[:, 1:k+1, :w, :w]
                np.minimum(out, raw[:, :k], out=out)

                saved = destination(after, min(first, i))
                if i < first:
                    x = block.word[i]
                    out = saved[x, :raw.shape[1], 1:w+1, x:w+x]
                    np.minimum(out, free[x], out=out)
                for x in (0, 1):
                    out = saved[x, 1:k+1, 1:w+1, x:w+x]
                    np.minimum(out, free[x][:k], out=out)
                    if first != missing:
                        for y in (0, 1):
                            v = x+y
                            out = saved[x, 1:k+1, 2:w+2, v:w+v]
                            score = free[y][:k] if x == y else free[y][:k]+1
                            np.minimum(out, score, out=out)
        states = later
    answer = {}
    for (_, _), table in states.items():
        for k, row in enumerate(np.minimum(table[0], table[1])):
            length, ones = np.where(row < 250)
            if not len(length):
                continue
            # Integer numerators by length, then minimize over lengths exactly.
            num = length*row[length, ones]-2*ones*(length-ones)
            best = np.full(row.shape[0], 10**9, dtype=np.int64)
            np.minimum.at(best, length, num)
            score = min(Q(int(best[v]), max(1, v)) for v in range(len(best)) if best[v] < 10**9)
            answer[k] = min(score, answer.get(k, score))
    return answer
