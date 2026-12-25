"""Post hoc checks and independent recount for hear-who-click-copies.

Written after the frozen output. Not gates.
Usage: python3 -I experiments/hear-who-copies/posthoc.py RETAG_CSV CLALL_TXT

R  : independent recount (standard library + numpy, no code shared with score.py):
     dictionary coda matcher -> clock; exact-lag binning of every A click to
     every B click -> shared blocks and lags; recomputes the verdict.
P1 : co-detection by depth gap band (both lists cover the dives).
P2 : depth gap of shared blocks; P3: clicks left outside the shared train.
     Counts per pair only: S429C has no license, so no block start or depth is printed.
P4 : loose screen (any 2 ms window with >= 4 distinct A clicks, no share rule)
     by depth gap band, against the two decoy shifts.
"""
import sys, hashlib, csv
from collections import defaultdict
import numpy as np

PAIRS = [("sw090a", "sw090b", "2015-03-31", "15"), ("sw119a", "sw119b", "2014-04-29", "14"),
         ("sw078a", "sw078c", "2015-03-19", "15"), ("sw078b", "sw078c", "2015-03-19", "15")]
BANDS = [(0, 10), (10, 50), (50, 150), (150, 1e9)]


def sha_ok(p, ref):
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    assert h == ref, p


def clock(path, a, b):
    by = defaultdict(list)
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        if r["Tag"] in (a, b):
            n = int(float(r["nClicks"]))
            if n >= 3:
                key = n
                by[(r["Tag"], key)].append((float(r["TsTo"]), [float(r["ICI%d" % i]) for i in range(1, min(n, 41))], r["Date"]))
    offs = []
    for (tag, n), rows in by.items():
        if tag != a:
            continue
        for ta, ia, _ in rows:
            for tb, ib, _ in by.get((b, n), []):
                if all(abs(x - y) <= 0.002 for x, y in zip(ia, ib)):
                    offs.append((ta - tb, max(abs(x - y) for x, y in zip(ia, ib)), ta, tb))
    # mode at 0.1 s, keep within 5 s, one-to-one
    cnt = defaultdict(int)
    for o in offs:
        cnt[round(o[0], 1)] += 1
    mode = max(cnt, key=lambda k: (cnt[k], -k))
    keep, ua, ub = [], set(), set()
    for o in sorted([o for o in offs if abs(o[0] - mode) <= 5], key=lambda o: o[1]):
        if o[2] not in ua and o[3] not in ub:
            keep.append(o); ua.add(o[2]); ub.add(o[3])
    o = np.array([k[0] for k in keep]); tb = np.array([k[3] for k in keep]); ta = np.array([k[2] for k in keep])
    if tb.max() - tb.min() >= 3600:
        X = np.vstack([np.ones_like(tb), tb]).T
        (c0, c1), *_ = np.linalg.lstsq(X, o, rcond=None)
        sd = np.sqrt(np.sum((o - c0 - c1 * tb) ** 2) / (len(o) - 2))
    else:
        c0, c1 = np.median(o), 0.0
        sd = np.sqrt(np.mean((o - c0) ** 2))
    return c0, c1, sd, len(o), ta.min(), ta.max()


def read_clall(path, want):
    d = {w: [] for w in want}
    for line in open(path):
        f = line.split()
        if len(f) == 4 and f[2].strip('"') in d:
            d[f[2].strip('"')].append((float(f[1]), float(f[3])))
    return {k: np.array(sorted(v)) for k, v in d.items()}


