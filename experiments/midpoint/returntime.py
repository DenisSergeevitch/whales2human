"""Join the masked local-clock bounds to the original test outcomes only now."""

import sys
from collections import Counter
from pathlib import Path
from statistics import median

from tally import key, records

FORMULAS = ("all_50", "two_50", "one_50", "all_0", "two_0", "one_0")
TOL_MS = 1e-6


def margin(row, target, rule):
    # A positive value lower bounds cue reception time minus B5 emission, in ms.
    if not row[rule] or target["status"] != "scored":
        return None
    b = list(map(int, row["b"].split()))
    p = median([b[j + 1] - b[j] for j in range(3)]) / 100000
    s = (int(target["next"]) - b[3]) / 100000
    h = int(rule.split("_")[1])
    high = (1450 * (p + 0.006) + h) / 1425
    assert s > 0 and abs(1000 * s - float(target["observed_ms"])) < 1e-7
    return 1000 * (float(row[rule]) * high - s * 1450 / 1425)


def stats(rows, rule):
    known = [r for r in rows if r["scored"]]
    both = [r for r in known if r[rule] is not None]
    positive = [r for r in both if r[rule] > TOL_MS]
    return len(known), len(both), len(positive)


def analysis(folder, view):
    filename = "buoy" if view == "B" else "second"
    outcomes = {key(r): r for r in records(folder / f"test-{filename}-40-cases.csv")}
    earlier = records(folder / f"earlier-{view}.csv")
    joined = {}
    for r in earlier:
        target = outcomes[key(r)]
        item = {k: r[k] for k in ("day", "file", "b", "a", "coverage", "band", "shift")}
        item["scored"] = target["status"] == "scored"
        item["crowded"] = "crowded" in (r["a_reason"], r["b_reason"])
        for rule in FORMULAS:
            item[rule] = margin(r, target, rule)
        joined[r["band"], int(r["shift"]), key(r)] = item
    assert len(joined) == len(earlier)
    return joined


def report(joined, view):
    for band in ("track", "fixed"):
        real = {k: r for (kind, shift, k), r in joined.items() if kind == band and not shift}
        paired = [
            (real[k], r)
            for (kind, shift, k), r in joined.items()
            if kind == band
            and shift
            and r["coverage"] == real[k]["coverage"] == "full"
            and not (r["crowded"] or real[k]["crowded"])
        ]
        print(view, band, "opportunities", len(real), "fully enumerated pairs", len(paired))
        for rule in FORMULAS:
            print(
                rule,
                "scored, tested, positive",
                stats(real.values(), rule),
                "common coverage real / shifted",
                stats([x for x, _ in paired], rule),
                stats([y for _, y in paired], rule),
            )
            tested = [r for r in real.values() if r[rule] is not None]
            if not tested:
                continue
            pos = [r for r in tested if r[rule] > TOL_MS]
            best = max(tested, key=lambda r: r[rule])
            print(
                "by day",
                dict(Counter(r["day"] for r in pos)),
                "max ms",
                round(best[rule], 6),
                "at",
                best["file"],
                best["b"].split()[-1],
            )
        print("excluding 11 Jan", stats([r for r in real.values() if r["day"] != "2024-01-11"], "all_50"))


if __name__ == "__main__":
    for letter in sys.argv[2:] or "BC":
        report(analysis(Path(sys.argv[1]), letter), letter)
