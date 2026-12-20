"""Secondary checks on the exported case tables. No refitting or signal processing."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def groups(rows, key="day"):
    q = defaultdict(list)
    for r in rows:
        q[r[key]].append(r)
    return dict(sorted(q.items()))


def mean(rows, key="gain_ms"):
    return np.mean([np.mean([float(r[key]) for r in g]) for g in groups(rows).values()])


def surprise(r, scale):
    # The same innovation on every baseline, in ms. The anchor cancels.
    d = float(r["adjusted_ms"]) - float(r["anticipated_ms"])
    r["surprise"] = d
    b = np.array(r["b"].split(), float)
    gaps = np.diff(b) / scale
    for base in ("median", "last", "blend", "context", "preceding"):
        if base == "preceding":
            e = gaps[-1] - gaps[:2].mean()
        elif base + "_ms" in r:
            e = float(r["observed_ms"]) - float(r[base + "_ms"])
        else:
            continue
        r[base] = abs(e) - abs(e - d)
        if base == "context":
            assert np.isclose(float(r["innovation_ms"]), float(r["context_ms"]) + d)
            r["residual"] = e


def rotate(rows):
    # Rotate fractional A innovations only inside each window.
    rng = np.random.default_rng(481)
    days = groups(rows)
    ref = np.zeros(9999)
    for day in days.values():
        for file in groups(day, "file").values():
            p, d, e = np.array([[r["median_ms"], r["surprise"], r["residual"]] for r in file], float).T
            gains = [np.sum(abs(e) - abs(e - p * np.roll(d / p, k))) for k in range(len(p))]
            ref += rng.choice(gains, len(ref)) / (len(day) * len(days))
    print(
        "  context innovation rotation",
        round(ref.mean(), 6),
        "upper",
        (1 + sum(ref >= mean(rows, "context") - 1e-9)) / 10000,
    )


def audit(path, scale):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    scored = [r for r in rows if r["status"] == "scored"]
    used, retained, all_marks = set(), [], set()
    for r in sorted(scored, key=lambda x: (x["file"], float(x["issue_s"]))):
        marks = {(r["file"], i) for i in (r["b"].split() + r["a"].split() + [r["next"]])}
        assert len(marks) == 9
        all_marks.update(marks)
        if not marks.intersection(used):
            used.update(marks)
            retained.append(r)
        surprise(r, scale)
    days = groups(scored)
    major = max(days, key=lambda k: len(days[k]))
    print(path.stem, len(scored), "rows", len(all_marks), "distinct marks")
    print("  primary and innovation gains on median, last, blend, preceding and context")
    for title, sub in [
        ("full", scored),
        ("greedy no reuse", retained),
        (">=10", [r for r in scored if len(days[r["day"]]) >= 10]),
        ("drop largest", [r for r in scored if r["day"] != major]),
        *days.items(),
    ]:
        if sub:
            print(
                title,
                len(sub),
                *(
                    f"{mean(sub, key):+.6f}"
                    for key in ("gain_ms", "median", "last", "blend", "preceding", "context")
                    if key in sub[0]
                ),
            )
    if "context" in scored[0]:
        rotate(scored)
    # First sensitivity counts unresolved edge forecasts. This one requires a full issue clock.
    issued = [
        r
        for r in rows
        if r["status"] not in ("before_cut", "in_buffer")
        and float(r["issue_s"]) <= (60 if scale == 500 else 180)
    ]
    for key in ["gain_ms"] + (["context"] if "context" in scored[0] else []):
        for sign in (-1, 1):
            for r in issued:
                comparator = "median_ms" if key == "gain_ms" else "anticipated_ms"
                d = abs(float(r["adjusted_ms"]) - float(r[comparator]))
                r["limit"] = float(r[key]) if r["status"] == "scored" else sign * d
            print("  full issue", len(issued), key, sign, f"{mean(issued, 'limit'):+.6f}")


if __name__ == "__main__":
    for name, scale in (("array", 500), ("buoy-40", 100), ("second-40", 100)):
        audit(Path(sys.argv[1]) / ("test-" + name + "-cases.csv"), scale)
    ext = Path(sys.argv[1]) / "extension-buoy-40-cases.csv"
    if ext.exists():
        audit(ext, 100)
