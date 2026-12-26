"""Cross-date check. Uses only the two supplied derived tables."""

from pathlib import Path
import datetime as dt
import csv, sys
import numpy as np
from scipy.stats import spearmanr


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


args = Path(sys.argv[1])
water = {int(r["hour_since_1900"]): float(r["height_m"]) for r in read(args / "sea.csv")}
rs = read(args / "minutes.csv")
assert len(rs) == len({r["utc"] for r in rs}) == 228
for r in rs:
    h = round(
        (
            dt.datetime.fromisoformat(r["utc"]) - dt.datetime(1900, 1, 1, tzinfo=dt.timezone.utc)
        ).total_seconds()
        / 3600
    )
    r["height"] = np.mean([water.get(h + i, np.nan) for i in (-1, 0, 1)])
    r["day"] = r["utc"][:10]
    for k in ["echo", "direct", "first", "second"]:
        r[k] = float(r[k + "_ratio"] or "nan")
print("windows", len(rs), "height available", sum(np.isfinite(r["height"]) for r in rs))
print("type marks excluded_edge clipped low_core usable eligible_minutes")
for k in ("echo", "direct", "first", "second"):
    print(
        k,
        *[sum(int(r[k + "_" + c]) for r in rs) for c in ("marks", "edge", "clip", "low", "n")],
        sum(np.isfinite(r[k]) for r in rs),
    )


def usable(r):
    return np.isfinite([r["height"], r["echo"], r["direct"]]).all()


dated = {
    day: [r for r in rs if r["day"] == day and usable(r)] for day in sorted({r["day"] for r in rs})
}
days = [day for day in dated if dated[day]]
print(
    "evaluable",
    sum(map(len, dated.values())),
    "days",
    len(days),
    "recording pairs",
    len({r["A"] for r in rs if usable(r)}),
)
if len(days) < 2:
    raise SystemExit("insufficient dates")
w, e, d = np.array(
    [[np.median([r[k] for r in dated[day]]) for day in days] for k in ["height", "echo", "direct"]]
)
mid = (e + d) / 2


def corr(u, v):
    stat = lambda z: spearmanr(u[z], v[z]).statistic
    drop = [stat(np.arange(len(u)) != i) for i in range(len(u))]
    return np.round([stat(slice(None)), min(drop), max(drop)], 5)


print("rho and omission range: echo", *corr(w, e), "direct", *corr(w, d))
print("date n height_m echo direct fixed_accuracy adjusted_accuracy")
acc = []
for i, day in enumerate(days):
    sel = np.arange(len(days)) != i
    x, y = w[sel], mid[sel]
    const = np.median(y)
    slope = (
        np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2) if np.ptp(x) else 0.0
    )
    adj = lambda z: y.mean() + slope * (z - x.mean())
    for r in rs:
        if r["day"] == day and np.isfinite(r["height"]):
            r["fixed"] = const
            r["waves"] = adj(w[i] if "--daily" in sys.argv else r["height"])
    metrics = [
        np.mean([(int(r["echo"] > r[k]) + int(r["direct"] <= r[k])) / 2 for r in dated[day]])
        for k in ("fixed", "waves")
    ]
    acc.append(metrics)
    print(day, len(dated[day]), *np.round([w[i], e[i], d[i], *metrics], 5))
x, y = np.array(acc).T
print(
    "equal date accuracy and change",
    *np.round([x.mean(), y.mean(), (y - x).mean()], 6),
    "improved days",
    sum(y > x),
)
print("scope raw scored fixed_flags wave_flags")


def eligible(r):
    return "fixed" in r and np.isfinite([r["first"], r["second"]]).all()


def flag(r, k):
    return int(max(r["first"], r["second"]) > r[k])


for k in ["all", "1", "0"]:
    rows = [r for r in rs if int(r["raw"]) and k in ["all", r["original"]]]
    keep = [r for r in rows if eligible(r)]
    print(
        k,
        len(rows),
        len(keep),
        *[sum(flag(r, method) for r in keep) for method in ["fixed", "waves"]],
    )
print("case first second fixed_limit adjusted_limit fixed_flag adjusted_flag")
for r in rs:
    if r["priority"] == "1" or r["anomaly"] == "1":
        print(
            r["utc"],
            *np.round([r.get(k, np.nan) for k in ["first", "second", "fixed", "waves"]], 6),
            *[flag(r, k) if eligible(r) else "NA" for k in ["fixed", "waves"]],
        )
