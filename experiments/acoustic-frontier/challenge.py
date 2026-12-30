"""Stress the secondary 1 ms result, without fitting on these dates."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a


class View(NamedTuple):
    target: bool | None
    forecast: int
    donors: tuple
    both_reverse: bool


def center(us):
    return 500 * round(us / 500)


def shadow(target, expected, measured):
    if measured is None:
        return None
    return abs(target + measured - expected) <= 1000


def view(t, pa, pb):
    j = t.c.j
    dt = t.b.t - t.a.t
    exact = dt + pb[j] - pa[j] + t.c.shift
    projected = [dt + center(y) - center(x) for x, y in zip(pa, pb, strict=True)]
    others = [k for k in range(4) if k not in (j, a.BUOYS.index(t.seg[-1]))]
    obs = [a.gap(t.a, t.b, k) for k in others]
    donors = tuple(
        shadow(projected[j] + t.c.shift, projected[k], v)
        for k, v in zip(others, obs, strict=True)
    )
    return View(
        None if t.c.miss else t.c.near,
        exact,
        donors,
        all(v is not None and v < -32002 for v in obs),
    )


def bounds(vs):
    targets = [v.target for v in vs]
    donors = [d for v in vs for d in v.donors]
    base = 2 * targets.count(True) - donors.count(True)
    return (
        (base - donors.count(None)) * 50 / len(vs),
        (base + 2 * targets.count(None)) * 50 / len(vs),
    )


def stress(label, ts, views):
    parts = [list(map(views.get, arm)) for arm in a.split(ts)]
    parts_text = []
    for vs in parts:
        ys = [v.target for v in vs]
        ds = [d for v in vs for d in v.donors]
        parts_text.append(
            "/".join(
                map(
                    str,
                    [
                        len(vs),
                        ys.count(True),
                        ys.count(None),
                        ds.count(True),
                        ds.count(None),
                    ],
                )
            )
        )
    diff = "NA"
    if all(parts):
        (lo, hi), (cl, ch) = map(bounds, parts)
        diff = f"{lo - ch:+.3f} to {hi - cl:+.3f}"
    print(label, *parts_text, diff)


def report(groups):
    ts = []
    views = {}
    for seg, rows in groups.items():
        pred = dict(zip(rows, a.histories(rows), strict=True))
        for t in a.segment(seg, rows)[1]:
            ts.append(t)
            views[t] = view(t, pred[t.a], pred[t.b])
    matches = defaultdict(list)
    for t in ts:
        matches[views[t].forecast].append(t)
    common = [v for v in matches.values() if a.delta(v) is not None]
    rr, cc = a.split([t for v in common for t in v])
    if rr:
        baseline = sum(
            len(a.split(v)[0]) * a.pct(a.split(v)[1], "near") for v in common
        ) / len(rr)
        print(
            "exact signed gaps, Rn, Cn, R%, C% reweighted, difference pp",
            len(common),
            len(rr),
            len(cc),
            f"{a.pct(rr, 'near'):.3f} {baseline:.3f} {a.pct(rr, 'near') - baseline:+.3f}",
        )
    else:
        print("no common forecasts")
    print(
        "largest stratum R/C/all",
        *(
            max(
                Counter((t.seg, t.a.tid, t.b.tid, t.c.j) for t in sub).values(),
                default=0,
            )
            for sub in [*a.split(ts), ts]
        ),
    )
    outer = [t for t in ts if abs(views[t].forecast) >= 3000]
    reverse = [t for t in ts if t.c.reverse]
    both = [t for t in ts if views[t].both_reverse]
    full = [t for t in ts if not t.c.miss and not t.c.other]
    print("R C as N/miss/near/tie/other | difference pp miss near tie other")
    for label, sub in [("outer", outer), ("bothReverse", both), ("complete", full)]:
        a.summary(label, sub)
    for j, name in enumerate(a.BUOYS):
        a.summary(name, [t for t in ts if t.c.j == j])
    dates = sorted({k[1] for k in groups})
    print(
        "R C as N/near/miss/shadowHits/shadowMissing (2N shadows) | excess over shadows, R minus C, pp"
    )
    for label, sub in [
        ("all", ts),
        ("complete", full),
        ("outer", outer),
        ("nonreuse", list(a.distinct(ts))),
        ("reverse", reverse),
        ("bothReverse", both),
    ]:
        stress(label, sub, views)
    for day in dates:
        stress("omit-" + day, [t for t in ts if t.seg[1] != day], views)
    for day in dates:
        sub = [t for t in ts if t.seg[1] == day]
        d = a.delta(sub, "near")
        omitted = a.delta([t for t in ts if t.seg[1] != day], "near")
        print(
            "near pp day / omit",
            day,
            "NA" if d is None else f"{d:+.3f}",
            "NA" if omitted is None else f"{omitted:+.3f}",
        )


if __name__ == "__main__":
    report(a.load())
