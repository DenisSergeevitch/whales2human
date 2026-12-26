"""Audit the two uses of A continuation in T-949. See plan.md."""

import argparse
import math
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catch_up_forecast as forecast

ARMS = ("published", "strict", "ends", "running", "both", "shift")
DOMINANT = "2015-03-02"


def prefix(clicks, t, origin, unit):
    """Last visible click per row. Older than 60 s cannot change any column."""
    left = bisect_right(clicks, (t - 60 * unit, math.inf))
    right = bisect_right(clicks, (t, math.inf))
    latest = {row: time for time, row in clicks[left:right]}
    ends = [x for x in latest.values() if t - x > unit // 4]
    age = t - max(ends, default=origin)
    band = tuple(
        int(age <= hi and age > lo and t - age > origin)
        for lo, hi in zip(
            (0, unit // 4, 2 * unit, 4 * unit),
            (unit // 4, 2 * unit, 4 * unit, 8 * unit),
        )
    )
    before = int(any(t - 2 * unit < x <= origin for x in ends))
    older = math.log1p(sum(x <= t - 2 * unit for x in ends))
    return band + (before, older), int(len(ends) != len(latest))


def features(tag, clicks, origin, elapsed):
    t = origin + elapsed - 1
    u = tag.oc.U
    exact = tag.cov(t, origin)
    ends, running = prefix(clicks, t, origin, u)
    shifted, _ = prefix(clicks, t - 10 * u, origin - 10 * u, u)
    both = ends + (exact[6], running, exact[8])
    return (
        tag.cov(t + 1, origin),
        exact,
        ends + exact[6:],
        exact[:7] + (running, exact[8]),
        both,
        shifted[:5] + both[5:],
    )


def verify_cutoffs(group, own, cu, oc):
    """Replace the suffix at every May return, leaving membership fixed."""
    _, _, waits, _, context = group
    tags = cu.tags_from(oc, context, own)
    checked = 0
    for wait in waits:
        if not wait["event"]:
            continue
        name, origin, elapsed = wait["tag"], wait["E"], wait["L"]
        t = origin + elapsed
        calls = [r for r in context[name]["group"] if r["focal"] == 0 and r["complete"]]
        clicks = sorted((x, r["line"]) for r in calls for x in r["clicks"])
        truncated = [(x, line) for x, line in clicks if x < t]
        truncated.extend([(t, -1), (t + 1, -1)])
        altered = [
            (r["start"], min(r["end"], t), None) for r in calls if r["start"] < t
        ]
        altered.append((t, t + 1, None))
        history = [x for x in own[name] if x < t] + [t, t + 1]
        changed = cu.Tag(oc, altered, history)
        assert (
            features(tags[name], clicks, origin, elapsed)[4:]
            == features(changed, truncated, origin, elapsed)[4:]
        )
        checked += 1
    print("unchanged May returns", checked)


def designs(group, own, cu, oc):
    rows, flags, waits, why, context = group
    print(len(rows), "rows,", len(flags), "flags,", dict(why))
    tags = cu.tags_from(oc, context, own)
    clicks = {
        name: sorted(
            (x, r["line"])
            for r in c["group"]
            if r["focal"] == 0 and r["complete"]
            for x in r["clicks"]
        )
        for name, c in context.items()
    }
    risk = oc.risk_sets(waits)
    data = {arm: [] for arm in ARMS}
    cases = []
    changes = Counter()
    for i, rivals, elapsed in risk:
        iv = waits[i]
        name, date = iv["tag"], iv["date"]
        cases.append((name, iv["line"], iv["target"]))
        vectors = [
            features(tags[name], clicks[name], waits[j]["E"], elapsed) for j in rivals
        ]
        pos = rivals.index(i)
        for j, (published, exact, _, _, both, _) in enumerate(vectors):
            for level in ("all", "event") if j == pos else ("all",):
                changes[date, level, "n"] += 1
                changes[date, level, "tie"] += published != exact
                changes[date, level, "bands"] += both[:5] != exact[:5]
                changes[date, level, "activity"] += both[5] != exact[5]
                changes[date, level, "run"] += both[7] != exact[7]
        for arm, x in zip(ARMS, zip(*vectors)):
            data[arm].append((date, x, pos))
    print("date level n cutoff bands activity running")
    for date, level in sorted({k[:2] for k in changes}):
        print(
            date,
            level,
            *(
                changes[date, level, k]
                for k in ("n", "tie", "bands", "activity", "run")
            ),
        )
    return data, cases


def score(oc, train, test, omit):
    def fit(cols):
        C = forecast.comp(oc, train, cols)
        beta = oc.fit_w([c for c in C if c[0] != omit])
        return forecast.logp(forecast.comp(oc, test, cols), beta)

    base, full = fit(forecast.BASE), fit(forecast.BANDS)
    return [(date, b, k) for (date, b), (_, k) in zip(base, full)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", action="store_true", help="print all return scores")
    args = parser.parse_args()
    cu, may, oc = forecast.load(args.data)
    groups, own, _ = cu.cohorts(may, oc, args.data)
    train, _ = designs(groups["S19A"], own, cu, oc)
    test, cases = designs(groups["S04"], own, cu, oc)
    assert len(train["both"]) == 959 and len(cases) == 234
    verify_cutoffs(groups["S04"], own, cu, oc)
    print("training arm date n base full gain losses ties")
    gains = {}
    for omit in (None, DOMINANT):
        for arm in ARMS:
            result = score(oc, train[arm], test[arm], omit)
            for day in ("2018-05-20", "2018-05-23", "all"):
                subset = [(b, k) for d, b, k in result if day in (d, "all")]
                gain = mean(k - b for b, k in subset)
                gains[omit, arm, day] = gain
                print(
                    "omit" if omit else "all",
                    arm,
                    day,
                    len(subset),
                    *(
                        f"{v:.9f}"
                        for v in (
                            mean(b for b, k in subset),
                            mean(k for b, k in subset),
                            gain,
                        )
                    ),
                    sum(k < b for b, k in subset),
                    sum(k == b for b, k in subset),
                )
            if omit is None and arm == "published":
                assert round(gain, 6) == 0.010024
            if args.cases:
                for (tag, origin, target), (date, b, k) in zip(cases, result):
                    print("case", omit, arm, date, tag, origin, target, b, k, k - b)
    print(
        "passes",
        all(
            gains[None, "both", d] > max(0, gains[None, "shift", d])
            for d in ("2018-05-20", "2018-05-23")
        ),
    )


if __name__ == "__main__":
    main()
