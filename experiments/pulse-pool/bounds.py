"""Exhaust all fixed cutoffs on the primary panel. No fitting on unseen data."""

import collections
import itertools
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assess

U = Fraction(1, 10)
V = Fraction(1, 20)
T = Fraction(1, 2)
FIELDS = ("correct", "bad", "false")


def read(d):
    rows = []
    for a in assess.records(d / "five.tsv"):
        if (a["label"], a["link"], a["reader"]) != ("E", "AC", "W"):
            continue
        r = dict(a)
        for k in ("best", "margin"):
            r[k] = int(Decimal(a[k]) * assess.SCALE)
        r["part"] = (
            "false"
            if a["complete"] == "0"
            else "correct"
            if a["exact"] == "1"
            else "bad"
        )
        rows.append(r)
    assert len(rows) == 660
    return rows


def wt(group):
    out = []
    for complete in ("0", "1"):
        entries = [r for r in group if r["complete"] == complete]
        assert len(entries) == len(group) // 2
        out.extend(assess.weights(entries))
    return out


def statistics(items):
    return {f: sum((w for q, w in items if q["part"] == f), Fraction()) for f in FIELDS}


def held(rows, metric):
    cut = {}
    for (day,), _ in assess.split(rows, ("day",)):
        train = [
            {**a, "delta": a[metric]}
            for a in rows
            if a["day"] != day and a["complete"] == "0"
        ]
        cut[day] = assess.q95(train)
    keep = []
    for a, w in wt(rows):
        take = a["margin"] > assess.EPS and a[metric] > cut[a["day"]] + assess.EPS
        if metric == "margin":
            assert take == bool(int(a["accept"]))
        if take:
            keep.append((a, w))
    return statistics(keep), {k: sum(r["part"] == k for r, _ in keep) for k in FIELDS}


def sweep(group, metric):
    full = wt(group)
    eligible = sorted(
        ((r, w) for r, w in full if r["margin"] > assess.EPS),
        key=lambda x: x[0][metric],
        reverse=True,
    )
    stats = statistics([])
    n = collections.Counter()

    def snap(k, q):
        return dict(groups=k, min_in=q, **stats, **{f + "_n": n[f] for f in FIELDS})

    yield snap(0, "none")
    for idx, (v, seg) in enumerate(
        itertools.groupby(eligible, key=lambda x: x[0][metric]), 1
    ):
        for r, w in seg:
            k = r["part"]
            stats[k] += w
            n[k] += 1
        yield snap(idx, v / assess.SCALE)


def find(group, metric):
    path = list(sweep(group, metric))
    allowed = [e for e in path if e["false"] <= U and e["bad"] <= V]
    cap = max(
        allowed,
        key=lambda e: (
            e["correct"],
            -e["false"],
            -e["bad"],
            -sum(e[k + "_n"] for k in FIELDS),
            -e["groups"],
        ),
    )
    target = [e for e in path if e["correct"] >= T and e["bad"] <= V]
    lowest = (
        min(target, key=lambda e: (e["false"], e["bad"], -e["correct"], e["groups"]))
        if target
        else None
    )
    if lowest:
        assert (cap["correct"] >= T) == (lowest["false"] <= U)
    else:
        assert cap["correct"] < T
    return len(path), cap, allowed[-1], lowest


def main(d):
    rows = read(d)
    days = sorted({a["day"] for a in rows})
    answers = []
    for metric in ("margin", "best"):
        fractions, raw = held(rows, metric)
        print(metric, "held", raw, *(f"{float(v):.8f}" for v in fractions.values()))
        for day in ["none", *days]:
            g = [r for r in rows if r["day"] != day]
            size, bound, last, low = find(g, metric)
            for name, res in (("cap", bound), ("last", last), ("need50", low)):
                if res is None:
                    res = dict.fromkeys(bound, "unattainable")
                answers.append(
                    dict(
                        stat=metric,
                        omit=day,
                        decision=name,
                        opportunities=len(g) // 2,
                        prefixes=size,
                        **res,
                    )
                )
                if day == "none":
                    print(
                        metric,
                        name,
                        *[
                            f"{float(res[f]):.8f}"
                            if isinstance(res[f], Fraction)
                            else res[f]
                            for f in FIELDS
                        ],
                    )
    assess.dump(d / "bounds.tsv", answers)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
