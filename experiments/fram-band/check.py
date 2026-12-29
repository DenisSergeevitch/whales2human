"""Find explicit overlapping path bands. A missed collision proves nothing."""
import bisect
import hashlib
import itertools
import math
from pathlib import Path

IMAGES = (-808, 3392, -3392, 5008)
DATA = Path(__file__).resolve().parents[1] / "fram-path/result.txt"


def delay(point, a):
    r, z = point
    return math.hypot(r, z-a) - math.hypot(r, z-808)


def windows():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == "4797b87d15ae5d28d5f9ce2f26903a72c7c1876f6450a4179a428104502852c5"
    rows = {}
    for line in DATA.read_text().splitlines():
        p = line.split()
        if line.startswith(("W1 ", "W2 ")):
            key = p[0] + "/" + p[1]
            rows[key] = fits = {}
        elif line.startswith("  images"):
            fits[tuple(map(int, p[1:3]))] = tuple(map(float, p[4:6]))
    return rows


def invert(pair, lengths):
    (a, b), (u, v) = pair, lengths
    if min(u, v) <= 0:
        return
    x, y = a-808, b-808
    h, k = (a*a-808**2-u*u)/2, (b*b-808**2-v*v)/2
    det = u*y - v*x
    if not det:
        return
    direct, z = (h*y-k*x)/det, (u*k-v*h)/det
    rr = direct**2 - (z-808)**2
    if direct > 0 and 50**2 <= rr <= 20000**2 and 20 <= z <= 2050:
        return math.sqrt(rr), z


def family(pair):
    return int(any(a in IMAGES[2:] for a in pair))


def options(fits, anchors, radius):
    paths = {}
    for pair, printed in fits.items():
        unused = [c for c in IMAGES if c not in pair]
        for c in unused:
            paths[pair+(c,)] = []
        for i, j in itertools.product(range(-14, 15), repeat=2):
            if radius and i*i+j*j >= radius**2:
                continue
            if not radius and (i or j):
                continue
            target = anchors[0]+i, anchors[1]+j
            point = invert(pair, target) if radius else printed
            if point is None:
                continue
            actual = tuple(delay(point, a) for a in pair)
            assert math.dist(target, actual) < 1e-5
            assert math.dist(anchors, actual) < 15
            for c in unused:
                paths[pair+(c,)].append((delay(point, c), i, j))
    return paths


def blockers(paths, anchors):
    for route, candidates in paths.items():
        assert candidates
        other = [(t, (), 0, 0) for t in (0, *anchors)]
        for rival, values in paths.items():
            if family(rival[:2]) != family(route[:2]):
                other.extend((t, rival, i, j) for t, i, j in values)
        other.sort()
        best = math.inf
        for t, i, j in candidates:
            k = bisect.bisect_left(other, (t,))
            for s, rival, u, v in other[max(0, k-1):k+1]:
                if abs(t-s) < best:
                    best = abs(t-s)
                    witness = i, j, t, rival, u, v, s
        yield route, best, witness


def main():
    rows = windows()
    assert len(rows) == 21
    for radius in (0, 7.5, 15):
        print("radius_m", radius, "remaining single double")
        for wave in ("W1", "W2"):
            counts = []
            for key, fits in rows.items():
                if not key.startswith(wave):
                    continue
                if len(set(map(family, fits))) != 2:
                    print(key, "excluded")
                    continue
                first = next(iter(fits))
                anchors = tuple(round(delay(fits[first], a)/1.475)*1.475 for a in first)
                kept = [0, 0]
                paths = options(fits, anchors, radius)
                for route, gap, witness in blockers(paths, anchors):
                    if gap > (30 if radius else 30.0000059):
                        kept[family(route[:2])] += 1
                    elif radius == 15:
                        assert gap < 30
                        i, j, t, rival, u, v, s = witness
                        print(" block", route, (i, j), round(t, 6),
                              rival or "anchor/direct", (u, v), round(s, 6))
                print(key, *kept)
                counts.append(kept)
            print(wave, "eligible", len(counts), "defeated single/double/either",
                  sum(a == 0 for a,b in counts), sum(b == 0 for a,b in counts),
                  sum(min(pair) == 0 for pair in counts))


if __name__ == "__main__":
    main()
