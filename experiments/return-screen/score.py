"""When does the #1807 shared-click screen change the forecast? See plan.md."""

import argparse
import runpy
from bisect import bisect_left, bisect_right
from itertools import pairwise
from pathlib import Path

import numpy as np

parent = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "recent-starts/audit.py")
)
sc, U, MS = (parent[k] for k in ("sc", "U", "MS"))
P, H, F, LAG, RESTORE = range(5, 10)
BIG = "2015-03-02"


def conflicts(a, clicks):
    """First observable time per conflicting B row, in exact ticks."""
    hits = {}
    for x in a["clicks"]:
        l = bisect_left(clicks, (x - MS,))
        r = bisect_right(clicks, (x + MS, float("inf")))
        for y, line in clicks[l:r]:
            hits.setdefault(line, max(x, y))
    return hits


def live(window, t, hits):
    return any(all(z >= t for z in hits[a["line"]].values()) for a in window)


def views(ctx, shift):
    data = {}
    for tag, c in ctx.items():
        group = sorted(c["group"], key=lambda r: (r["start"], r["line"]))
        bs = [r for r in group if r["focal"] == 1]
        clicks = sorted((x, b["line"]) for b in bs for x in b["clicks"])
        other = [
            dict(a, start=a["start"] + shift, clicks=[x + shift for x in a["clicks"]])
            for a in group
            if a["focal"] == 0
        ]
        hits = {a["line"]: conflicts(a, clicks) for a in other}
        targets = {b["line"]: n for b, n in pairwise(bs)}
        data[tag] = other, clicks, hits, targets, parent["streams"](bs + other)
    return data


def design(ctx, iv, pr, ends, shift):
    ev, mem, _, _ = pr
    data = views(ctx, shift)
    X = np.empty((len(ev), 10))
    ids = []
    early = visible = 0
    delays = []
    for k, (i, j) in enumerate(zip(ev, mem)):
        v = iv[j]
        other, clicks, hits, targets, series = data[v["tag"]]
        origin = iv[i]["line"]
        target = targets[origin]
        t = ends[v["line"]] + target["start"] - ends[origin]
        *base, l, r = parent["features"](t, v["due"], series)
        window = other[l:r]
        h = live(window, t, hits)
        if not shift:
            early += any(a["start"] <= ends[v["line"]] for a in window)
            visible += any(not live([a], t, hits) for a in window)
        full = any(not hits[a["line"]] for a in window)
        s = t - 8 * U
        past = other[bisect_left(series[1], s - U) : bisect_left(series[1], s)]
        restore = full
        if i == j:
            restore = any(set(hits[a["line"]]) <= {target["line"]} for a in window)
            if not shift and h and not full and restore:
                last = max(
                    hits[a["line"]][target["line"]]
                    for a in window
                    if set(hits[a["line"]]) == {target["line"]}
                )
                delays.append(last - t)
            ids.append((target["line"], [a["line"] for a in window]))
            # Rebuild history after erasing everything from t and inserting B at t.
            prefix = clicks[: bisect_left(clicks, (t,))] + [(t, -1)]
            trimmed = {
                a["line"]: conflicts(
                    dict(a, clicks=[x for x in a["clicks"] if x < t]), prefix
                )
                for a in window
            }
            assert live(window, t, trimmed) == h
            assert parent["features"](
                t,
                v["due"],
                parent["streams"](
                    [a for a in other if a["start"] < t]
                    + [{"start": x, "focal": 1} for x in series[0] if x < t]
                    + [{"start": t, "focal": 1}]
                ),
            ) == (*base, l, r)
        X[k, :5] = base
        X[k, 5:] = np.log(2) * np.array(
            [bool(window), h, full, live(past, s, hits), restore]
        )
    if not shift:
        print("post hoc: members with A by E, with visible conflict", early, visible)
        print("last loss at t, after t", delays.count(0), sum(d > 0 for d in delays))
    return X, ids


