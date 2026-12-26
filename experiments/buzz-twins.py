"""T-3405. How much of both lists could come from one moving direct path?"""
from decimal import Decimal
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def windows(path):
    # Primitive XDR offsets from @gulldan's #2648, click-imprint/intervals.py.
    import gzip
    import struct
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != OSF:
            raise ValueError("Expected S2648R v1")
    base, n = 527381899, 53567
    with gzip.open(path) as f:
        f.seek(base)
        data = f.read(534988661-base+1024)

    def strings(pos, count):
        if struct.unpack_from(">II", data, pos) != (16, count):
            raise ValueError("string vector")
        pos += 8
        for _ in range(count):
            kind, size = struct.unpack_from(">Ii", data, pos)
            if kind & 255 != 9 or not -1 <= size < 65536:
                raise ValueError("string header")
            pos += 8
            yield data[pos:pos+max(0, size)]
            pos += max(0, size)

    def vector(offset, dtype=">f8"):
        return np.frombuffer(data, dtype, n, offset-base+8)

    tags = list(strings(data.index(struct.pack(">II", 16, 44), 16+4*n), 44))
    ids = vector(527381907, ">i4")
    local, utc, duration = map(vector, (527596981, 528025525, 528454145))
    buzz = np.array(list(strings(528882689-base, n))) == b"BUZZ"
    a, b = [np.flatnonzero(buzz & (ids == tags.index(tag)+1))
            for tag in (b"sw19_259a", b"sw19_259b")]
    end = utc+duration
    pairs = [(i, j) for i in a for j in b if abs(utc[i]-utc[j]) <= 1 and abs(end[i]-end[j]) <= 1]
    print("events", len(a), len(b), "pairs", [(int(i)+1, int(j)+1) for i, j in pairs])
    if len(pairs) != 2:
        raise ValueError("unexpected annotations")
    return [[np.rint(1e6*np.array([local[k], local[k]+duration[k]])).astype(np.int64)
             for k in pair] for pair in pairs]


def detections(path):
    tags = {b'"sw19_259a"': [], b'"sw19_259b"': []}
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != CLICKS:
            raise ValueError("Expected S429C clall.txt")
        f.seek(0)
        for line in f:
            if b"sw19_259" in line:
                _, value, tag, _ = line.split()
                if tag in tags and value != b"NA":
                    time = Decimal(value.decode())
                    if time.is_finite():
                        tags[tag].append(round(time*1000000))
    for name, times in tags.items():
        print("finite and unique", name, len(times), len(set(times)))
    return [np.unique(times) for times in tags.values()]


def ceiling(a, b, error, runs=False):
    """Longest ordered pairing under the relaxed successive-gap test."""
    # Divide (1450+10)/(1450-10) by 20 on both sides. For gap x in A
    # the permitted B gaps y satisfy 72*y <= 73*x+290*error and vice versa.
    s, t = np.triu_indices(len(b), 1)
    gaps = b[t]-b[s]
    order = np.argsort(gaps)
    gaps, s, t = gaps[order], s[order], t[order]
    match = np.zeros((len(a), len(b)), dtype=int)
    prefix = np.zeros((len(a)+1, len(b)+1), dtype=int)
    first = np.zeros_like(match)
    length = np.zeros(len(b), dtype=int)
    for i in range(len(a)):
        # Jumps by >=9 positions are unconstrained apart from strict order.
        best = prefix[max(0, i-8), :-1].copy()
        for k in range(max(0, i-8), i):
            x = a[i]-a[k]
            lo = (72*x-290*error+72)//73
            hi = (73*x+290*error)//72
            left, right = gaps.searchsorted((lo, hi+1))
            start, end = s[left:right], t[left:right]
            if runs and k == i-1:
                skip = end != start+1
                start, end = start[skip], end[skip]
            np.maximum.at(best, end, match[k, start])
        first[i] = match[i] = 1+best
        if runs:
            # first counts a new run after a gap on either list. Extend a
            # diagonal suffix only while all its pairwise tests still pass.
            length = np.r_[1, length[:-1]+1]
            for d in range(1, length.max()):
                j = np.flatnonzero(length > d)
                if not len(j):
                    break
                x, y = a[i]-a[i-d], b[j]-b[j-d]
                ok = 72*np.maximum(x, y) <= 73*np.minimum(x, y)+290*error
                length[j[~ok]] = d
                use = j[ok]
                match[i, use] = np.maximum(match[i, use], first[i-d, use-d]+d)
        prefix[i+1, 1:] = np.maximum(prefix[i, 1:], np.maximum.accumulate(match[i]))
    return int(prefix[-1, -1])


def check():
    a = np.arange(20)*72000
    b = np.arange(20)*73000+40000
    assert ceiling(a, b, 0) == ceiling(a, b, 0, True) == 20
    drift = np.arange(20)*74500
    assert ceiling(a, drift, 500) == 20 and ceiling(a, drift, 500, True) < 20
    assert ceiling(a, np.delete(b, [3, 5]), 0) == 18
    assert ceiling(a[:2], np.array([0, 73001]), 0) == 1
    rng = np.random.default_rng(3405)
    for _ in range(20):
        a, b = [np.cumsum(rng.integers(5000, 20000, size=6)) for _ in range(2)]
        e = int(rng.choice([500, 1000, 2000]))
        def fits(p, q):
            x, y = np.diff(p), np.diff(q)
            return np.all(1440*(np.maximum(x, y)-2*e) <= 1460*(np.minimum(x, y)+2*e))
        exact = max(n for n in range(1, 7) if any(
            fits(p, q) for p in combinations(a, n) for q in combinations(b, n)))
        assert exact == ceiling(a, b, e)
        # Enumerate selected indices from scratch for the post hoc check.
        def valid(u, v):
            if not fits(a[list(u)], b[list(v)]):
                return False
            for i, j in combinations(range(len(u)), 2):
                if u[j]-u[i] == v[j]-v[i] == j-i:
                    if not fits(a[[u[i], u[j]]], b[[v[i], v[j]]]):
                        return False
            return True

        indices = range(6)
        tight = max(n for n in range(1, 7) if any(
            valid(u, v) for u in combinations(indices, n) for v in combinations(indices, n)))
        assert tight == ceiling(a, b, e, True)


def main(events, clicks):
    check()
    pairs = windows(events)
    series = detections(clicks)
    for label, offset, widen in (("primary", 600000, 0), ("raw", 0, 0),
                                 ("wide", 600000, 1000000)):
        samples = [[x[(x >= start+offset-widen) & (x < end+offset+widen)]
                    for (start, end), x in zip(pair, series)] for pair in pairs]
        for i, (a, b) in enumerate(samples):
            for control, y in (("actual", b), ("reverse", -b[::-1]), ("swap", samples[1-i][1])):
                need = (4*max(len(a), len(y))+4)//5
                if min(len(a), len(y)) < 20:
                    print("unresolved", label, i+1, control, len(a), len(y))
                    continue
                for err in (500, 1000, 2000):
                    ab, ba = ceiling(a, y, err), ceiling(y, a, err)
                    print(label, i+1, control, err, len(a), len(y), need, ab, ba,
                          min(ab, ba), flush=True)
                if label == "primary":
                    ab = ceiling(a, y, 2000, True)
                    ba = ceiling(y, a, 2000, True)
                    print("runs", i+1, control, ab, ba, min(ab, ba))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
