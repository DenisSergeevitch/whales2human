"""Certify rejection by covering real directions, never sampling a grid."""
from math import isqrt

GRID = 1 << 22
AXES = range(3)


def norm2(p):
    return sum(x*x for x in p)


def slab(pivot, rays, rows, left, right):
    """Eliminate inverse range. Positions and distances are scaled by four."""
    x0 = rays[pivot]
    lines = [((0, 0, 0), -1, 0), ((0, 0, -1), -4*x0[2], 0)]
    zero = True
    for i, l, u in rows:
        if i == pivot:
            continue
        d = tuple(4*(a-b) for a, b in zip(rays[i], x0))
        length = norm2(d)
        a, b = max(0, 4*l-right), 4*u-left
        if b < a or a*a > length:
            return [(0, 0, 0, -1)]
        zero &= a*a <= length <= b*b
        # The first three entries of each row are directional coefficients.
        lines.append((tuple(2*v for v in d), a*a-length, -2*a))
        lines.append((tuple(-2*v for v in d), length-b*b, 2*b))
    if zero:
        return None
    planes = [n+(d,) for n, t, d in lines if t == 0]
    for n, t, d in lines:
        if t < 0:
            for m, r, h in lines:
                if r > 0:
                    planes.append(tuple(r*x-t*y for x, y in zip(n, m))+(r*d-t*h,))
    return [p for p in planes if sum(map(abs, p[:3])) > p[3]]


def possible(planes, lo, hi, depth):
    for _ in range(3):
        before = (lo[:], hi[:])
        for p in planes:
            free = p[3]*GRID
            for i in AXES:
                free -= p[i]*(lo[i] if p[i] >= 0 else hi[i])
            if free < 0:
                return False
            for i in AXES:
                if p[i] > 0:
                    hi[i] = min(hi[i], lo[i]-(-free//p[i]))
                elif p[i] < 0:
                    lo[i] = max(lo[i], hi[i]+(-free//-p[i]))
        least = [max(0, lo[i], -hi[i])**2 for i in AXES]
        room = GRID**2-sum(least)
        if room < 0 or sum(max(-lo[i], hi[i])**2 for i in AXES) < GRID**2:
            return False
        for i in AXES:
            r = room+least[i]
            limit = isqrt(r)
            limit += limit*limit < r
            lo[i] = max(lo[i], -limit)
            hi[i] = min(hi[i], limit)
        if before == (lo, hi):
            break
    i = max(AXES, key=lambda a: hi[a]-lo[a])
    if depth == 8 or hi[i]-lo[i] <= 1:
        return True
    left, right = hi[:], lo[:]
    left[i] = right[i] = (lo[i]+hi[i])//2
    return possible(planes, lo, left, depth+1) or possible(planes, right, hi, depth+1)


def direction(rays, group):
    rows = [r for pair in group for r in pair]
    end = min(u for _, _, u in rows)
    for pivot, start, _ in rows:
        if start > end:
            continue
        for k in range(4):
            lower = 4*start + k*(end-start)
            planes = slab(pivot, rays, rows, lower, lower+end-start)
            if planes is None or possible(planes, [-GRID]*3, [GRID]*3, 0):
                return True
    return False
