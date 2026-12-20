"""Join only the already frozen return deadlines to scored arrivals."""

import sys
from pathlib import Path
from statistics import median

from localcounts import disjoint
from tally import key, records

TOL = 1e-9
RULES = ("all_50", "two_50", "one_50", "all_0", "two_0", "one_0")


def describe(r):
    b = tuple(map(int, r["b"].split()))
    a = int(r["a"].split()[-1]) - b[-1]
    p = median(b[j + 1] - b[j] for j in range(3))
    scale = 100000
    issue = 0.75 * p + 5000
    predictions = (p, p + (2 * a - p) / 20, b[3] - b[2])
    assert p / scale == float(r["period"])
    assert abs(issue / scale - float(r["issue_after_b4"])) < TOL
    out = {**r, "since_cue": (issue - a) / scale, "after": [(x - issue) / scale for x in predictions]}
    return out


def scored(r, target):
    result = dict(r)
    observed = (int(target["next"]) - int(r["b"].split()[-1])) / 100000 - float(r["issue_after_b4"])
    assert (
        observed > 0 and abs(observed - float(target["observed_ms"]) / 1000 + float(r["issue_after_b4"])) < TOL
    )
    factor = 1 + (1440 * 25 / 1425) / 1510
    for rule in RULES:
        result[rule] = factor * (float(r[rule]) - observed)
    result["lead"] = observed
    result["win"] = float(target["gain_ms"]) > 0
    return result


def summary(rows, rule="all_50"):
    excluded = [r for r in rows if r[rule] > TOL]
    return (
        len(rows),
        len(excluded),
        sum(r[rule] > 0.05 + TOL for r in excluded),
        sum(r[rule] > r["since_cue"] + TOL for r in excluded),
        sum(r[rule] > r["since_cue"] + 0.003 + TOL for r in excluded),
        sum(r["win"] for r in rows),
        sum(r["win"] for r in excluded),
    )


def join(folder, view):
    measured = {(key(r), int(r["shift"])): describe(r) for r in records(folder / f"deadlines-{view}.csv")}
    real = [r for (k, s), r in measured.items() if not s]
    print(view, "active with B support", len(real))
    for rule in RULES:
        print(
            rule,
            "earlier median, adjusted, last",
            *[sum(r["after"][j] + TOL < float(r[rule]) for r in real) for j in range(3)],
        )
    print("last at/before issue", sum(r["after"][2] <= 0 for r in real))
    base = "buoy" if view == "B" else "second"
    outcomes = {key(r): r for r in records(folder / f"test-{base}-40-cases.csv") if r["status"] == "scored"}
    earlier = {
        key(r)
        for r in records(folder / f"separate-{view}.csv")
        if r["band"] == "track" and r["shift"] == "0" and r["pair"] in ("apart", "unique")
    }
    prior = {(key(r), int(r["shift"])): r for r in records(folder / f"prior-{view}.csv") if r["n"] == "3"}
    assert set(measured) == {k for k, x in prior.items() if int(x["strong"] or 0)}
    assert all((k, 0) in prior for k in outcomes)
    joined = {(k, s): scored(r, outcomes[k]) for (k, s), r in measured.items() if k in outcomes}
    tested = [r for (_, s), r in joined.items() if not s]
    flags = [r for r in tested if r["all_50"] > TOL]
    print("scored", len(outcomes), "with a full band", sum(bool(prior[k, 0]["gate_ms"]) for k in outcomes))
    print("tested / emitted before issue / cutoff / cue pick / true cue at P / wins / wins already emitted")
    for rule in RULES:
        print(rule, summary(tested, rule))
    print("disjoint flags", disjoint(flags), "slices", len({r["file"] for r in flags}))
    for day in sorted({r["day"] for r in outcomes.values()}):
        print(
            day,
            sum(r["day"] == day for r in outcomes.values()),
            summary([r for r in tested if r["day"] == day]),
        )
    print("excluding Jan 11", summary([r for r in tested if r["day"] != "2024-01-11"]))
    print("also separated A, B", summary([r for r in tested if key(r) in earlier]))
    common = [
        (k, s) for (k, s), r in prior.items() if s and k in outcomes and r["gate_ms"] and prior[k, 0]["gate_ms"]
    ]
    left = [joined[k, 0] for k, _ in common if (k, 0) in joined]
    right = [joined[k, s] for k, s in common if (k, s) in joined]
    print("matched", len(common), "real", summary(left), "shifted", summary(right))
    both = [(joined[k, 0], joined[k, s]) for k, s in common if (k, 0) in joined and (k, s) in joined]
    print("both strong", summary([x for x, _ in both]), summary([y for _, y in both]))
    if flags:
        hi = max(flags, key=lambda r: r["all_50"])
        print(
            "largest ms",
            hi["file"],
            hi["b"],
            1000 * hi["lead"],
            1000 * hi["all_50"],
            "median ms",
            1000 * median(r["all_50"] for r in flags),
        )
    for r in tested:
        if int(r["b"].split()[-1]) in (9891620, 7926477, 14402014, 14717028):
            print(
                view,
                r["b"].split()[-1],
                "ms",
                *[round(1000 * r[k], 5) for k in ("lead", "all_50", "two_50", "one_50")],
            )
    return tested


if __name__ == "__main__":
    for letter in sys.argv[2:] or "BC":
        join(Path(sys.argv[1]), letter)
