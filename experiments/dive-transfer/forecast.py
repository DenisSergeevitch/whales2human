"""Run train first. The evaluation accepts only the checked-in Gulf weight."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from records import dives, gulf

LEVELS = ["group", "block", "date", "tag"]


def average(q, cols):
    """Repeated measures collapse in order, renormalizing nonempty units."""
    z = q.groupby(LEVELS)[cols].mean()
    for n in (3, 2, 1):
        z = z.groupby(level=list(range(n))).mean()
    return z


def score(rows, field="bottom", reverse=False):
    out = []
    for _, part in rows[rows.bottom.notna()].groupby(["tag", "piece"], sort=True):
        if reverse:
            part = part.iloc[::-1]
        y = part[field].to_numpy()
        for j in range(2, len(part)):
            past = y[:j]
            m, last = past.mean(), past[-1]
            err, delta = y[j] - m, last - m
            row = part.iloc[j].to_dict()
            row.update(y=y[j], m=m, recent=last, older=past[-2], var=past.var(),
                       middle=np.median(past), C=err * delta, V=delta ** 2,
                       loss=err ** 2)
            if j >= 3:
                row["three"] = past[-3:].mean()
                row["line"] = row["three"] + last - past[-3]
            out.append(row)
    return pd.DataFrame(out)


def fit(q):
    c, v = average(q, ["C", "V"]).mean()
    if v <= 0:
        raise ValueError("no training contrast")
    return float(np.clip(c / v, 0, 1))


def train(folder):
    rows = pd.DataFrame(dives(gulf(folder, replay=True)))
    q = score(rows)
    print(rows.groupby(["reason", "issued"]).size().to_string())
    print(average(q, ["C", "V", "loss"]).to_string())
    print("scored", len(q), "weight", format(fit(q), ".15f"))
    return rows, q


def estimates(q, w):
    """Savings relative to running mean. The sham averages losses, not predictions."""
    x = q.copy()
    for name, forecast in {
        "locked": x.m + w * (x.recent - x.m),
        "half": (x.m + x.recent) / 2,
        "last_only": x.recent,
        "lag2": x.m + w * (x.older - x.m),
        "two": (x.recent + x.older) / 2,
        "median": x.middle,
    }.items():
        x[name] = x.loss - (x.y - forecast) ** 2
    x["sham"] = -w ** 2 * x["var"]
    x["base_mae"] = abs(x.y - x.m)
    x["mae"] = x.base_mae - abs(x.y - x.m - w * (x.recent - x.m))
    np.testing.assert_allclose(x.locked, 2 * w * x.C - w ** 2 * x.V, atol=1e-8, rtol=1e-11)
    if "line" in x:
        x["trend"] = (x.y - x.three) ** 2 - (x.y - x.line) ** 2
    return x


def report(name, x):
    cols = "loss base_mae locked mae C V half last_only lag2 two median sham trend".split()
    print(name, len(x), "scores")
    g = average(x, [c for c in cols if c in x])
    if name != "Japan":
        g.loc["overall"] = g.mean()
    g["limit"] = (2 * g.C / g.V.where(g.V > 0)).clip(lower=0)
    print(g.round(4).to_string())
    fields = ["tag", "group"] if name == "Gulf" else ["tag", "date", "block", "group"]
    for field in fields:
        for k in sorted(x[field].unique()):
            omit = x[x[field] != k]
            if len(omit):
                s = average(omit, ["locked"]).locked
                within = x[x[field] == k]
                gain = average(within, ["locked"]).locked.mean()
                residual = s.round(3).to_dict() if name == "Japan" else round(s.mean(), 3)
                print(field, k, len(within), "gain", round(gain, 3), "without", residual)


def detail(name, x):
    if x.empty:
        print(name, "no scores")
    else:
        print(name, len(x), average(x, ["locked"]).locked.round(4).to_dict())


def challenges(rows, x, w):
    for field in ["maximum", "early"]:
        detail(field, estimates(score(rows, field), w))
    detail("reversed", estimates(score(rows, reverse=True), w))
    for name, mask in [("first six", x.n < 6), ("later", x.n >= 6),
                       ("short interval", x.gap < 600), ("long interval", x.gap >= 600)]:
        detail(name, x[mask])


def transfer(g, d, j):
    """The decision uses only the two Japanese gains at the locked weight."""
    w = float((HERE / "weight.txt").read_text().splitlines()[0])
    q = score(g)
    np.testing.assert_allclose(fit(q), w, rtol=0, atol=1e-13)
    data = {}
    for name, ledger in [("Gulf", g), ("Dominica", d), ("Japan", j)]:
        print(name, ledger.groupby(["reason", "issued"]).size().to_dict())
        x = estimates(score(ledger), w)
        report(name, x)
        challenges(ledger, x, w)
        data[name] = x
    jp = data["Japan"]
    by = average(jp, ["locked", "V"])
    if w <= 0 or len(by) < 2 or jp.groupby("group").size().min() < 2 or by.V.min() <= 0:
        result = "abstain"
    else:
        result = "pass" if by.locked.min() > 0 else "fail"
    print("campaign decision", result)
    detail("without 141", jp[jp.block != "141"])
    for k in ["early"] + sorted(q.group.unique()):
        weight = fit(q[q.n < 6] if k == "early" else q[q.group != k])
        print("train first six" if k == "early" else "train without " + k, round(weight, 6))
        for name in ["Japan", "Dominica"]:
            detail(name, estimates(data[name], weight))
    return w, data


def main(gulf_dir, root, table, jp_dir):
    from records import japan, dominica
    import context
    from check import COUNTS

    clocks = {}
    parts = [list(gulf(gulf_dir, clocks=clocks)), list(dominica(root, table)), list(japan(jp_dir))]
    rows = [pd.DataFrame(dives(p)) for p in parts]
    w, data = transfer(*rows)
    counts = rows[2].groupby(["tag", "piece"]).bottom.count()
    assert counts.groupby(level=0).agg(list).to_dict() == COUNTS
    for name, p in zip(data, parts):
        detail(name + " sustained", estimates(score(pd.DataFrame(dives(p, 300))), w))
    for variant in ["full", "inward"]:
        q = score(pd.DataFrame(dives(japan(jp_dir, variant))))
        detail("Japan " + variant, estimates(q, w))
    d2 = score(pd.DataFrame(dives(dominica(root, table, revised=True))))
    detail("Dominica revised releases", estimates(d2, w))

    print("Exploratory checks")
    context.ordered_japan(rows[2], data["Japan"], jp_dir, w, average)
    context.pressure(parts[2], rows[2], w, score, estimates, average)
    context.reset_gulf(rows[0], data["Gulf"], w, average)
    context.clock_gulf(rows[0], data["Gulf"], clocks, w, average)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "train":
        train(Path(sys.argv[2]))
    elif len(sys.argv) == 6 and sys.argv[1] == "evaluate":
        main(*map(Path, sys.argv[2:]))
    else:
        sys.exit("Use train GULF or evaluate GULF ROOT RETAG JAPAN")
