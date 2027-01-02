"""T-4229 target substitution. Run with Python 3.12 and NumPy, see README.md."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import math
from pathlib import Path
from struct import unpack
import sys

import numpy as np


# DSWP via Assayag et al. (original and both #4592 repairs), Jacobs et al. v2.
ORIGINAL = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REPAIRED = "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4"
MAT = {
    "061a": "bab1873b7679ae30a1693cae9baa18fa00ce1b7078c7308b2c9b7c402bc7741d",
    "061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "090c": "a28ceb5e6a74977a6224539609979a07b6601ec4ddf6204dbc74b00ec0311da0",
}
# From ../behaviour-labels/deployments.csv and the pressure rules in tools/s06.py.
WEAR = {"061a": (0, 15109), "061b": (0, 26738), "061c": (0, 21743),
        "078a": (0, 35538), "078b": (642, 18930), "078c": (0, 36143),
        "090a": (0, 36851), "090b": (0, 32423), "090c": (1806, 30124)}
FAULT = {"061a": [(0, 12)], "061b": [(0, 11)], "078a": [(0, 12), (39991, 39991)],
         "078b": [(0, 12), (35240, 35276)], "090b": [(0, 10)], "090c": [(0, 12)]}
CUT = {"061b": 268000, "061c": 218600, "078a": 355700, "090b": 324800, "090c": 301400}
# A B C, B offset and radius, C direct and via B, C margin. See PLAN.md.
ROUTES = [
    ("061b", "061a", "061c", 4986., 5, -3833.84, -3833.84, 2),
    ("061b", "061c", "061a", -3833.84, 2, 4986., 4986., 5),
    ("078a", "078b", "078c", -1224.22, 5, -2466.838, -2466.8344, 6),
    ("078c", "078b", "078a", 1242.6144, 1, 2466.838, 2466.8344, 6),
    ("090a", "090c", "090b", -4789., 5, -1449.715, -1449., 10),
    ("090b", "090c", "090a", -3340., 5, 1449.715, 1449., 10),
]
PARENT = [[405, 0, 107, 107, 70, 70, 70], [405, 0, 356, 347, 207, 138, 138],
          [70, 0, 51, 51, 4, 4, 4], [22, 0, 8, 8, 3, 3, 3],
          [142, 8, 84, 63, 48, 25, 25], [40, 8, 21, 15, 7, 6, 6]]


def checked(blob, digest):
    if sha256(blob).hexdigest() != digest:
        raise ValueError("unexpected input, expected SHA-256 " + digest)
    return blob


def field(stream):
    """The nine pinned MAT v5 files use uncompressed little-endian arrays."""
    head = stream.read(8)
    kind, size = unpack("<II", head)
    if kind >> 16:  # small data element
        return kind & 65535, head[4:4 + (kind >> 16)]
    data = stream.read(size)
    stream.seek((-size) % 8, 1)
    return kind, data


def pressure(tag, blob):
    stream = BytesIO(checked(blob, MAT[tag]))
    assert blob[126:128] == b"IM"
    stream.seek(128)
    found = {}
    while stream.tell() < len(blob):
        kind, data = field(stream)
        assert kind == 14
        matrix = BytesIO(data)
        flags, dims, name = (field(matrix) for _ in range(3))
        key = name[1]
        if key not in (b"p", b"fs"):
            continue
        assert key not in found and unpack("<II", flags[1]) == (6, 0)
        rows, cols = unpack("<ii", dims[1])
        code, packed = field(matrix)
        dtype = {1: "i1", 2: "u1", 3: "<i2", 4: "<u2", 5: "<i4", 6: "<u4", 7: "<f4", 9: "<f8"}
        array = np.frombuffer(packed, dtype=dtype[code])
        assert rows == len(array) and cols == 1
        found[key] = array.astype(float)
    assert found[b"fs"].tolist() == [10.]
    p = found[b"p"]
    for left, right in FAULT.get(tag, []):
        lo, hi = max(0, left-10), right+10
        if lo == 0:
            p[:hi+1] = p[hi+1]
        else:
            p[lo:hi+1] = np.interp(np.arange(lo, hi+1), [lo-1, hi+1], [p[lo-1], p[hi+1]])
    p = p[:CUT.get(tag)]
    # On these exact inputs the two finite-window tests discard nothing.
    if not np.isfinite(p).all():
        raise ValueError("need explicit missing-data checks for " + tag)
    return p


def marks(blob, digest):
    rows = csv.DictReader(StringIO(checked(blob, digest).decode("utf-8-sig"), newline=""))
    calls = defaultdict(list)
    for line, row in enumerate(rows, 2):
        tag = row["Tag"][2:]
        if tag not in MAT or row["Tag"] != "sw"+tag or row["Focal"].strip() not in ("1", "1.0"):
            continue
        n = int(float(row["nClicks"]))
        gaps = [float(row[f"ICI{i}"]) for i in range(1, min(n, 41))]
        if not gaps or not all(g > 0 for g in gaps):
            continue
        start = float(row["TsTo"])
        duration = float(row["Duration"] or "nan")
        if not (duration > 0 and math.isfinite(duration)):
            duration = sum(gaps)
        calls[tag].append((line, start, start+duration, n, gaps))
    return calls


def duplicate(call, others, offset):
    _, start, _, n, gaps = call
    return any(m == n and abs(t-(start+offset)) <= 2 and
               all(abs(x-y) <= .002 for x, y in zip(gaps, other, strict=True))
               for _, t, _, m, other in others)


def covered(p, tag, t, before=0, after=0):
    on, off = WEAR[tag]
    return (on <= t < off and t-before >= 0 and t+after <= (len(p[tag])-1)/10
            and (tag != "078c" or t+after <= 16346))


def band(series, lo, hi):
    # Optimistic bound. Keep even samples outside wear within the recording.
    vals = series[max(0, round(10*lo)):max(0, round(10*hi)+1)]
    return vals[vals >= 5]


def possible(a, bs, cs):
    if not len(cs):
        return False
    return bool(np.any(((bs-a >= 10) & (cs.max()-bs >= 10)) |
                       ((a-bs >= 10) & (bs-cs.min() >= 10))))


def terms(x, b, old):
    return math.copysign(1., x-b), math.copysign(1., x-old)*(b-old)


def classify(a, b, old, c):
    if c is None:
        return 0, False
    if c < 5:
        return 1, False
    if abs(c-b) < 10:
        return 2, False
    left, right = terms(a, b, old), terms(c, b, old)
    return (3 if left[0] == right[0] else 4), left == right


def analyze(p, calls, original):
    results, counts = {}, []
    for k, (A, B, C, db, rb, dc, via, rc) in enumerate(ROUTES, 1):
        steps = [len(calls[A]), 0, 0, 0, 0, 0, 0]
        for call in calls[A]:
            line, start, t, _, _ = call
            if duplicate(call, calls[B], db) or duplicate(call, calls[C], dc):
                steps[1] += 1
                continue
            u = t+db
            if not 0 <= start+db <= u <= (len(p[B])-1)/10:
                continue
            steps[2] += 1
            if not (covered(p, A, t, 90, 60) and covered(p, B, u, 90, 60)):
                continue
            steps[3] += 1
            i, j = round(10*t), round(10*u)
            a, b = float(p[A][i]), float(p[B][j])
            if min(a, b) < 5:
                continue
            steps[4] += 1
            if abs(a-b) < 10:
                continue
            steps[5] += 1
            old = float(p[B][round(10*(u-60))])
            steps[6] += 1

            def at(v):
                c = float(p[C][round(10*v)]) if covered(p, C, v) else None
                return classify(a, b, old, c)

            category, same = at(t+dc)
            alternate, _ = at(t+via)
            bs = band(p[B], u-rb, u+rb)
            cs = band(p[C], t+min(dc, via)-rc, t+max(dc, via)+rc)
            upper = possible(a, bs, cs)
            results[line, k] = (t, i, j, category, same, alternate, upper)
        counts.append(steps)
    if original and counts != PARENT:
        raise ValueError("parent sample differs")
    assert len(results) == sum(row[-1] for row in counts)
    return results, counts


def report(label, rows, counts):
    print(label, "row-route pairs", len(rows), "distinct rows", len({i for i, k in rows}))
    print("selection", counts)
    for tag in sorted({route[1] for route in ROUTES}) + ["total"]:
        values = [v for (_, k), v in rows.items() if tag in (ROUTES[k-1][1], "total")]
        classes = Counter(v[3] for v in values)
        print(tag, [classes[i] for i in range(5)], "identical", sum(v[4] for v in values),
              "class changes via B", sum(v[3] != v[5] for v in values),
              "possible opposite", sum(v[6] for v in values))


def run(original, repaired, p):
    first, second = [analyze(p, marks(data, digest), digest == ORIGINAL)
                     for data, digest in [(original, ORIGINAL), (repaired, REPAIRED)]]
    x, y = first[0], second[0]
    report("original", *first)
    report("repaired", *second)
    both = x.keys() & y.keys()
    print("common, lost, added", len(both), len(x)-len(both), len(y)-len(both))
    print("changed end, A index, B index, class, identity, via, possibility",
          [sum(x[k][i] != y[k][i] for k in both) for i in range(7)])
    if any(v[6] for rows in (x, y) for v in rows.values()):
        raise ValueError("upper bound no longer zero, recheck all support counts")


def main():
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("use python3 -I replay.py ORIGINAL.csv REPAIRED.csv S06_DIR")
    raw, fixed, folder = map(Path, sys.argv[1:])
    tracks = {k: pressure(k, (folder/f"sw15_{k}prh10.mat").read_bytes()) for k in MAT}
    run(raw.read_bytes(), fixed.read_bytes(), tracks)


if __name__ == "__main__":
    main()
