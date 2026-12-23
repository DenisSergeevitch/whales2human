"""T-872. Recount six-mark windows and their exact conditional tail."""
import bisect
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, combinations, product
from math import comb, lcm, prod
from pathlib import Path

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def alternating(x):
    return len(x) == 6 and x[0] != x[1] and x[:4] == x[2:]


def windows(x):
    return sum(alternating(x[k:k+6]) for k in range(len(x)-5))


def compact(x):
    boundaries = [0] + [i for i in range(1, len(x)) if x[i] != x[i-1]] + [len(x)]
    return [x[j] for j in boundaries[:-1]], [b-a for a, b in zip(boundaries, boundaries[1:])]


def histogram(x):
    roles, lengths = compact(x)
    inside = roles[1:-1]
    remaining = Counter(inside)
    names = sorted(remaining)
    ones = Counter(r for r, n in zip(inside, lengths[1:-1]) if n == 1)
    total = prod(comb(remaining[r], ones[r]) for r in names)
    # State key: singleton quotas left, trailing singleton count, successes.
    states = Counter({(tuple(ones[r] for r in names), 0, 0): 1})
    for i, role in enumerate(inside, 1):
        remaining[role] -= 1
        j = names.index(role)
        valid = i >= 4 and alternating(roles[i-4:i+2])
        nxt = Counter()
        for (left, run, hits), w in states.items():
            if left[j] <= remaining[role]:
                nxt[left, 0, hits] += w
            if left[j]:
                dec = left[:j] + (left[j]-1,) + left[j+1:]
                nxt[dec, min(3, run+1), hits+int(valid and run == 3)] += w
        states = nxt
    out = Counter()
    for (left, _, hits), w in states.items():
        assert not any(left)
        out[hits] += w
    assert sum(out.values()) == total
    return out


def brute(x):
    r, n = compact(x)
    choices = []
    for role in sorted(set(r[1:-1])):
        ix = [j for j in range(1, len(r)-1) if r[j] == role]
        choices.append(combinations(ix, sum(n[j] == 1 for j in ix)))
    z = Counter()
    for choice in product(*choices):
        singletons = set().union(*choice)
        # Every non-singleton breaks a window, so two copies suffice.
        seq = [v for j, v in enumerate(r) for _ in range(1 if j in singletons else 2)]
        z[windows(seq)] += 1
    return z


def segments(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    # Tags chosen on counts only by the primary script.
    tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
    records = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["REC"][:6] in tags:
                records[row["REC"]].append((Fraction(row["TsTo"]), int(row["Whale"])))
    for rec, marks in records.items():
        t, x = zip(*sorted(marks))
        limits = [0] + [j for j in range(1, len(t)) if t[j]-t[j-1] > 8] + [len(t)]
        for i, j in zip(limits, limits[1:]):
            if j-i == len(set(t[i:j])) and j-i >= 6:
                yield rec[:6], x[i:j]


def combine(a, b, multiplier=1):
    out = Counter()
    for x, m in a.items():
        for y, n in b.items():
            out[x + multiplier*y] += m*n
    return out


def exact(path):
    null, observed, counts = {}, Counter(), Counter()
    for day, x in segments(path):
        n = windows(compact(x)[0])
        if n:
            counts[day] += n
            observed[day] += windows(x)
            null[day] = combine(null.get(day, {0: 1}), histogram(x))
    print("tag candidates observed expected min max")
    for day, p in sorted(null.items()):
        print(day, counts[day], observed[day], sum(k*v for k, v in p.items())/p.total(),
              min(p), max(p))
    scale = lcm(*counts.values())
    left, right = Counter({0: 1}), Counter({0: 1})
    for day in sorted(null, key=lambda d: len(null[d]), reverse=True):
        left = combine(left, null[day], scale//counts[day])
        if len(left) > len(right):
            left, right = right, left
    threshold = sum(observed[d]*(scale//counts[d]) for d in counts)
    keys = sorted(right)
    prefix = list(accumulate((right[k] for k in keys), initial=0))
    tail = sum(w*(prefix[-1]-prefix[bisect.bisect_left(keys, threshold-k)])
               for k, w in left.items())
    print("exact conditional upper tail", tail/(left.total()*right.total()))


if __name__ == "__main__":
    for x in product("AB", repeat=10):
        assert histogram(x) == brute(x)
    for x in ("ABABABCCABAABCABCBCBA", "AACACACABBBBBBCAACACA"):
        assert histogram(x) == brute(x)
    exact(Path(sys.argv[1]))
