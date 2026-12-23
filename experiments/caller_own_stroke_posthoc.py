"""Post hoc checks for caller-own-stroke, written after independent review.

None of these changes the planned verdict. They answer four review points:
 A. the plan says samples must be finite in (t-21, t+12], while the scorer also
    required t+15 (for the secondary window). Rerun the selection and the held
    gains under the plan's reading.
 B. power: the frozen cue coefficient is tiny, so the planned score could hardly
    move. Estimate the cue effect freely on each held date, on the residual of the
    frozen rival, and give an across-date interval.
 C. proxy validity: is detrended pitch RMS larger during steep descent (active
    fluking) than at the surface? 10 s windows over every whole record.
 D. development check of the frozen-coefficient ceiling: p * b^2.

    python3 -I experiments/caller_own_stroke_posthoc.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caller_own_turn as T  # noqa: E402
import caller_own_stroke as S  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()

    print("## A. Plan reading of the edge rule: finite samples in (t-21, t+12]")
    S.OUT2 = S.OUT  # secondary window no longer extends the edge test
    dpts, _, _, _ = S.load_all(a, T.DEV)
    gains = {c: S.summary(S.lodo(dpts, c))[0] for c in ("C1", "C2")}
    print(f"  selection: C1 {gains['C1']:+.5f}, C2 {gains['C2']:+.5f}")
    best = max(gains, key=gains.get)
    cue = best if gains[best] > 0 else "C1"
    ms = S.models(dpts, cue)
    hpts, _, _, _ = S.load_all(a, T.HELD)
    G, npos, nd, _ = S.show(S.by_date(ms, hpts, cue), f"held (plan reading, cue {cue})")

    print("\n## B. Free cue effect on held dates (residual of the frozen rival regressed on C1, per date)")
    mb = ms[0]
    coefs, raw = [], []
    for d in sorted({p["date"] for p in hpts}):
        q = [p for p in hpts if p["date"] == d]
        y = np.array([p["y"] for p in q])
        r = y - T.pred(mb, S.mat(q))
        c = np.array([p["C1"] for p in q])
        if c.sum() < 5:
            continue
        b = r[c == 1].mean() - r[c == 0].mean()
        coefs.append(b)
        raw.append(y[c == 1].mean() - y[c == 0].mean())
        print(f"  {d}: cue+={int(c.sum())} residual difference {b:+.4f}  raw difference {raw[-1]:+.4f}")
    coefs = np.array(coefs)
    m, se = coefs.mean(), coefs.std(ddof=1) / math.sqrt(len(coefs))
    tq = stats.t.ppf(0.975, len(coefs) - 1)
    print(f"  equal-date mean residual difference {m:+.4f} log units, 95% t-interval "
          f"{m - tq * se:+.4f} to {m + tq * se:+.4f} ({len(coefs)} dates)")
    b = ms[1][2][-1] / ms[1][1][-1]
    p = np.mean([q["C1"] for q in hpts])
    print("\n## D. Ceiling of the planned score")
    print(f"  frozen cue coefficient b = {b:+.4f}; held cue share p = {p:.3f}; "
          f"largest possible gain p*b^2 = {p * b * b:.6f} (reached only if the true effect equals b)")

    print("\n## C. Proxy check: detrended pitch RMS (deg) in 10 s windows over whole records")
    print("  tag: surface (depth < 10 m) | steep descent or ascent (|v| > 0.8 m/s, depth > 50 m) | "
          "deep level (|v| < 0.2, depth > 300 m)")
    for tag in sorted(set(T.DEV) | set(T.HELD)):
        rec = T.load_prh(a.tags, tag)
        if rec is None:
            continue
        fs, dep, pit = rec["fs"], rec["depth"], rec["pitch"]
        n = int(len(dep) / fs / 10) - 1
        cls = {"s": [], "v": [], "l": []}
        for k in range(1, n):
            ii = T.sl(fs, 10 * k, 10 * k + 10)
            x, dd = pit[ii], dep[ii]
            if not (np.isfinite(x).all() and np.isfinite(dd).all()):
                continue
            kk = np.arange(len(x))
            res = x - np.polyval(np.polyfit(kk, x, 1), kk)
            rms = math.sqrt(float(np.mean(res ** 2)))
            v = (dd[-1] - dd[0]) / 10.0
            md = float(np.mean(dd))
            if md < 10:
                cls["s"].append(rms)
            elif abs(v) > 0.8 and md > 50:
                cls["v"].append(rms)
            elif abs(v) < 0.2 and md > 300:
                cls["l"].append(rms)
        f = lambda z: f"{np.median(z):5.2f} (n={len(z)})" if z else "  nan (n=0)"
        print(f"  {tag}: {f(cls['s'])} | {f(cls['v'])} | {f(cls['l'])}")


if __name__ == "__main__":
    main()