def score(X, first, days, cols, omit=None):
    """Leave a date out of both training and scoring when requested."""
    model = sc.Cox(X, first, days)
    out = np.full((len(days), len(cols)), np.nan)
    for d in sorted(set(days) - {omit}):
        train = (days != d) & (days != omit)
        for k, c in enumerate(cols):
            if c == RESTORE:
                continue  # This counterfactual uses the F weights above.
            features = list(range(5)) + ([] if c is None else [c])
            beta = model.fit(features, train)
            assert (
                np.max(abs(model.terms(features, beta)[3][train].sum(0) - beta)) < 1e-6
            )
            out[days == d, k] = model.terms(features, beta)[4][days == d]
            if c == F and RESTORE in cols:
                alt = model.terms([0, 1, 2, 3, 4, RESTORE], beta)[4]
                out[days == d, cols.index(RESTORE)] = alt[days == d]
    return out[:, 1:] - out[:, [0]]


def fmt(v):
    return " ".join(f"{x:+.8f}" for x in v)


def report(label, gains, cue):
    p, h, f, lag, restore = gains.mean(axis=0)
    print(
        label,
        len(gains),
        "P H F lag restored",
        fmt([p, h, f, lag, restore]),
        "exposed",
        *cue.sum(0),
        "late share",
        f"{(h - f) / (p - f):.4f}",
    )
    lost = cue[:, 1] & ~cue[:, 2]
    restored = lost & cue[:, 4]
    print(
        "losses P H F lag",
        *(gains[:, :4] < 0).sum(0),
        "ties",
        *(gains[:, :4] == 0).sum(0),
        "later losses, restored",
        lost.sum(),
        restored.sum(),
    )
    print(
        "majority",
        bool(p > f and h - f > (p - f) / 2),
        "target",
        bool(lost.any() and 2 * restored.sum() >= lost.sum()),
    )


def main(root, detail):
    rows, dates, flags = sc.load(root)
    sc.add_roles(root, rows)
    iv, ctx = sc.intervals(rows, dates, flags, sc.wearer)
    pr = sc.pairs(iv)
    ev, _, _, first = pr
    assert all(dates.values()) and (len(flags), len(iv), len(first), len(ev)) == (
        457,
        1002,
        959,
        100565,
    )
    days = np.array([iv[i]["date"] for i in ev[first]])
    ends = {r["line"]: r["end"] for r in rows}
    print(
        "rows, flags, waits, events, members",
        len(rows),
        len(flags),
        len(iv),
        len(first),
        len(ev),
    )
    print("exclusions", sc.wj.build(rows, dates, flags)[1])
    for tag, day in sorted(dates.items()):
        local = [v for v in iv if v["tag"] == tag]
        print(
            "view",
            day,
            tag,
            len(ctx[tag]["group"]),
            len(local),
            sum(v["event"] for v in local),
        )
    X, ids = design(ctx, iv, pr, ends, 0)
    cols = [None, P, H, F, LAG, RESTORE]
    gains = score(X, first, days, cols)
    np.testing.assert_allclose(
        gains.mean(0)[[0, 2]], [0.053138, 0.027473], rtol=0, atol=0.000002
    )
    cue = X[first, P:].astype(bool)
    print("members P H F lag restored", *(X[:, P:] > 0).sum(axis=0))
    report("all", gains, cue)
    by_date, drop = [], []
    for d in sorted(set(days)):
        mask = days == d
        by_date.append(gains[mask].mean(0))
        drop.append(gains[~mask].mean(0))
        print(d, mask.sum(), *cue[mask].sum(0), fmt(by_date[-1]))
    print("equal", fmt(np.mean(by_date, 0)))
    print("delete minima", fmt(np.min(drop, 0)), "maxima", fmt(np.max(drop, 0)))
    print("delete H-F", fmt([fn([v[1] - v[2] for v in drop]) for fn in (min, max)]))
    small = days != BIG
    report("refit without " + BIG, score(X, first, days, cols, BIG)[small], cue[small])
    for shift in (-MS, MS):
        alt, _ = design(ctx, iv, pr, ends, shift)
        delta = score(alt, first, days, [None, H, F])
        print(
            "shift ms",
            shift // MS,
            "H F",
            fmt(delta.mean(0)),
            "changed decisions",
            *(X[first, H : F + 1] != alt[first, H : F + 1]).sum(0),
        )
    if detail:
        for (line, window), flags, g in zip(ids, cue, gains):
            print(
                "return",
                line,
                "A",
                ",".join(map(str, window)) or "-",
                *flags.astype(int),
                fmt(g),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    main(args.root, args.detail)
