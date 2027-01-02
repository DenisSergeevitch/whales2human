"""Do two tags list the same clicks at the shift that the photographs foretell? See plan.md.

python3 -I shared_clicks.py clall.txt [--score]        needs numpy. Without --score only the pairs whose clock is known from sound
"""
import hashlib, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
RUN, TOL, WIDE, BIN = 3, .003, 10, .05       # gaps in a run, s they may differ, s to each side of the shift, s in which matches must agree
KNOWN = [("sw15_061b", "sw15_061c", 3832), ("sw15_090a", "sw15_090b", 1449), ("sw15_078a", "sw15_078b", 1220)]
NEW = [("sw15_061a", "sw15_061b", 4986), ("sw15_061a", "sw15_061c", 8818)]     # seconds on the first tag less seconds on the second


def best(x):
    """Most runs of equal gaps that agree on one shift within BIN, and that shift."""
    ta, tb, s = x; ga, gb = np.diff(ta), np.diff(tb); lo, hi, out = np.searchsorted(tb, ta - s - WIDE), np.searchsorted(tb, ta - s + WIDE), []
    for i in range(len(ta) - RUN):
        for j in range(lo[i], min(hi[i], len(tb) - RUN)):
            if abs(ga[i] - gb[j]) < TOL and (np.abs(ga[i:i + RUN] - gb[j:j + RUN]) < TOL).all():
                out.append(ta[i] - tb[j])
    o = np.sort(out)
    if not len(o):
        return 0, float("nan")
    n = np.searchsorted(o, o + BIN, "right") - np.arange(len(o)); k = n.argmax(); return int(n[k]), float(np.median(o[k:k + n[k]]))


def main():
    with open(sys.argv[1], "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    J = KNOWN + (NEW if "--score" in sys.argv else []); want = {t for a, b, _ in J for t in (a, b)}; T = defaultdict(list)
    with open(sys.argv[1]) as f:
        next(f)
        for line in f:
            a = line.split(); t = a[2][1:-1]
            if t in want:
                T[t].append(float(a[1]))
    T = {k: np.sort(np.array(v)) for k, v in T.items()}; far = np.r_[-np.arange(60, 1261, 24), np.arange(60, 1261, 24)]
    with ProcessPoolExecutor(6) as ex:
        for a, b, s in J:
            r = list(ex.map(best, [(T[a], T[b], s + d) for d in np.r_[0, far]], chunksize=4)); m = np.array([x[0] for x in r[1:]])
            print(f"{a} {b}: foretold {s} s, most runs that agree {r[0][0]} at {r[0][1]:.2f} s; at {len(m)} other shifts middle {np.median(m):.0f}, most {m.max()}, as many in {100 * np.mean(m >= r[0][0]):.0f}%")


if __name__ == "__main__":
    main()
