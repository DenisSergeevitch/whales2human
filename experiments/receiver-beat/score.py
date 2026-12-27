"""T-4028. Score the frozen forecast, then ask what the other array saw."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from directions import FS, load_clicks
from issues import OWN, SHARED, events

MODELS = {"B": OWN, "H": OWN + SHARED}
for extra in ["C", "early", "late", "G", "GC"]:
    MODELS[extra] = MODELS["H"] + (["G", "C"] if extra == "GC" else [extra])


def write(path, rows):
    if not rows:
        raise ValueError(f"No cases for {path.name}")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def collect(folder):
    status, pairs, _ = sources.inventory(folder)
    by_split, paired = defaultdict(list), {}
    for unit in sources.UNITS:
        views = sorted(v for v, s in status.items() if v.unit == unit and s in ("train","test","audit"))
        data = load_clicks(folder / (unit + ".parquet"), [v.stamp for v in views])
        c = Counter()
        for v in views:
            label = status[v]
            raw = data[v.stamp]
            if label == "audit":
                paired[v] = raw
                continue
            by_split[label].extend(events(v, raw, c))
        print(unit, *[f"{k}={c[k]}" for k in sorted(c)], flush=True)
    for side in (0, 1):
        c = Counter()
        for pair in sorted(pairs):
            v, w = pair[side], pair[1 - side]
            by_split["audit"].extend(events(v, paired[v], c, (w, paired[w])))
        print("audit", sources.UNITS[side], *[f"{k}={c[k]}" for k in sorted(c)], flush=True)
    return by_split


def matrix(rows, names):
    return np.array([[x[k] for k in names] for x in rows], float)


def sigmoid(a):
    return np.exp(-np.logaddexp(0, -a))


def fit(train, test, names):
    x, z = matrix(train, names), matrix(test, names)
    y = np.array([r["y"] for r in train])
    if len(set(y)) != 2:
        raise ValueError("Both classes required")
    mean, std = x.mean(axis=0), x.std(axis=0)
    std[np.ptp(x, axis=0) == 0] = 1.
    x = np.column_stack((np.ones(len(x)), (x - mean) / std))
    z = np.column_stack((np.ones(len(z)), (z - mean) / std))
    penalty = np.diag([0.] + [10.] * len(names))
    b = np.zeros(x.shape[1])
    for _ in range(100):
        p = sigmoid(x @ b)
        grad = x.T @ (p - y) + penalty @ b
        if np.max(abs(grad)) < 1e-8:
            return sigmoid(z @ b), b[-1] / std[-1]
        hessian = (x.T * (p * (1 - p))) @ x + penalty
        b -= np.linalg.solve(hessian, grad)
    raise ValueError("Fit did not converge")


def monday(day):
    d = datetime.strptime(day, "%Y%m%d")
    return (d - timedelta(days=d.weekday())).strftime("%Y%m%d")


def blocks(labels, values):
    return {k: values[labels == k] for k in sorted(set(labels))}


def bootstrap(weeks):
    totals = np.array([x.sum() for x in weeks.values()])
    sizes = np.array([len(x) for x in weeks.values()])
    rng = np.random.default_rng(27122026)
    draws = rng.integers(len(sizes), size=(9999, len(sizes)))
    gains = totals[draws].sum(1) / sizes[draws].sum(1)
    return np.quantile(gains, [.025, .975])


def cases(label, rows):
    for c in (0, 1):
        group = [r for r in rows if r["C"] == c]
        print(label, "C", c, "n", len(group), "on", sum(r["y"] for r in group),
              "files", len({(r["unit"], r["stamp"]) for r in group}),
              "dates", len({r["stamp"][:8] for r in group}))


def evaluate(train, test):
    cases("train", train)
    cases("test", test)
    y = np.array([r["y"] for r in test])
    cue = np.array([r["C"] for r in test], bool)
    dates = np.array([r["stamp"][:8] for r in test])
    week = np.array([monday(k) for k in dates])
    forecasts, losses, slopes = {}, {}, {}
    print("model  Brier  H-minus-model  errors  last_slope")
    for model, names in MODELS.items():
        p, beta = fit(train, test, names)
        forecasts[model], slopes[model] = p, beta
        losses[model] = (y - p)**2
        for r, prob in zip(test, p):
            r["prob_" + model] = prob
    for model in MODELS:
        gain = losses["H"] - losses[model]
        errors = np.count_nonzero((forecasts[model] >= .5) != y)
        print(f"{model:5} {losses[model].mean():.9f} {gain.mean():+.9f} "
              f"{errors} {slopes[model]:+.7f}")

    gain = losses["H"] - losses["C"]
    days, weeks = blocks(dates, gain), blocks(week, gain)
    lo, hi = bootstrap(weeks)
    equal = np.mean([x.mean() for x in days.values()])
    omitted = {k: gain[dates != k].mean() for k in days if len(days[k]) < len(gain)}
    print(f"gain {gain.mean():+.9f} interval {lo:+.9f} {hi:+.9f} "
          f"equal_date {equal:+.9f} weeks {len(weeks)} dates {len(days)}")
    if omitted:
        print(f"omit_date {min(omitted.values()):+.9f} {max(omitted.values()):+.9f}")
    print("corrected", sum(((forecasts["H"] >= .5) != y) & ((forecasts["C"] >= .5) == y)),
          "introduced", sum(((forecasts["H"] >= .5) == y) & ((forecasts["C"] >= .5) != y)))
    print("G-minus-GC", f"{(losses['G'] - losses['GC']).mean():+.9f}")
    supported = (min(len(train), len(test)) >= 200 and len(set(y)) == 2 and
                 cue.sum() >= 20 and len(set(dates[cue])) >= 5 and len(weeks) >= 8)
    strong = gain.mean() >= .001 and slopes["C"] > 0
    guards = (lo > 0 and min(omitted.values(), default=0) > 0 and equal > 0 and
              all(losses["C"].mean() < losses[k].mean() for k in ("early", "late")))
    print("decision", "insufficient" if not supported else "retire" if not strong
          else "candidate" if guards else "inconclusive")

    def part(label, mask):
        print(label, int(mask.sum()), int(cue[mask].sum()), int(y[mask].sum()),
              int(y[mask & cue].sum()), f"{losses['H'][mask].mean():.8f}",
              f"{losses['C'][mask].mean():.8f}", f"{gain[mask].mean():+.8f}")

    print("subset n C y Cy H H+C gain")
    unit = np.array([r["unit"] for r in test])
    for u in sorted(set(unit)):
        part(u, unit == u)
    files = np.array([r["unit"] + "/" + r["stamp"] for r in test])
    busiest = Counter(files)
    drop = min(busiest, key=lambda x: (-busiest[x], x))
    part("omit_" + drop, files != drop)
    subsets = {
        "sperm": np.array([r["kind"] == "sperm" for r in test]),
        "30deg": np.array([r["nearest"] >= 30 for r in test]),
        "whole_second": np.array([whole_second(r) for r in test]),
    }
    for label, mask in subsets.items():
        if mask.any():
            part(label, mask)
        else:
            print(label, "empty")
    for k in weeks:
        part("week_" + k, week == k)
    for k in days:
        part(k, dates == k)


def whole_second(r):
    # ceil(issue + 10ms) in file seconds, strictly earlier than the lower hit bound.
    t5 = 5 * (r["b"] + 160) + 8 * r["p"]
    return (t5 + 5 * FS - 1) // (5 * FS) * 5 * FS < 5 * r["b"] + 9 * r["p"]


def report_audit(rows):
    cases("audit", rows)
    print("audit C n linked anchor_seen first before after minus plus multi on both wa close reverse")
    for label in ["all"] + sorted({r["stamp"][:8] for r in rows}):
        for c in (0,1):
            a = [r for r in rows if r["C"] == c and label in ("all", r["stamp"][:8])]
            if a:
                print(label, c, len(a),
                      *(sum(r[k] > 0 for r in a)
                        for k in ("linked","anchor_seen","first","before","after","minus","plus")),
                      sum(r["first"] > 1 for r in a), sum(r["y"] and r["first"] for r in a),
                      *(sum(r[k] > 0 for r in a)
                        for k in ("both","wa","projected_close","reverse")))


def main(folder):
    sources.verify(folder)
    parts = collect(folder)
    train, test, audit = (parts[name] for name in ("train", "test", "audit"))
    evaluate(train, test)
    for name in ("train", "test", "audit"):
        write(folder / (name + ".csv"), parts[name])
    clean = [r for r in train if not r["shared"]]
    subset = [r for r in test if not r["shared"]]
    y = np.array([r["y"] for r in subset])
    err = [np.mean((fit(clean, subset, MODELS[k])[0] - y)**2) for k in ("H","C")]
    print(f"no_shared_Blake {len(clean)} train {len(subset)} test "
          f"{err[0]:.9f} {err[1]:.9f} {err[0] - err[1]:+.9f}")
    report_audit(audit)


if __name__ == "__main__":
    main(sources.external(sys.argv[1]))
