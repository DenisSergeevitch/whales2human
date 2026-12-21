"""Summarize output of guadeloupe_cuts.py without fitting or selecting an offset."""

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import mean

MS = 256
SEAM = 30_000 * MS
CONDITIONS = ("short", "positive", "long")


def load(path, step):
    with path.open() as f:
        rows = list(map(json.loads, f))
    assert [r["index"] for r in rows] == list(range(241 - step))
    assert all(r["step"] == step for r in rows)
    for r in rows:
        for k in CONDITIONS:
            v = r[k]
            assert v["paired"] == len(v["pairs"])
            assert v["anchors"] == v.get("no_other", 0) + len(v["pairs"])
            assert v.get("recent", 0) == sum(
                v.get(a, 0) for a in ("shared", "similar_lag", "parallel", "eligible_links")
            )
            assert v.get("eligible_links", 0) >= v["paired"]
            assert v["near"] == sum(10 * MS <= abs(p["delta"]) <= 100 * MS for p in v["pairs"])
            assert v["scored"] == sum(p["status"] == "scored" for p in v["pairs"])
    return rows


def errors(rows):
    # Median, away, last interval, toward. A half-cycle displacement
    # reverses the sign on every near pair. Do not count it twice.
    if not rows:
        return {}
    a, b, c, d = (mean(u) for u in zip(*(x["errors_ms"] for x in rows), strict=True))
    return dict(
        n=len(rows),
        median=a,
        away=b,
        last=c,
        toward=d,
        smaller_saving=min(a, c) - b,
        over_toward=d - b,
    )


def detail(group, mode, skip_edge):
    records = [q[mode] for q in group]
    counts = Counter()
    for v in records:
        counts.update({k: n for k, n in v.items() if k != "pairs"})
    pairs = [
        (q["index"], p)
        for q, v in zip(group, records, strict=True)
        for p in v["pairs"]
        if not (skip_edge and p["edge_pulse"])
    ]
    near = [(i, p) for i, p in pairs if p["near"]]
    scored = [(i, p) for i, p in near if p["status"] == "scored"]
    minutes = sorted({i for i, _ in scored})
    per = {i: errors([p for j, p in scored if i == j]) for i in minutes}
    drops = (
        [errors([p for j, p in scored if i != j])["smaller_saving"] for i in minutes]
        if len(minutes) > 1
        else []
    )
    return dict(
        before_edge=counts,
        kept=len(pairs),
        near=len(near),
        statuses=Counter(p["status"] for i, p in near),
        per_minute=per,
        main=errors([p for i, p in scored]),
        omit_range=[min(drops), max(drops)] if drops else [],
        older=errors([p for i, p in scored if p["age"] > 100 * MS]),
        not_started=errors([p for i, p in scored if p["not_started"]]),
        smallest_ms=min((abs(p["delta"]) / MS for i, p in pairs), default=None),
    )


def summarize(rows, omit=False):
    d = {k: detail(rows, k, omit) for k in CONDITIONS}
    hits = d["short"]
    e = hits["main"]
    if e.get("n", 0) < 10 or len(hits["per_minute"]) < 3:
        status = "insufficient coverage"
    elif (
        e["smaller_saving"] >= 1
        and e["over_toward"] > 0
        and hits["omit_range"][0] > 0
        and all(hits["near"] > d[k]["near"] for k in CONDITIONS[1:])
    ):
        status = "numerical screen only"
    else:
        status = "fails comparison"
    return dict(files=len(rows), assessment=status, **d)


def report(notes, joins, decoys):
    out = {
        "original": summarize(notes[::10]),
        "other": summarize([r for r in notes if r["index"] % 10]),
    }
    for key, g in (("joins", joins), ("matched_real", joins[:230]), ("wrong", decoys)):
        out[key] = summarize(g)
        out[key + "_no_edge"] = summarize(g, True)
    # A join from i to i+1 touches a known file if i is 0 or 9 modulo ten.
    for key, test in (("touches_original", True), ("both_other", False)):
        g = [q for q in joins if (q["index"] % 10 in (0, 9)) == test]
        assert len(g) == (48 if test else 192)
        out[key] = summarize(g)
        out[key + "_no_edge"] = summarize(g, True)
    out["examples"] = []
    for label, g in (("separate", notes), ("joined", joins), ("wrong", decoys)):
        for row in g:
            for mode in CONDITIONS:
                for p in row[mode]["pairs"]:
                    i = row["index"]
                    item = dict(
                        schedule=label,
                        index=i,
                        mode=mode,
                        B4=p["t"],
                        delta_ms=p["delta"] / MS,
                        near=p["near"],
                        status=p["status"],
                    )
                    if row["step"]:
                        item.update(
                            {
                                k: p[k]
                                for k in (
                                    "straddles",
                                    "edge_pulse",
                                    "delay_cross",
                                    "follow_cross",
                                )
                            }
                        )
                        j, old = (
                            (i, p["t"] + SEAM)
                            if p["t"] < SEAM
                            else (i + row["step"], p["t"] - SEAM)
                        )
                        item["same_B4_in_uncut_file"] = [
                            q["delta"] / MS for q in notes[j][mode]["pairs"] if q["t"] == old
                        ]
                    out["examples"].append(item)
    return out


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("files", "joins", "decoy"):
        ap.add_argument(key, type=Path)
    args = ap.parse_args()
    result = report(load(args.files, 0), load(args.joins, 1), load(args.decoy, 11))
    print(json.dumps(result, indent=2, allow_nan=False))
