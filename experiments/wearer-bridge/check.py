"""Audit the T-1443 split with the full S19A deployment inventory."""

import csv
import importlib.util
import sys
from collections import Counter
from datetime import datetime
from math import log2
from pathlib import Path
from runpy import run_path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "parent", ROOT / "experiments/heard-type-audit/audit.py"
)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
T = parent.T


def inventory(raw):
    dates, ids, units = {}, {}, {}
    for r in raw:
        tag = r["Tag"]
        day = datetime.strptime(T.norm_date(r["Date"]), "%d-%m-%Y").date().isoformat()
        if dates.setdefault(tag, day) != day:
            raise ValueError(f"two dates for {tag}")
        if r["Focal"] != "1.0":
            continue
        for field, table, skip in [("IDN", ids, {"", "0", "9999"}), ("Unit", units, {"", "ZZZ"})]:
            key = r[field]
            if key not in skip and table.setdefault(tag, key) != key:
                raise ValueError(f"two {field} labels for {tag}")
    with (ROOT / "tools/encounters.csv").open() as f:
        registered = {
            "sw" + v[5:]: r["date"]
            for r in csv.DictReader(f)
            for v in r["views"].split()
            if v.startswith("S19A:")
        }
    if dates != registered:
        raise ValueError("S19A inventory differs from the register")
    return dates, ids, units


def components(dates, *links):
    groups = {day: {day} for day in dates.values()}
    for mapping in links:
        first = {}
        for tag, key in mapping.items():
            day = dates[tag]
            previous = first.setdefault(key, day)
            joined = groups[day] | groups[previous]
            for member in joined:
                groups[member] = joined
    return {tag: tuple(sorted(groups[day])) for tag, day in dates.items()}


def split(cases, mapping):
    return [dict(o, grp=mapping[o["tag"]]) for o in cases]


def forecast(fit, o):
    return [(T.m0(fit[0], o["P"], c), T.m1(*fit, o["P"], o["H"], c)) for c in T.CLASSES]


def compare(name, cases, ids, full, dates):
    fits = {}
    linked = direct = 0
    probabilities = {}
    for o in cases:
        tag, group = o["tag"], o["grp"]
        train = [r for r in cases if r["grp"] != group]
        linked += any(full[r["tag"]] == full[tag] for r in train)
        direct += tag in ids and any(ids.get(r["tag"]) == ids[tag] for r in train)
        if group not in fits:
            fits[group] = T.fit(train, "H")
        pred = forecast(fits[group], o)
        assert pred == forecast(fits[group], dict(o, X="changed", PL="changed"))
        probabilities[tag, o["t"]] = pred[T.CLASSES.index(o["X"])]
    assert len(probabilities) == len(cases)
    loss = [mean(-log2(p) for p in col) for col in zip(*probabilities.values())]
    gain, equal, folds = T.gains(cases, "H")
    assert abs(loss[0] - loss[1] - gain) < 1e-12
    print(
        name,
        len(cases),
        "folds",
        len(folds),
        "linked",
        linked,
        "direct",
        direct,
        "M0 M1 gain equal",
        *(f"{v:.8f}" for v in (*loss, gain, equal)),
    )
    for group, (total, n) in folds.items():
        days = sorted({dates[r["tag"]] for r in cases if r["grp"] == group})
        print("  scored dates", *days, n, f"{total / n:+.7f}")
    drops = [T.gains([r for r in cases if r["grp"] != g], "H")[0] for g in folds]
    largest = max(folds, key=lambda g: folds[g][1])
    print("  without largest", f"{drops[list(folds).index(largest)]:+.7f}")
    print(f"  refit range {min(drops):+.7f} {max(drops):+.7f}")
    return probabilities


def decision(cases):
    gain, _, folds = T.gains(cases, "H")
    p, _ = T.shuffle_p(cases, "H", gain, 2000, 20261222)
    large = [total for total, n in folds.values() if n >= 20]
    positive, big = sum(v > 0 for v in large), len(large)
    subset = [o for o in cases if o["PL"] is not None]
    real = T.gains(subset, "H")[0]
    later = T.gains(subset, "PL")[0]
    verdict = (
        "FAIL"
        if gain <= 0 or p > 0.20
        else (
            "SUPPORT" if p <= 0.05 and positive * 3 >= 2 * big and real > later else "INCONCLUSIVE"
        )
    )
    print(
        f"  p {p:.5f} positive {positive}/{big} matched",
        len(subset),
        f"real {real:+.7f} later {later:+.7f}",
        verdict,
    )


def changes(before, after, dates):
    print("date n changed M0 M1 either, net bits")
    for day in sorted(set(dates.values())):
        block = [k for k in before if dates[k[0]] == day]
        flags = [[abs(a - b) > 1e-12 for a, b in zip(before[k], after[k])] for k in block]
        delta = sum(
            log2(after[k][1] / after[k][0]) - log2(before[k][1] / before[k][0]) for k in block
        )
        print(
            day,
            len(block),
            *(sum(f[i] for f in flags) for i in (0, 1)),
            sum(map(any, flags)),
            f"{delta:+.8f}",
        )


def main(path):
    if not __debug__:
        sys.exit("Run with assertions enabled")
    rows = T.load(path)  # checks the external digest before parsing
    with path.open(encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    dates, ids, units = inventory(raw)
    full = components(dates, ids)
    print("rows, tags, dates", len(raw), len(dates), len(set(dates.values())))
    print("unknown", sorted(dates.keys() - ids.keys()))
    for fold in sorted(set(full.values())):
        print("inventory", *fold)
    original = parent.opportunities(rows)
    cases = parent.corrected(original)
    print("selected", len(original), Counter(reason for o in original for reason in o["why"]))
    assert (len(original), len(cases)) == (155, 145)
    assert round(T.gains(cases, "H")[0], 5) == -0.00207
    old = compare("published", cases, ids, full, dates)
    decision(cases)
    by_day = compare("date", split(cases, dates), ids, full, dates)
    complete = split(cases, full)
    new = compare("complete", complete, ids, full, dates)
    decision(complete)
    print("published to complete")
    changes(old, new, dates)
    print("date to complete")
    changes(by_day, new, dates)
    known = [r for r in complete if r["tag"] in ids]
    compare("known", known, ids, full, dates)
    social = split(known, components(dates, ids, units))
    compare("units", social, ids, full, dates)
    print("Post hoc decisions for sensitivity analyses")
    for label, sample in [("date", split(cases, dates)), ("known", known), ("units", social)]:
        print(label)
        decision(sample)
    scenarios = {}
    for fold in sorted(set(full.values()) - {full["sw103a"]}):
        mapped = dict(full, sw103a=fold)
        scenario = split(cases, mapped)
        scenarios[fold] = T.gains(scenario, "H")[0]
        print("attach 103a to", *fold, f"{scenarios[fold]:+.8f}")
        decision(scenario)
    verify = run_path(str(Path(__file__).with_name("verify.py")))["verify"]
    verify(cases, raw, dates, full, old, new, by_day, scenarios)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
