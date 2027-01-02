"""Diagnostic frozen after the two-receiver angle screen. See followup.md."""

import csv
from collections import Counter
from itertools import product
from statistics import mean

import numpy as np
import score as ble

HZ = ble.HZ
SPAN = HZ * 60


def angle(x, y):
    return abs((x - y + 180) % 360 - 180)


def feasible(table, side, rays):
    own = table[2]
    return int(
        any(
            angle(i, j) >= 13 and angle(i, rays[0]) < 6 and angle(j, rays[1]) < 6
            for i, j in product(*(own[k] for k in side))
        )
    )


def coincidences(a, b, lag):
    i = j = n = 0
    while i < len(a) and j < len(b):
        gap = b[j] - a[i] - lag
        if gap < -480:
            j += 1
        elif gap > 480:
            i += 1
        else:
            i += 1
            j += 1
            n += 1
    return n


def case(loc, views, data, offsets, covered, ids, rays, tables, missed):
    ok = [feasible(*args) for args in zip(tables, ids, rays)]
    sep = [angle(*r) for r in rays]
    delta = sep[missed] - sep[1 - missed]
    row = {
        "utc": loc[0],
        "x": ids[0][0],
        "y": ids[0][1],
        "missed": (384, 705)[missed],
        "angle": "smaller" if delta < 0 else "larger" if delta > 0 else "tie",
        "feasible_miss": ok[missed],
        "feasible_list": ok[1 - missed],
    }
    if not covered:
        return dict(row, status="edge")
    if any(v[0][k][-1].t < SPAN - 40000 for side, v in zip(ids, views) for k in side):
        return dict(row, status="inactive")
    later = [
        [
            [t - s * HZ for t, _, _, w in values if w == k and (s + 60) * HZ <= t < (s + 70) * HZ]
            for k in side
        ]
        for side, s, values in zip(ids, offsets, data)
    ]
    cont = [min(map(len, v)) >= 3 for v in later]
    row["status"] = (
        "both" if all(cont) else "missed" if cont[missed] else "listed" if any(cont) else "neither"
    )
    row["zero"] = int(any(not t for t in later[missed]))
    for index, (x, y) in enumerate(zip(*ids)):
        lag = ble.clock(*(np.array([m.t for m in v[0][k]]) for v, k in zip(views, (x, y))))
        a, b = [v[index] for v in later]
        label = "xy"[index]
        row[label + "384"] = len(a)
        row[label + "705"] = len(b)
        for shift in (0, 120, -120):
            row[label + str(shift)] = coincidences(a, b, lag + shift * 16)
    return row


def report(rows, out):
    if out:
        with out.open("w", newline="") as stream:
            writer = csv.DictWriter(
                stream, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(rows)
    print(
        "discordant",
        len(rows),
        "feasible by angle",
        Counter((r["angle"], r["feasible_miss"]) for r in rows),
    )
    print("feasible listed", sum(r["feasible_list"] for r in rows))
    days = sorted({r["utc"][:10] for r in rows})
    for key in ["all", "smaller", "larger", 384, 705, *days]:
        group = [r for r in rows if key in ("all", r["angle"], r["missed"], r["utc"][:10])]
        matches = [
            sum(min(r["x" + s], r["y" + s]) >= 3 for r in group if "zero" in r)
            for s in ("0", "120", "-120")
        ]
        print(
            key,
            len(group),
            dict(Counter(r["status"] for r in group)),
            "zero",
            sum(r.get("zero", 0) for r in group),
            "timed, +120, -120",
            matches,
        )
    eligible = [r for r in rows if "zero" in r]
    print(
        "omit date",
        [
            mean(r["status"] == "both" for r in eligible if r["utc"][:10] != d)
            for d in days
            if any(r["utc"][:10] != d for r in eligible)
        ],
    )
