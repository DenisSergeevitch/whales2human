"""Exploratory endpoint audit. See plan.md for inputs and assumptions."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
CLASSES = ("bout", "120 s before", "quiet")
SLOPE = 1 / 115 + 1 / 145
PER_M = SLOPE * 2000 / 1500


def verify(base, manifest):
    for line in manifest.strip().splitlines():
        digest, name = line.split()
        if hashlib.sha256((base / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def rows(name):
    with (EXP / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def bucket(items, key):
    groups = defaultdict(list)
    for row in items:
        groups[key(row)].append(row)
    return groups


def groups_by_date(records):
    # Connected components of encounter/date links including midnight.
    components = []
    for enc, rs in bucket(records, lambda r: r["encounter"]).items():
        days = {r["date"] for r in rs}
        members = {enc}
        for old, ids in components.copy():
            if days & old:
                components.remove((old, ids))
                days |= old
                members |= ids
        components.append((days, members))
    return {e: ",".join(sorted(days)) for days, ids in components for e in ids}


def weather():
    ref = rows("gulf-mended/gulf-fast-start/around")
    waves = rows("gulf-mended/echo-and-waves/waves")
    pieces = bucket(rows("gulf-mended/echo-and-waves/pieces"), lambda r: int(r["encounter"]))
    sea = rows("echo-and-waves/weather")
    heights = {r["call"]: float(r["height"]) for r in sea}
    anchors = {r["encounter"]: (r["call"], r["deployment"]) for r in ref}
    assert len(heights) == len(sea) and len(anchors) == len(ref)
    budgets = {}
    for i, r in enumerate(waves):
        starts = [float(p["begin"]) for p in pieces[i]]
        assert len(starts) == int(r["pieces"])
        if r["call"] in heights:
            budgets[r["call"], r["deployment"]] = heights[r["call"]], max(starts) - min(starts)
    return anchors, budgets


def gulf():
    anchors, budgets = weather()
    reject = {r["call"] for r in rows("after-a-call/looks") if r["eye"] == "not"}
    raw = rows("gulf-mended/after-a-call/listeners")
    test = [r for r in raw if r["training"] == "0"]
    for r in test:
        r["date"] = datetime.fromtimestamp(float(r["moment"]), UTC).date().isoformat()
    groups = groups_by_date(test)
    print("Gulf rows, test, test classes", len(raw), len(test), Counter(r["what"] for r in test))
    counts = defaultdict(Counter)
    kept = []
    for r in test:
        label, dep, e = r["what"], r["deployment"], r["encounter"]
        if label not in CLASSES:
            continue
        reason = next(
            (
                name
                for skip, name in [
                    (dep == "dep04_s9" and r["date"] >= "2020-04-02", "S9"),
                    (r["call"] in reject, "eye"),
                    (not r["delay"], "no line"),
                    (r["own_ms"], "own"),
                    (
                        any(not x or not np.isfinite(float(x)) for x in (r["way"], r["before"])),
                        "missing",
                    ),
                    (dep == "dep02_s7", "S7"),
                    (e not in anchors, "no anchor"),
                    (anchors.get(e) not in budgets, "no wave match"),
                ]
                if skip
            ),
            "kept",
        )
        counts[label][reason] += 1
        if reason != "kept":
            continue
        assert anchors[e][1] == dep
        h, w = budgets[anchors[e]]
        jump = max(0, abs(round(float(r["way"]) * 10000) - round(float(r["before"]) * 10000)) - 1)
        # Compare integers.  H is in hundredths of metres, W in hundredths of ms.
        bound = (
            100
            * 260
            * np.array(
                [
                    4 * round(h * 100),
                    8 * round(h * 100),
                    4 * round(h * 100) + 3 * round(w * 100),
                    3 * round(w * 100),
                ]
            )
        )
        denom = 3 * 115 * 145
        kept.append(
            {
                "label": label,
                "e": e,
                "group": groups[e],
                "h": h,
                "w": w,
                "moment": (e, r["moment"]),
                "span": jump / 10000 / PER_M,
                "outside": (jump * denom > bound),
                "plant": (4000 * denom > bound),
            }
        )
    for label in CLASSES:
        print(label, dict(sorted(counts[label].items())))
    bouts = [r for r in kept if r["label"] == "bout"]
    daily = bucket(bouts, lambda r: r["group"])
    print("groups: dates | encounters | moments | lines | outside H | share by moment")
    shares = []
    for day, rs in sorted(daily.items()):
        s = moment_mean(rs)
        shares.append(s)
        print(
            day,
            len({r["e"] for r in rs}),
            len({r["moment"] for r in rs}),
            len(rs),
            sum(int(r["outside"][0]) for r in rs),
            f"{s[0]:.5f}",
        )
    print(
        "all: encounters, moments, lines, groups",
        len({r["e"] for r in bouts}),
        len({r["moment"] for r in bouts}),
        len(bouts),
        len(daily),
    )
    print(
        "outside H / twice H / H plus fitted spread / post hoc spread alone",
        np.sum([r["outside"] for r in bouts], 0),
    )
    print("outside for .4", np.sum([r["plant"] for r in bouts], 0))
    print("equal groups", np.mean(shares, 0))
    if len(shares) > 1:
        loo = (np.sum(shares, 0) - shares) / (len(shares) - 1)
        print("delete one", loo.min(0), loo.max(0))
    print("required span m, median", round(median(r["span"] for r in bouts), 4))
    for side in (False, True):
        sample = [r for r in bouts if r["outside"][0] == side]
        if sample:
            r = min(sample, key=lambda x: abs(x["span"] - x["h"]))
            print("nearest", side, "encounter", r["e"], "H, required", r["h"], round(r["span"], 6))
    heights = {r["e"]: r["h"] for r in bouts}
    cut = median(heights.values())
    print("H min median max", min(heights.values()), cut, max(heights.values()))
    spreads = {r["e"]: r["w"] for r in bouts}
    print(
        "post hoc: fitted spread min median max, full grid encounters",
        min(spreads.values()),
        median(spreads.values()),
        max(spreads.values()),
        sum(x == 11 for x in spreads.values()),
    )
    for low in (True, False):
        rs = [r for r in bouts if (r["h"] <= cut) == low]
        ds = bucket(rs, lambda r: r["group"])
        print(
            "lower" if low else "higher",
            len(ds),
            len(rs),
            sum(int(r["outside"][0]) for r in rs),
            np.mean([moment_mean(v) for v in ds.values()], 0),
        )
    matched = defaultdict(list)
    for rs in bucket(kept, lambda r: r["e"]).values():
        by = bucket(rs, lambda r: r["label"])
        if all(c in by for c in CLASSES):
            matched[rs[0]["group"]].append([moment_mean(by[c])[0] for c in CLASSES])
    comparisons = np.array([np.mean(v, 0) for v in matched.values()])
    print(
        "matched encounters/groups, bout lead quiet",
        sum(map(len, matched.values())),
        len(matched),
        comparisons.mean(0),
    )
    diff = comparisons[:, :1] - comparisons[:, 1:]
    removed = (diff.sum(0) - diff) / (len(diff) - 1)
    print("bout minus lead/quiet, delete one", diff.mean(0), removed.min(0), removed.max(0))


def moment_mean(rs):
    return np.mean(
        [np.mean([r["outside"] for r in m], 0) for m in bucket(rs, lambda r: r["moment"]).values()],
        0,
    )


def pressure(base):
    def load(name, field):
        return loadmat(base / f"sw17_196a_{name}.mat", squeeze_me=True, struct_as_record=False)[
            field
        ]

    marks = defaultdict(list)
    counts = Counter()
    for i, (d, e) in enumerate(zip(load("dive", "diving"), load("echo", "echo"), strict=True), 1):
        assert d.depth_fs == 25
        z = np.asarray(d.depth_data, float)
        good = np.isfinite(z)
        x = d.dive_start + np.arange(len(z)) / 25
        for trace in np.atleast_1d(e.surface):
            if np.shape(trace)[1:] != (3,):
                counts["invalid cell"] += 1
                continue
            counts["cells"] += 1
            for t, u, _ in trace:
                p = np.interp([t, t + u], x[good], z[good], left=np.nan, right=np.nan).mean()
                if not np.isfinite([t, u, p]).all() or u <= 0:
                    counts["missing"] += 1
                elif p <= 20:
                    counts["shallow"] += 1
                else:
                    marks[i].append((t, u * 750, p))
    print("Azores dives", i, dict(counts))
    pairs, errors = [], []
    bad = []
    for i, ms in marks.items():
        scale = median(a / p for j, other in marks.items() if j != i for _, a, p in other)
        errors.extend((abs(a - p), abs(a / scale - p)) for _, a, p in ms)
        selected = []
        for t, a, p in ms:
            candidates = [m for m in ms if abs(m[0] - t - 115) <= 2.5]
            if not candidates:
                continue
            _, b, q = min(candidates, key=lambda m: (abs(m[0] - t - 115), m[0]))
            error = abs((b - a) / scale - (q - p))
            if error + 2 / scale >= abs(q - p):
                bad.append(
                    (
                        i,
                        round(float(t), 3),
                        round(float(q - p), 3),
                        round(float((b - a) / scale), 3),
                    )
                )
            selected.append(
                [error, abs(q - p), *(error + h / scale < abs(q - p) for h in (0, 1, 2))]
            )
        print(
            "dive",
            i,
            "marks",
            len(ms),
            "abstain",
            len(ms) - len(selected),
            "scale",
            round(float(scale), 6),
        )
        if selected:
            compare(selected)
            pairs.append(selected)
    print("marks, median raw/scaled error m", len(errors), np.median(errors, 0))
    print("2 m misses by dive", dict(Counter(r[0] for r in bad)))
    if "--misses" in sys.argv:
        print("2 m misses (dive, start seconds, pressure change, scaled echo change)")
        for row in bad:
            print(*row)
    print("all")
    compare([r for dive in pairs for r in dive])
    if len(pairs) > 1:
        pairs.remove(max(pairs, key=len))
        print("drop largest")
        compare([r for dive in pairs for r in dive])


def compare(data):
    a = np.array(data)
    print(
        "pairs, median errors echo/zero, wins 0/1/2 m",
        len(a),
        np.median(a[:, :2], 0),
        a[:, 2:].sum(0).astype(int),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    verify(EXP, (HERE / "inputs.sha256").read_text())
    verify(root, (EXP / "echo-clock.sha256").read_text())
    gulf()
    pressure(root)
