"""Is 'the listener's tag did not log the call' a natural experiment? Plan: plan.md in this folder.

    python3 -I experiments/cause-logged-listener/score.py S19A_CSV S06_DIR [--strict]

S19A_CSV is dswp-2014-2016-retagged-maor-2025.csv; S06_DIR holds the prh10 files.
Both are checked against experiments/inputs.sha256. Prints counts only.
"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

PAIRS = [("sw14_119a", "sw14_119b", -1870.161, "2014-04-29"),
         ("sw15_078a", "sw15_078c", -2466.838, "2015-03-19"),
         ("sw15_090a", "sw15_090b", -1449.715, "2015-03-31"),
         ("sw15_091a", "sw15_091b", -2000.202, "2015-04-01")]
FS = 10
SEED = 20261225
NBOOT = 2000
COPY_WIN = 1.0
HORIZON = 10.0
DEPTH_GATE = 5.0
BOUT_GAP = 60.0
SKIP = {"sw15_091a": (6420.0, 6450.0)}
COVS = ["depthB", "vspeedB", "gap", "ownB60", "heardB60", "overlapB", "nclicks", "placebo"]


def check_hash(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert digest in (ROOT / "experiments" / "inputs.sha256").read_text().split(), f"{path}: hash not listed"


def load(path):
    want = {p.split("_")[0][:2] + p.split("_")[1]: p for a, b, _, _ in PAIRS for p in (a, b)}
    rows = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = want.get(r["Tag"])
            if tag is None:
                continue
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, n)]
            ok = n >= 2 and min(ici) > 0
            s = float(r["TsTo"])
            rows[tag].append(dict(s=s, e=s + (sum(ici) if ok else 0.0), ici=ici, n=n, ok=ok,
                                  focal=r["Focal"] == "1.0"))
    for t in rows:
        rows[t].sort(key=lambda c: c["s"])
    return rows


def same_call(c, d, tol=0.002):
    return c["n"] == d["n"] and c["ok"] and d["ok"] and max(abs(x - y) for x, y in zip(c["ici"], d["ici"])) <= tol


def est_offset(ca, cb):
    diffs = np.array([d["s"] - c["s"] for c in ca if c["ok"] and c["n"] >= 3 for d in cb if same_call(c, d)])
    vals, counts = np.unique(np.round(diffs), return_counts=True)
    mode = vals[np.argmax(counts)]
    return float(np.median(diffs[np.abs(diffs - mode) <= 2]))


def depth_series(s06dir, tag):
    path = Path(s06dir) / f"{tag}prh10.mat"
    check_hash(path)
    m = s06.loadmat(str(path), variable_names=["p", "fs"])
    assert int(np.ravel(m["fs"])[0]) == FS
    return np.asarray(m["p"], float).ravel()


def at(p, t):
    i = int(round(t * FS))
    return float(p[i]) if 0 <= i < len(p) else float("nan")


def covered(p, tag, t0, t1):
    if t0 < 0 or int(round(t1 * FS)) >= len(p):
        return False
    if tag in SKIP and not (t1 < SKIP[tag][0] or t0 > SKIP[tag][1]):
        return False
    return True


def build(rows, depth, strict=False, stats=None):
    st = stats if stats is not None else Counter()
    out = []
    for a, b, off, date in PAIRS:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            cX, cY, pX, pY = rows[X], rows[Y], depth[X], depth[Y]
            ownY = [d for d in cY if d["focal"]]
            otherY = [d for d in cY if not d["focal"]]
            spanX, spanY = (cX[0]["s"], cX[-1]["s"]), (cY[0]["s"], cY[-1]["s"])
            bout, last = -1, -1e9
            for c in cX:
                if not c["focal"]:
                    continue
                if c["s"] - last > BOUT_GAP:
                    bout += 1
                last = c["s"]
                st["A-own codas"] += 1
                if not c["ok"]:
                    st["x fewer than 2 clicks or bad interval"] += 1
                    continue
                s, e = c["s"], c["e"]
                arr, eB = s + conv, e + conv
                if any(same_call(c, d) and abs(d["s"] - arr) <= 2 for d in ownY):
                    st["x credited to both wearers"] += 1
                    continue
                if not (spanY[0] <= arr - 60 and spanY[1] >= arr + 30 and spanX[0] <= s - 60 and spanX[1] >= s + 30):
                    st["x outside annotated span"] += 1
                    continue
                if not (covered(pX, X, e - 60, e + 30) and covered(pY, Y, eB - 60, eB + 30)):
                    st["x outside movement record"] += 1
                    continue
                dX, dY = at(pX, s), at(pY, arr)
                if not (dX >= DEPTH_GATE and dY >= DEPTH_GATE):
                    st["x shallower than 5 m"] += 1
                    continue
                cand = [d for d in otherY if abs(d["s"] - arr) <= COPY_WIN]
                if strict:
                    cand = [d for d in cand if same_call(c, d)]
                L = int(bool(cand))
                dur = e - s
                own_starts = [d["s"] for d in ownY if not any(same_call(d, x) and abs(x["s"] - (d["s"] - conv)) <= 2
                                                              for x in cX if x["focal"])]
                row = dict(
                    date=date, dirn=f"{X}->{Y}", bout=f"{X}->{Y}:{bout}", L=L,
                    depthB=dY, vspeedB=(dY - at(pY, arr - 10)) / 10.0, gap=abs(dX - dY),
                    ownB60=sum(1 for t in own_starts if arr - 60 <= t < arr),
                    heardB60=sum(1 for d in otherY if arr - 60 <= d["s"] < arr - COPY_WIN),
                    overlapB=int(any(d["s"] <= arr + dur + 1 and d["e"] >= arr - 1 for d in ownY)),
                    nclicks=c["n"],
                    placebo=int(any(arr - 10 <= t < arr for t in own_starts)),
                    y=int(any(eB < t <= eB + HORIZON for t in own_starts)),
                )
                st["used"] += 1
                out.append(row)
    return out


def smd(rows, k):
    x1 = np.array([r[k] for r in rows if r["L"] == 1], float)
    x0 = np.array([r[k] for r in rows if r["L"] == 0], float)
    if len(x1) < 2 or len(x0) < 2:
        return float("nan")
    sd = np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)
    return float((x1.mean() - x0.mean()) / sd) if sd > 0 else 0.0


def diff(rows, k):
    x1 = [r[k] for r in rows if r["L"] == 1]
    x0 = [r[k] for r in rows if r["L"] == 0]
    if not x1 or not x0:
        return float("nan")
    return float(np.mean(x1) - np.mean(x0))


def logistic(X, y, lam=1e-3, iters=50):
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + lam * np.r_[0, w[1:]]
        H = X.T @ (X * (p * (1 - p))[:, None]) + lam * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(H, g)
    return w


def adjusted(rows):
    Z = np.array([[r[k] for k in COVS] for r in rows], float)
    Z = (Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1)
    L = np.array([r["L"] for r in rows], float)
    y = np.array([r["y"] for r in rows], float)
    if L.min() == L.max() or y.min() == y.max():
        return float("nan")
    X = np.column_stack([np.ones(len(rows)), L, Z])
    w = logistic(X, y)
    X1, X0 = X.copy(), X.copy()
    X1[:, 1], X0[:, 1] = 1, 0
    return float(np.mean(1 / (1 + np.exp(-X1 @ w)) - 1 / (1 + np.exp(-X0 @ w))))


def summary(rows):
    out = {k: smd(rows, k) for k in COVS}
    out["placebo_diff"] = diff(rows, "placebo")
    out["y_diff"] = diff(rows, "y")
    out["y_adj"] = adjusted(rows)
    return out


def boot(rows, rng):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[(r["date"], r["dirn"])][r["bout"]].append(r)
    draws = []
    for _ in range(NBOOT):
        samp = []
        for cell in by.values():
            keys = list(cell)
            for k in rng.integers(0, len(keys), len(keys)):
                samp.extend(cell[keys[k]])
        draws.append(summary(samp))
    return draws


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    csv_path, s06dir = args
    check_hash(csv_path)
    rows = load(csv_path)
    print(f"exposure: {'L-strict (copy must match intervals)' if strict else 'L (any other-voice row within 1 s)'}")
    for a, b, off, date in PAIRS:
        est = est_offset(rows[a], rows[b])
        print(f"clock {a}/{b} {date}: listed {off:.3f} s, re-estimated {est:.3f} s")
        assert abs(est - off) <= 0.1, "offset disagrees: stop"
    depth = {t: depth_series(s06dir, t) for a, b, _, _ in PAIRS for t in (a, b)}
    st = Counter()
    data = build(rows, depth, strict, st)
    print("\nEligibility")
    for k in ["A-own codas", "x fewer than 2 clicks or bad interval", "x credited to both wearers",
              "x outside annotated span", "x outside movement record", "x shallower than 5 m", "used"]:
        print(f"  {k:40s} {st[k]}")
    n1 = sum(r["L"] for r in data)
    print(f"  logged L=1: {n1}   unlogged L=0: {len(data) - n1}   bouts: {len({r['bout'] for r in data})}")
    # Added after the first run (25 Dec 2026), which crashed here because one arm was empty. No rule changed.
    if min(n1, len(data) - n1) < 2:
        print("\nVerdict")
        print("  ONE ARM IS EMPTY: there is no comparison of logged and unlogged calls, so the as-if-random")
        print("  assumption cannot be tested and the natural experiment does not exist on these rows.")
        print("  Stage 5 Cause 'found' NOT passed.")
        return

    obs = summary(data)
    rng = np.random.default_rng(SEED)
    draws = boot(data, rng)

    def ci(k):
        v = np.array([d[k] for d in draws], float)
        v = v[~np.isnan(v)]
        return np.percentile(v, [2.5, 97.5])
    print("\nBalance (standardized mean difference, logged minus unlogged; pass |SMD| <= 0.25)")
    means = {k: (np.mean([r[k] for r in data if r["L"] == 1]), np.mean([r[k] for r in data if r["L"] == 0])) for k in COVS}
    fails = []
    for k in COVS:
        lo, hi = ci(k)
        ok = abs(obs[k]) <= 0.25
        fails += [] if ok else [k]
        print(f"  {k:10s} logged {means[k][0]:8.3f}  unlogged {means[k][1]:8.3f}  SMD {obs[k]:+.3f}  [{lo:+.3f}, {hi:+.3f}]  {'ok' if ok else 'FAIL'}")
    lo, hi = ci("placebo_diff")
    pl_ok = lo <= 0 <= hi
    print(f"  placebo rate difference {obs['placebo_diff']:+.3f}  [{lo:+.3f}, {hi:+.3f}]  {'ok' if pl_ok else 'FAIL'}")
    if not pl_ok:
        fails.append("placebo_diff")
    print("\nResponse: B starts own coda within 10 s of the call's end")
    y1 = [r["y"] for r in data if r["L"] == 1]
    y0 = [r["y"] for r in data if r["L"] == 0]
    print(f"  logged {sum(y1)}/{len(y1)} = {np.mean(y1):.3f}   unlogged {sum(y0)}/{len(y0)} = {np.mean(y0):.3f}")
    for k in ("y_diff", "y_adj"):
        lo, hi = ci(k)
        print(f"  {k:7s} {obs[k]:+.3f}  [{lo:+.3f}, {hi:+.3f}]")

    print("\nBy date and direction")
    print("  cell                      n  L=1  SMD_gap SMD_ownB60 SMD_overlap placebo_d  y_diff")
    cells = defaultdict(list)
    for r in data:
        cells[(r["date"], r["dirn"])].append(r)
    for key in sorted(cells):
        c = cells[key]
        print(f"  {key[0]} {key[1]:22s} {len(c):4d} {sum(r['L'] for r in c):4d}  {smd(c,'gap'):+.2f}   {smd(c,'ownB60'):+.2f}   "
              f"{smd(c,'overlapB'):+.2f}   {diff(c,'placebo'):+.3f}   {diff(c,'y'):+.3f}")
    print("\nBy date (both directions) and leave-one-date-out")
    signs = 0
    for _, _, _, date in PAIRS:
        c = [r for r in data if r["date"] == date]
        rest = [r for r in data if r["date"] != date]
        n1d, n0d = sum(r["L"] for r in c), len(c) - sum(r["L"] for r in c)
        d = diff(c, "y")
        if n1d >= 5 and n0d >= 5 and d > 0:
            signs += 1
        sr = summary(rest)
        print(f"  {date}: n {len(c)} (L=1 {n1d}, L=0 {n0d}) y_diff {d:+.3f} placebo_d {diff(c,'placebo'):+.3f} | without it: "
              f"max|SMD| {max(abs(sr[k]) for k in COVS):.3f} placebo_d {sr['placebo_diff']:+.3f} y_diff {sr['y_diff']:+.3f}")

    print("\nVerdict")
    if fails:
        print(f"  ASSUMPTIONS FAIL on {', '.join(fails)}: logging on the listener's tag is not as-if random.")
        print("  The natural experiment is not usable here; Stage 5 Cause 'found' NOT passed.")
    else:
        lo, hi = ci("y_adj")
        passed = obs["y_adj"] > 0 and lo > 0 and signs >= 3
        print(f"  assumptions hold; response adj {obs['y_adj']:+.3f} [{lo:+.3f}, {hi:+.3f}], positive dates {signs}/4")
        print(f"  Stage 5 Cause 'found' {'PASSED' if passed else 'NOT passed'}")


if __name__ == "__main__":
    main()
