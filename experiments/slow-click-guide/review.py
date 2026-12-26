"""Post hoc, after the independent review (25 December 2026). Own counting code, does not import rate.py.

    python3 -I experiments/slow-click-guide/review.py

1. The planned score again, with its week-bootstrap range (a second count of the deciding range).
2. The same after window against an earlier baseline: the 20 s that end 20 s before the first slow click
   (bins b-7..b-4), because the review found the planned baseline (bins b-3..b) raised by +7.2%.
3. Inside the bout against after its last slow click, as a difference with one joint week bootstrap.
Test years 2022 and 2024-25, 200 random times per case, seed 99."""
import csv
import math
from pathlib import Path

import numpy as np

T = Path(__file__).resolve().parent.parent / "slow-listeners"


def week(rec):
    s = rec.split(".")[1]
    m = np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}").astype("datetime64[m]").astype(int)
    return int(m) // 10080


def rows(rng, shift=0):
    out = []
    for y in (2022, 2024):
        sec = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(T / f"{y}-recordings.csv"))}
        bo = {}
        for r in csv.DictReader(open(T / f"{y}-bouts.csv")):
            bo.setdefault(r["recording"], []).append((float(r["begin"]), float(r["end"]), float(r["gap"])))
        li = {}
        for r in csv.DictReader(open(T / f"{y}-listeners.csv")):
            if r["who"] == "listener":
                li.setdefault(r["recording"], []).append(np.array([int(c, 36) for c in r["clicks_in_5s"]], float))
        for rec, bl in bo.items():
            prev = None
            for t0, end, gap in sorted(bl):
                good = (prev is None or t0 - prev > 90) and 60 <= t0 <= sec[rec] - 60
                prev = t0
                if not good:
                    continue
                for n in li.get(rec, []):
                    def three(t):
                        a = math.ceil((t + gap + 2.7) / 5) + shift
                        b = math.floor(t / 5) - 1
                        if b - 7 < 0 or a + 3 >= len(n):
                            return None
                        return n[a:a + 4].sum(), n[b - 3:b + 1].sum(), n[b - 7:b - 3].sum()
                    c = three(t0)
                    if c is None:
                        continue
                    r = np.zeros(3)
                    k = 0
                    while k < 200:
                        d = three(rng.uniform(60, sec[rec] - 60))
                        if d is not None:
                            r += d
                            k += 1
                    inside = 5 * (math.ceil((t0 + gap + 2.7) / 5) + shift) + 20 <= end
                    beyond = 5 * (math.ceil((t0 + gap + 2.7) / 5) + shift) >= end + 2.5
                    out.append((week(rec), *c, *(r / k), inside, beyond))
    return np.array(out)


def boot(x, cols, k):
    """E for each bootstrap draw k (week indices), columns: after, before, chance after, chance before"""
    u, i = np.unique(x[:, 0], return_inverse=True)
    S = np.stack([np.bincount(i, x[:, c], minlength=len(u)) for c in cols])
    s = S[:, k].sum(2) if k is not None else S.sum(1)
    return (s[0] / s[1]) / (s[2] / s[3]) - 1


def show(label, x, cols, k):
    e = boot(x, cols, None)
    lo, hi = np.percentile(boot(x, cols, k), [2.5, 97.5])
    print(f"{label:58s} E {e:+.3f} [{lo:+.3f}, {hi:+.3f}]  {len(x)} cases")


def main():
    rng = np.random.default_rng(99)
    x = rows(rng)
    nw = len(np.unique(x[:, 0]))
    k = np.random.default_rng(0).integers(0, nw, (4000, nw))
    print(f"test years: {len(x)} cases (those with 40 s of bins before the onset), {nw} weeks")
    show("1. planned: after vs the 20 s before the first slow click", x, (1, 2, 4, 5), k)
    show("2. after vs the 20 s that end 20 s before the first slow click", x, (1, 3, 4, 6), k)
    show("   the 20 s before onset vs the 20 s before that", x, (2, 3, 5, 6), k)
    print("3. inside the bout minus after its last slow click, joint week bootstrap, planned baseline")
    for s in (4, 8, 12):
        y = rows(rng, s)
        uw, iw = np.unique(y[:, 0], return_inverse=True)
        kk = np.random.default_rng(0).integers(0, len(uw), (4000, len(uw)))
        d = []
        for m in (y[:, 7] == 1, y[:, 8] == 1):
            z = y.copy()
            z[~m, 1:7] = 0                  # keep every week in the index, zero cases of the other group
            S = np.stack([np.bincount(iw, z[:, c], minlength=len(uw)) for c in (1, 2, 4, 5)])
            sd = S[:, kk].sum(2)
            with np.errstate(divide="ignore", invalid="ignore"):
                d.append(((sd[0] / sd[1]) / (sd[2] / sd[3]) - 1, (S.sum(1)[0] / S.sum(1)[1]) / (S.sum(1)[2] / S.sum(1)[3]) - 1, m.sum()))
        diff = d[0][0] - d[1][0]
        diff = diff[np.isfinite(diff)]
        lo, hi = np.percentile(diff, [2.5, 97.5])
        print(f"   +{5 * s:>2d} s: inside {d[0][1]:+.3f} ({d[0][2]} cases), after {d[1][1]:+.3f} ({d[1][2]} cases), "
              f"difference {d[0][1] - d[1][1]:+.3f} [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
