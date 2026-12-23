"""A second count that shares no code with after_tagging.py. python recount.py S06"""
import sys, glob, random
import scipy.io as sio

START = {"119": {"a": 0, "b": 1870.17}, "061": {"b": 0, "c": 3833.84}, "078": {"a": 0, "b": 1224.22, "c": 2466.84},
         "090": {"a": 0, "b": 1449.72}, "091": {"a": 0, "b": 2011.47}, "133": {"a": 0, "b": 109.28}}
dep = {}
for day, tags in START.items():
    for w, zero in tags.items():
        m = sio.loadmat(glob.glob(f"{sys.argv[1]}/sw1*_{day}{w}prh1*.mat")[0], variable_names=["p", "fs"])
        fs = float(m["fs"][0][0]); p = m["p"].ravel().tolist()
        if day + w == "078c": p = p[:int(16346 * fs)]
        out, start, top = [], None, 0
        for i, z in enumerate(p + [-9]):                       # walk through the record once
            if z >= 10:
                if start is None: start, top = i, z
                top = max(top, z)
            elif start is not None:
                s = start / fs
                if s > 60 and top >= 200: out.append(s + (11.23 if day + w == "091a" and s > 6432 else 0) + zero)
                start = None
        dep[day, w] = out


def count(move, lo, hi):
    n = 0
    for day, tags in START.items():
        for x in tags:
            for y in tags:
                if x < y:
                    z = max(tags[x], tags[y]); d = move.get((day, y), 0) - move.get((day, x), 0)
                    n += sum(lo <= (a - z) / 3600 < hi and any(abs(b + d - a) <= 60 for b in dep[day, y]) for a in dep[day, x])
    return n


random.seed(8)
for lo, hi in ((3, 99), (0, 3)):
    real = count({}, lo, hi); null = [count({k: random.uniform(-2400, 2400) for k in dep}, lo, hi) for _ in range(4999)]
    print(f"hours {lo} to {hi}: {real} joint, by chance {sum(null) / 4999:.2f}, p {(1 + sum(v >= real for v in null)) / 5000:.4f}")
