#!/usr/bin/env python3
"""Leftover Gulf call clocks for the frozen plan. Reads no echo line and no net way.

    python3 -I experiments/gulf-phase-rival/inventory.py
"""
import csv, datetime, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TURNS = HERE.parent / "group-turns"
APART = 6 * 3600.
BEFORE, AFTER = 68 * 60., 72 * 60.
S9_FAULT = datetime.date(2020, 4, 2)


def day(clock):
    return datetime.datetime.fromtimestamp(float(clock), datetime.timezone.utc).date()


def days_touched(clock):
    a, b = float(clock) - BEFORE, float(clock) + AFTER
    out, t = set(), a
    while t <= b:
        out.add(day(t)); t += 3600.
    out.add(day(b))
    return out


def key(r):
    return f"{r['file']}@{float(r['start']):.4f}"


def main():
    calls = list(csv.DictReader(open(TURNS / "calls.csv")))
    looks = {r["call"]: r["eye"] for r in csv.DictReader(open(TURNS / "looks.csv"))}
    scored = []
    for folder in ("known", "new"):
        scored += list(csv.DictReader(open(TURNS / folder / "encounters.csv")))
    scored_clocks = [float(r["clock"]) for r in scored]
    scored_dates = {day(c) for c in scored_clocks}

    leftover, near, struck = [], 0, 0
    for r in calls:
        clock = float(r["clock"])
        if min(abs(clock - s) for s in scored_clocks) < APART:
            near += 1
            continue
        leftover.append(r)
    kept = []
    for r in leftover:
        if looks.get(key(r)) == "not":
            struck += 1
            continue
        kept.append(r)

    kept.sort(key=lambda r: (r["deployment"], float(r["clock"])))
    clusters, cur = [], []
    for r in kept:
        if cur and (r["deployment"] != cur[-1]["deployment"] or float(r["clock"]) - float(cur[-1]["clock"]) >= APART):
            clusters.append(cur); cur = []
        cur.append(r)
    if cur:
        clusters.append(cur)

    rows, date_out, s9_out = [], 0, 0
    for i, group in enumerate(clusters):
        call = min(group, key=lambda r: (-float(r["level"]), float(r["clock"])))
        clock = float(call["clock"])
        touched = days_touched(clock)
        s9 = "s9" in call["deployment"] and day(clock) >= S9_FAULT
        overlap = sorted(d.isoformat() for d in touched & scored_dates)
        reason = ""
        if s9:
            reason = "s9-from-2020-04-02"; s9_out += 1
        elif overlap:
            reason = "date-overlap:" + " ".join(overlap); date_out += 1
        rows.append({
            "cluster": i,
            "deployment": call["deployment"],
            "call": key(call),
            "clock": f"{clock:.3f}",
            "kind": call["kind"],
            "level": call["level"],
            "marks": len(group),
            "dates": " ".join(d.isoformat() for d in sorted(touched)),
            "keep": 0 if reason else 1,
            "reason": reason,
        })

    out = HERE / "inventory.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)

    kept_rows = [r for r in rows if r["keep"]]
    print(f"call marks {len(calls)}")
    print(f"within 6 h of a scored encounter clock {near}")
    print(f"leftover marks {len(leftover)}")
    print(f"eye already not {struck}")
    print(f"clusters {len(clusters)}")
    print(f"out for a scored UTC date {date_out}")
    print(f"out for S9 from 2 April 2020 {s9_out}")
    print(f"date-fresh clusters {len(kept_rows)} on {len({d for r in kept_rows for d in r['dates'].split()})} window dates, {len({r['deployment'] for r in kept_rows})} deployments")
    print(f"wrote {out.relative_to(HERE.parent.parent)}")


if __name__ == "__main__":
    main()
