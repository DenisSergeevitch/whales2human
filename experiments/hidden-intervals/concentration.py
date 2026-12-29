"""Independent lower certificate, ignoring every duration and room limit."""

from fractions import Fraction as Q
from itertools import pairwise
from math import ceil
import numpy as np


DEN = 10**9
INF = 10**15


def classes(word, mandatory, whole, K):
    """Minimum switch penalties and outer bounds on the added ones.

    Each entry gives extra switches, required zeros, required ones,
    and optional upper bounds on added zeros and ones.
    """
    holds = [[], []]
    for (a, b), h in zip(pairwise(word), mandatory, strict=True):
        if a == b and h:
            holds[a].append(h)
    h0, h1 = map(sum, holds)
    if min(word) != max(word):
        yield 0, h0, h1, None, None
        for bit in (0, 1):
            saved = 0
            for j, h in enumerate(sorted(holds[bit], reverse=True), 1):
                saved += h
                yield 2*j, h0-saved*(bit == 0), h1-saved*bit, None, None
    else:
        b = word[0]
        yield 0, h0, h1, 0 if b else None, None if b else 0
        cap = K if whole else None
        yield 1, h0, h1, cap if b else None, None if b else cap
        # A payment of at least two can release one compulsory gap.
        # With no such gap it still relaxes the outer cap.
        saved = 0
        for j, h in enumerate(sorted(holds[b] or [0], reverse=True), 1):
            saved += h
            yield 2*j, h0-saved*(b == 0), h1-saved*b, None, None


def bound(word, mandatory, whole, K, m):
    """Lower bound for each total m. Round down, including negative values."""
    n = len(word)+m
    a = sum(word)
    s = sum(x != y for x, y in pairwise(word))
    best = np.full(m.shape, INF, dtype=np.int64)
    for charge, z, o, cap_z, cap_o in classes(word, mandatory, whole, K):
        lo = o if cap_z is None else np.maximum(o, m-cap_z)
        hi = m-z if cap_o is None else np.minimum(m-z, cap_o)
        b = np.maximum(a+lo, np.minimum(a+hi, n//2))
        num = 2*b*(n-b)
        best = np.minimum(best, (s+charge)*DEN-(num*DEN+n-1)//n)
    return best


def certify(runs, budget, K):
    """Append one permanent run at a time. Include entirely hidden groups."""
    result = np.array([0] + [min(0, (1-Q(2*(m//2)*(m-m//2), m))*DEN//1)
                             for m in range(1, budget+1)], dtype=np.int64)
    for run in runs:
        n = len(run.rows)
        marks = [r.t for r in run.rows]
        cuts = [0]+[j for j in range(1, n) if marks[j]-marks[j-1] > 10]+[n]
        prefixes = [result]
        for j, stop in enumerate(cuts[1:], 1):
            current = np.full(budget+1, INF, dtype=np.int64)
            for i in range(j-1, -1, -1):
                start = cuts[i]
                word = [r.role for r in run.rows[start:stop]]
                need = [ceil((y-x)/10)-1 for x, y in pairwise(marks[start:stop])]
                minimum = sum(need)
                if minimum > budget:
                    break
                m = np.arange(minimum, budget+1, dtype=np.int64)
                low = bound(word, need, start == 0 and stop == n, K, m)
                # Combine with the prefix independently of the finite solver.
                for k, v in enumerate(low, minimum):
                    np.minimum(current[k:], prefixes[i][:budget+1-k]+v, out=current[k:])
            prefixes.append(current)
        result = prefixes[-1]
    return int(result[-1])


def concentrations(selected, runs):
    extents = {(p.rows[0].line, p.rows[-1].line) for p in runs}
    lengths = []
    for g, added, score in selected:
        if (g.rows[0].line, g.rows[-1].line) not in extents:
            continue
        if len(set(g.roles)) != 1:
            continue
        x = []
        for i, sub in enumerate(added):
            x.extend(sub)
            if i < len(g.rows):
                x.append(g.rows[i].role)
        if sum(a != b for a, b in pairwise(x)) == 1:
            lengths.append(x.count(1-g.rows[0].role))
    return max(lengths, default=0)
