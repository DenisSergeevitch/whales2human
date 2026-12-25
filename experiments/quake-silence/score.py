"""Clicks after an earthquake against clicks after made-up times. Every rule is in plan.md.

    python3 -I score.py counts WORK     how many times pass, and how clicks change after made-up times only
    python3 -I score.py trial  WORK     false alarms and power, from made-up times only
    python3 -I score.py score  WORK     the one planned score
    python3 -I score.py made           made-up tables, no data
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quake import lively5  # noqa: E402

HALF, SHIP, LEAST = .5, .68, .85    # left of intense hunting under sonar (Miller et al. 2022), of clicks as a ship came (Azzara et al. 2013); smallest fall we call one
STRONG = 36.0                   # raw dB in 50 to 500 Hz
DRAWS = 4000


def table(path):
    return {r["id"] + r["site"]: r for r in csv.DictReader(open(path))}


def region(r):
    return "hawaii" if r["site"] == "hawaii" else "marianas"


def usable(work):
    b, low = table(work / "before.csv"), table(work / "low.csv")
    return [dict(b[k], key=k, peak50=float(low[k]["peak50"]), base50=float(low[k]["base50"]), jump=float(low[k]["peak"]) - float(low[k]["base"]))
            for k in b if lively5(b[k])]


def change(b, a, first=False):
    """log of the rate after over the rate before; None with too little sound"""
    n, s = (a["sounds60"], a["seconds60"]) if first else (a["sounds"], a["seconds"])
    if not (s or "").isdigit() or int(s) < (30 if first else 100):
        return None
    return float(np.log((int(n) / int(s) + .05) / (int(b["sounds"]) / int(b["seconds"]) + .05)))


def pool(rows):
    """rows of (region, quake?, day, change): one value per region, kind and day"""
    d = {}
    for g, q, day, x in rows:
        d.setdefault((g, bool(q), day), []).append(x)
    return [(g, q, float(np.mean(v))) for (g, q, _), v in d.items()]


def differ(g, q, x):
    top = low = 0.
    for r in np.unique(g):
        a, b = x[(g == r) & q], x[(g == r) & ~q]
        if len(a) and len(b):
            w = len(a) * len(b) / (len(a) + len(b))
            top, low = top + w * (a.mean() - b.mean()), low + w
    return top / low if low else np.nan


def result(rows, seed=1, draws=DRAWS):
    """difference in log rate, its 95% interval from drawing days again, and p from dealing the kinds anew inside each region"""
    u = pool(rows)
    g, q, x = np.array([a[0] for a in u]), np.array([a[1] for a in u]), np.array([a[2] for a in u])
    rng, d = np.random.default_rng(seed), differ(g, q, x)
    cells = [np.flatnonzero((g == r) & (q == k)) for r in np.unique(g) for k in (True, False)]
    cells = [c for c in cells if len(c)]
    boot = [differ(g[i], q[i], x[i]) for i in (np.concatenate([rng.choice(c, len(c)) for c in cells]) for _ in range(draws))]
    null = []
    for _ in range(draws):
        z = q.copy()
        for r in np.unique(g):
            k = np.flatnonzero(g == r)
            z[k] = q[rng.permutation(k)]
        null.append(differ(g, z, x))
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    p = (1 + (np.abs(null) >= abs(d) - 1e-12).sum()) / (1 + draws)
    return dict(n=int(q.sum()), m=int((~q).sum()), d=d, lo=lo, hi=hi, p=p)


def verdict(r):
    fall = r["hi"] < 0 and r["p"] <= .05 and r["d"] <= np.log(LEAST)
    out = r["lo"] > np.log(HALF)
    return "fall" if fall else "halving excluded" if out else "undecided"


def show(name, r):
    print(f"{name:42s} days {r['n']:3d} against {r['m']:3d}  rate x {np.exp(r['d']):.2f} ({np.exp(r['lo']):.2f} to {np.exp(r['hi']):.2f})  p {r['p']:.3f}  {verdict(r)}")


def rows_of(use, a, keep=lambda r: True, first=False):
    out = []
    for b in use:
        if (b["kind"] == "quake" and not keep(b)) or b["key"] not in a:
            continue
        x = change(b, a[b["key"]], first)
        if x is not None:
            out.append((region(b), b["kind"] == "quake", b["utc"][:10], x))
    return out


def counts(work):
    use = usable(work)
    for g in ("hawaii", "marianas"):
        for k in ("quake", "made-up"):
            r = [b for b in use if region(b) == g and b["kind"] == k]
            print(g, k, len(r), "days", len({b["utc"][:10] for b in r}), "strong", sum(b["peak50"] >= STRONG for b in r) if k == "quake" else "-",
                  "clicks a second before (median)", round(float(np.median([int(b["sounds"]) / int(b["seconds"]) for b in r])), 2) if r else "-")


def trial(work):
    """made-up times only: some of them play earthquakes"""
    use, a = [b for b in usable(work) if b["kind"] == "made-up"], table(work / "after.csv")
    real = [b for b in usable(work) if b["kind"] == "quake"]
    base = rows_of(use, a)
    x = [r[3] for r in base]
    print("change after made-up times: n", len(x), "mean", round(float(np.mean(x)), 2), "sd", round(float(np.std(x, ddof=1)), 2))
    for name, keep in (("all", lambda b: True), ("strong", lambda b: b["peak50"] >= STRONG)):
        want = {g: len({b["utc"][:10] for b in real if keep(b) and region(b) == g}) for g in ("hawaii", "marianas")}
        for left, share, label in ((1, 1, "no effect"), (.8, 1, "all whales 20% fewer clicks"), (SHIP, 1, "32% fewer"), (.5, 1, "half"), (.05, .4, "silence after 4 in 10")):
            rng, v = np.random.default_rng(7), []
            for k in range(400):
                rows = [list(r) for r in base]
                for g, n in want.items():
                    i = [j for j, r in enumerate(rows) if r[0] == g]
                    for j in rng.choice(i, min(n, len(i) // 2), replace=False):
                        rows[j][1] = True
                        if rng.random() < share:
                            rows[j][3] += np.log(left)
                v.append(verdict(result(rows, k, 400)))
            print(f"{name:7s}{label:30s}", {w: round(v.count(w) / 400, 3) for w in ("fall", "halving excluded", "undecided")}, want)


def score(work):
    use, a = usable(work), table(work / "after.csv")
    strong = lambda b: b["peak50"] >= STRONG
    show("MAIN all heard, 5 minutes", result(rows_of(use, a)))
    show("the strong ones, 5 minutes", result(rows_of(use, a, strong)))
    show("second measure: all heard, first minute", result(rows_of(use, a, first=True)))
    print("described only:")
    show("strong, first minute", result(rows_of(use, a, strong, True)))
    show("weaker only, 5 minutes", result(rows_of(use, a, lambda b: not strong(b))))
    for g in ("hawaii", "marianas"):
        show(g + ", all heard, 5 minutes", result([r for r in rows_of(use, a) if r[0] == g]))
    print("\nkind site utc jump level50 clicks/s before, after, first minute, log change")
    for b in sorted(use, key=lambda b: (b["kind"], b["site"], b["utc"])):
        c = a.get(b["key"])
        if b["kind"] == "quake":
            rate = lambda n, s: f"{int(n) / int(s):.2f}" if (s or "").isdigit() and int(s) else "-"
            x = change(b, c) if c else None
            print(b["site"], b["utc"][:19], b["id"], f"{b['jump']:.0f} {b['peak50']:.0f}", rate(b["sounds"], b["seconds"]), *((rate(c["sounds"], c["seconds"]), rate(c["sounds60"], c["seconds60"])) if c else ("-", "-")),
                  "too little sound" if x is None else f"{x:+.2f}")


def made():
    rng = np.random.default_rng(3)
    for left in (1, .8, .68, .5):
        v = []
        for k in range(200):
            rows = [("marianas", i < 12, str(i), rng.normal(0, .35) + (np.log(left) if i < 12 else 0)) for i in range(60)]
            rows += [("hawaii", i < 8, str(i), rng.normal(-.1, .5) + (np.log(left) if i < 8 else 0)) for i in range(30)]
            v.append(verdict(result(rows, k, 300)))
        print("rate x", left, {w: v.count(w) / 200 for w in sorted(set(v))})


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "made":
        made()
    elif len(sys.argv) == 3:
        dict(counts=counts, trial=trial, score=score)[sys.argv[1]](Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