def scan(A, B, shift=0.0):
    """Per 30 s block of A: best 2 ms lag window by brute force over 1 ms-offset bins."""
    tA, zA = A[:, 0], A[:, 1]
    tB, zB = B[:, 0] + shift, B[:, 1]
    out = []
    lo, hi = max(tA[0], tB[0]), min(tA[-1], tB[-1])
    for k in range(int(lo // 30), int(hi // 30) + 1):
        ia = (tA >= 30 * k) & (tA < 30 * k + 30)
        ibc = (tB >= 30 * k) & (tB < 30 * k + 30)
        if ia.sum() < 10 or ibc.sum() < 10:
            continue
        sa = tA[ia]
        sb = tB[(tB >= 30 * k - 0.8) & (tB < 30 * k + 30.8)]
        lag = sa[:, None] - sb[None, :]
        ii, jj = np.nonzero(np.abs(lag) <= 0.8)
        L = lag[ii, jj]
        best, bl = 0, np.nan
        for off in (0.0, 0.0005, 0.001, 0.0015):  # 2 ms bins at four phases
            idx = np.floor((L + 0.8 + off) / 0.002).astype(int)
            for b_ in np.unique(idx):
                m = idx == b_
                n = len(np.unique(ii[m]))
                if n > best or (n == best and abs(np.median(L[m])) < abs(bl)):
                    best, bl = n, float(np.median(L[m]))
        out.append((30 * k, int(ia.sum()), int(ibc.sum()), best, bl,
                    abs(np.median(zA[ia]) - np.median(zB[ibc])), float(np.median(zA[ia])), float(np.median(zB[ibc]))))
    return out


def main():
    rt, cl = sys.argv[1], sys.argv[2]
    sha_ok(rt, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    sha_ok(cl, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    want = sorted({"sw%s_%s" % (y, t[2:]) for a, b, _, y in PAIRS for t in (a, b)})
    C = read_clall(cl, want)
    print("# R independent recount")
    total_dec = 0
    allres = {}
    for a, b, date, y in PAIRS:
        c0, c1, sd, n, ta0, ta1 = clock(rt, a, b)
        A = C["sw%s_%s" % (y, a[2:])]; B = C["sw%s_%s" % (y, b[2:])].copy()
        B[:, 0] = B[:, 0] + c0 + c1 * B[:, 0]
        res = scan(A, B)
        dec = [scan(A, B, s) for s in (97.3, -61.7)]
        allres[(a, b)] = (res, dec)
        sh = [r for r in res if r[3] >= 6 and r[3] >= 0.3 * min(r[1], r[2])]
        nd = 0
        for r in sh:
            dist = max(0.0, ta0 - (r[0] + 30), r[0] - ta1)
            e = 0.010 + 3 * sd + 10e-6 * dist
            if abs(r[4]) > e:
                nd += 1
        total_dec += nd if a != "sw090a" else 0
        print(f"{a}/{b}: clock n={n} a={c0:.4f} b={c1*1e6:.2f} ppm sd={sd*1e3:.2f} ms; covered {len(res)}; shared {len(sh)}; "
              f"shared clicks A {sum(r[3] for r in sh)}; decided {nd}; lags ms {min([r[4]*1e3 for r in sh], default=float('nan')):+.2f}..{max([r[4]*1e3 for r in sh], default=float('nan')):+.2f}; "
              f"depth gaps {f'under {10 * int(max(r[5] for r in sh) // 10 + 1)} m' if sh else 'none'}; decoy shared {[sum(1 for r in d if r[3]>=6 and r[3]>=0.3*min(r[1],r[2])) for d in dec]}")
    print("recount held-out decided blocks:", total_dec, "->", "insufficient" if total_dec < 5 else "check")

    print("\n# P1 co-detection by depth gap (covered blocks / shared blocks)")
    for (a, b), (res, dec) in allres.items():
        row = []
        for lo, hi in BANDS:
            cov = [r for r in res if lo <= r[5] < hi]
            sh = [r for r in cov if r[3] >= 6 and r[3] >= 0.3 * min(r[1], r[2])]
            row.append(f"{lo}-{hi if hi < 1e8 else 'inf'} m: {len(sh)}/{len(cov)}")
        print(f"{a}/{b}: " + "; ".join(row))

    print("\n# P2/P3 shared blocks: depth gap and clicks outside the shared train")
    for (a, b), (res, dec) in allres.items():
        sh = [r for r in res if r[3] >= 6 and r[3] >= 0.3 * min(r[1], r[2])]
        oA, oB = [r[1] - r[3] for r in sh], [r[2] - r[3] for r in sh]
        if sh:
            print(f"{a}/{b}: {len(sh)} blocks, depth gap under 10 m in {sum(r[5] < 10 for r in sh)}; nothing outside on either list in {sum(x == y == 0 for x, y in zip(oA, oB))}; "
                  f"outside A {min(oA)} to {max(oA)}, B {min(oB)} to {max(oB)}")

    print("\n# P4 loose screen: blocks with >= 4 distinct A clicks in one 2 ms lag window (real | decoy mean)")
    for (a, b), (res, dec) in allres.items():
        row = []
        for lo, hi in BANDS:
            nr = sum(1 for r in res if lo <= r[5] < hi and r[3] >= 4)
            nd = np.mean([sum(1 for r in d if lo <= r[5] < hi and r[3] >= 4) for d in dec])
            nc = sum(1 for r in res if lo <= r[5] < hi)
            row.append(f"{lo}-{hi if hi < 1e8 else 'inf'} m: {nr} | {nd:.1f} of {nc}")
        print(f"{a}/{b}: " + "; ".join(row))


if __name__ == "__main__":
    main()
