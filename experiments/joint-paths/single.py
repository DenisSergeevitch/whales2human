"""Standalone recheck of #3345 M1 for both masks, including isolated pools."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint import samples, S, E, V, validate

# Omitted zero-based positions from an optimal sorted assignment.
SKIPS = {
    '2092_full': ([1, 25, 30, 43, 57, 79, 82, 84, 85, 88, 90, 172],[14, 25, 30, 43, 44, 57, 81, 83, 85, 86, 88, 91, 173]),
    '2092_isolated': ([1, 25, 30, 43, 77, 78, 80, 82, 84, 166],[14, 25, 30, 55, 56, 79, 81, 83, 84, 85, 86, 87, 169]),
    '2173_full': ([11, 14, 27, 29, 30, 31, 38, 45, 47, 50, 51, 52, 53, 55, 57, 59, 72, 76, 78, 105, 114, 126, 127, 136, 166, 168, 170, 172, 174, 176, 178, 183, 187, 197, 201, 213, 216, 217, 222, 224, 227, 233, 236, 258],[11, 26, 28, 29, 30, 37, 45, 46, 49, 50, 51, 52, 54, 56, 58, 71, 75, 77, 101, 106, 115, 126, 127, 136, 166, 168, 170, 172, 174, 176, 178, 183, 187, 197, 201, 213, 216, 217, 222, 224, 227, 233, 236, 245]),
    '2173_isolated': ([11, 14, 27, 29, 30, 31, 38, 45, 47, 50, 51, 53, 55, 57, 70, 72, 74, 101, 102, 110, 111, 129, 130, 160, 162, 164, 166, 168, 170, 172, 177, 180, 181, 191, 195, 202, 203, 208, 210, 213, 219, 222, 244],[11, 26, 28, 29, 30, 37, 45, 46, 49, 50, 51, 52, 54, 56, 58, 71, 73, 75, 99, 156, 158, 160, 162, 164, 166, 168, 173, 185, 189, 196, 197, 198, 199, 204, 206, 209, 215, 218, 227]),
}


def colors(a, b, k, v=6, delta=S//2):
    """Consecutive-pair depth and first-fit color, using only integer inequalities."""
    na, nb = len(a)-k, len(b)-k
    hi = [(2000+v)*t for t in b]
    lo = [(2000-v)*t for t in b]
    table = {}
    for i, t in enumerate(a):
        for j in range(max(0, i-na), min(len(b), i+nb+1)):
            used, depth = set(), 1
            for h in range(i):
                x = t-a[h]
                # Predecessor (h,l), y = b[j]-b[l]. Solve 2000|x-y| <= v(x+y)+8000*delta.
                first = bisect_left(lo, lo[j]-(2000+v)*x-8000*delta)
                past = bisect_right(hi, hi[j]-(2000-v)*x+8000*delta)
                for l in range(max(first, h-na), min(past, j, h+nb+1)):
                    c, d = table[h, l]
                    used.add(c)
                    depth = max(depth, d+1)
            c = 1
            while c in used:
                c += 1
            table[i, j] = c, depth
    return len(table), max(d for c, d in table.values()), max(c for c, d in table.values())


if __name__ == '__main__':
    for name, a, b, one in samples(sys.argv[1]):
        left, right = SKIPS[name]
        i = [x for x in range(len(a)) if x not in left]
        j = [x for x in range(len(b)) if x not in right]
        assert len(i) == len(j) == one
        assert validate(a, b, V, E, [list(zip(i, j))]) == one
        size, depth, upper = colors(a, b, one+1)
        assert upper <= one
        print(name, 'witness M1+1 cells depth colors', one, one+1, size, depth, upper)
