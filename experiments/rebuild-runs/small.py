"""Direct exhaustive check for joined pieces and protected gaps."""
from fractions import Fraction
from itertools import product
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("repair", Path(__file__).with_name("repair.py"))
r = module_from_spec(spec)
spec.loader.exec_module(r)


def allocation(need, left, cap):
    if not need:
        if not left:
            yield ()
        return
    lo = need[0]
    hi = 1 if cap and lo else left
    for x in range(lo, min(left, hi)+1):
        for rest in allocation(need[1:], left-x, cap):
            yield (x,)+rest


def direct(w, k, m, cap):
    best = None
    for lengths in allocation((0,)+k+(0,), m, cap):
        for extra in product((0, 1), repeat=m):
            x = []
            at = 0
            for i, size in enumerate(lengths):
                x.extend(extra[at:at+size])
                at += size
                if i < len(w):
                    x.append(w[i])
            b, n = sum(x), len(x)
            val = n*sum(a != b for a, b in zip(x, x[1:]))-2*b*(n-b)
            if best is None or val < best:
                best = val
    return Fraction(best, len(w)+m)


def check():
    count = 0
    for n in range(1, 6):
        for w in product((0, 1), repeat=n):
            for k in product((0, 1, 2), repeat=n-1):
                if sum(k) > 4:
                    continue
                pieces = [(None, [w[0]])]
                for i, gap in enumerate(k):
                    if gap:
                        pieces.append((gap, [w[i+1]]))
                    else:
                        pieces[-1][1].append(w[i+1])
                for cap in (True, False):
                    if cap and 2 in k:
                        continue
                    mode = 'single' if cap else 'actual'
                    stop, *params = list(r.summaries(pieces, 0, 4, mode))[-1]
                    assert stop == len(pieces)
                    bounds = r.choices(*params, 4, cap)
                    for m in range(sum(k), 5):
                        ans = direct(w, k, m, cap)
                        assert r.local_exact(params, m, cap) == ans, (w, k, m, cap)
                        assert 0 <= int(bounds[m])-r.TICK*ans < 1
                        count += 1
    print(count, 'joined subproblems verified exactly')


if __name__ == '__main__':
    check()
