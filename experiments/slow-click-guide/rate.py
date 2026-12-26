"""Listener click count in T-1439's 20-s window after the second slow click, on T-2038's AEON tables.

    python3 -I experiments/slow-click-guide/rate.py

Reads experiments/slow-listeners/{2022,2023,2024}-{bouts,listeners,recordings}.csv. Rules: plan.md in this folder."""
import csv
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TAB = HERE.parent / "slow-listeners"
BIN, WINDOW, QUIET, LAG, DRAWS = 5, 60, 90, 2.7, 200
HALF = -0.152 / 0.81 / 2          # half of T-1439's post hoc causal size
FROZEN = -0.046 / 0.81


def week(name):
    d, t = re.search(r"(\d{8})T(\d{6})", name).groups()
    m = int(np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{t[:2]}:{t[2:4]}").astype("datetime64[m]").astype(int))
    return m // 10080


def load(year):
    sec = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(TAB / f"{year}-recordings.csv"))}
    bouts = {}
    for r in csv.DictReader(open(TAB / f"{year}-bouts.csv")):
        bouts.setdefault(r["recording"], []).append((float(r["begin"]), float(r["end"]), float(r["gap"])))
    lis = {}
    for r in csv.DictReader(open(TAB / f"{year}-listeners.csv")):
        if r["who"] == "listener":
            lis.setdefault(r["recording"], []).append(np.array([int(c, 36) for c in r["clicks_in_5s"]], float))
    return sec, bouts, lis


def windows(t0, gap, shift=0):
    a = math.ceil((t0 + gap + LAG) / BIN) + shift
    b = math.floor(t0 / BIN) - 1
    return a, b


def counts(n, t0, gap, shift=0):
    a, b = windows(t0, gap, shift)
    if b - 3 < 0 or a + 3 >= len(n):
        return None
    return n[a:a + 4].sum(), n[b - 3:b + 1].sum(), n[b]


def cases(year, rng, shift=0, active=False, away=False):
    sec, bouts, lis = load(year)
    out, dropped = [], 0
    for name, bl in bouts.items():
        last = -1e9
        for t0, end, gap in sorted(bl):
            ok = t0 - last > QUIET and WINDOW <= t0 <= sec[name] - WINDOW
            last = t0
            if not ok:
                continue
            for n in lis.get(name, []):
                c = counts(n, t0, gap, shift)
                if c is None or (active and c[2] < 2):
                    dropped += 1
                    continue
                cA, cB, k, tries = 0.0, 0.0, 0, 0
                limit = 2000 if (away or active) else DRAWS
                while k < DRAWS and tries < limit:
                    tries += 1
                    u = rng.uniform(WINDOW, sec[name] - WINDOW)
                    if away and any(u - 20 < e and b0 < u + 45 for b0, e, _ in bl):
                        continue
                    d = counts(n, u, gap, shift)
                    if d is None or (active and d[2] < 2):
                        continue
                    cA += d[0]
                    cB += d[1]
                    k += 1
                need = 50 if away else (20 if active else 1)
                if k < need:
                    dropped += 1
                    continue
                out.append((week(name), c[0], c[1], cA / k, cB / k, 0.075 / gap))
    return np.array(out).reshape(-1, 6), dropped


def score(x, reps=4000):
    wk, A, B, cA, cB, mask = x.T
    E = (A.sum() / B.sum()) / (cA.sum() / cB.sum()) - 1
    D = np.mean((A - B) - (cA - cB)) / 20
    u, i = np.unique(wk, return_inverse=True)
    S = np.stack([np.bincount(i, v) for v in (A, B, cA, cB, (A - B) - (cA - cB), np.ones(len(A)))])
    k = np.random.default_rng(0).integers(0, len(u), (reps, len(u)))
    s = S[:, k].sum(2)
    e = (s[0] / s[1]) / (s[2] / s[3]) - 1
    d = s[4] / s[5] / 20
    return E, np.percentile(e, [2.5, 97.5]), D, np.percentile(d, [2.5, 97.5]), len(u), mask.mean(), A.sum() / len(A) / 20, B.sum() / len(A) / 20


def line(label, x, dropped=None):
    if len(x) == 0:
        print(f"{label:46s} no cases")
        return None
    E, ei, D, di, w, m, ra, rb = score(x)
    extra = f", {dropped} dropped" if dropped else ""
    print(f"{label:46s} E {E:+.3f} [{ei[0]:+.3f}, {ei[1]:+.3f}]  D {D:+.3f} clicks/s [{di[0]:+.3f}, {di[1]:+.3f}]  "
          f"{len(x)} cases, {w} weeks{extra}. Before {rb:.3f}, after {ra:.3f} clicks/s; masking allowance {m:.3f}")
    return E, ei


def main():
    rng = np.random.default_rng(20261225)
    data = {y: cases(y, rng) for y in (2022, 2023, 2024)}
    for y in data:
        print(y, "cases", len(data[y][0]), "dropped", data[y][1])
    test = np.vstack([data[2022][0], data[2024][0]])
    print()
    print("PRIMARY: test years 2022 and 2024-25, 20 s from t1 + 2.7 s")
    E, ei = line("  all listeners", test)
    if ei[0] > HALF:
        verdict = "THE NORWEGIAN SIZE DOES NOT TRANSFER (lower end above -9.4%)"
    elif ei[1] < 0 and E <= HALF:
        verdict = "A DROP OF THE NORWEGIAN SIZE IS SEEN"
    else:
        verdict = "UNDECIDED"
    print(f"  -> {verdict}. T-1439 causal size {2 * HALF:+.3f}, half {HALF:+.3f}, frozen size {FROZEN:+.3f}")
    print()
    print("Without a vote")
    line("  2023, development year of T-2038", data[2023][0])
    line("  all three years", np.vstack([test, data[2023][0]]))
    line("  2022", data[2022][0])
    line("  2024-25", data[2024][0])
    wk = test[:, 0]
    u, c = np.unique(wk, return_counts=True)
    top = u[c.argmax()]
    line(f"  test years without the heaviest week ({c.max()} cases)", test[wk != top])
    print(f"  test years, E plus masking allowance            {E + test[:, 5].mean():+.3f}")
    rng = np.random.default_rng(20261226)
    for label, kw in (("  active listeners (>=2 clicks in last bin)", dict(active=True)),
                      ("  random times away from bouts", dict(away=True)),
                      ("  window 20 s later", dict(shift=4)),
                      ("  window 40 s later", dict(shift=8))):
        parts = [cases(y, rng, **kw) for y in (2022, 2024)]
        line(label, np.vstack([p[0] for p in parts]), sum(p[1] for p in parts))


if __name__ == "__main__":
    main()
