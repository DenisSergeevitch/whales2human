#!/usr/bin/env python3
"""Second program for the resident-turn score. Shares no function with score.py."""
from __future__ import annotations

import csv
import gzip
import math
import random
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "experiments" / "whale-minutes"


def ang(a, b):
    return (float(a) - float(b) + 180.0) % 360.0 - 180.0


def num(x):
    try:
        if x is None or str(x).strip() == "":
            return None
        v = float(x)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def rows_of(path):
    with gzip.open(path, "rt", newline="") as fh:
        return list(csv.DictReader(fh))


def pct(vals, q):
    s = sorted(vals)
    if not s:
        return None
    pos = (len(s) - 1) * q
    i = int(math.floor(pos))
    j = int(math.ceil(pos))
    if i == j:
        return s[i]
    return s[i] + (s[j] - s[i]) * (pos - i)


def main():
    kind = {}
    with open(BASE / "days.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            kind[(r["recorder"], r["day"])] = r["kind"]

    recs = {}
    whale_rows = {}
    minute_rows = {}
    for path in sorted((BASE / "recordings").glob("*.csv.gz")):
        rec = path.name[:-7]
        for r in rows_of(path):
            recs[(rec, r["recording"])] = r
        for r in rows_of(BASE / "whales" / path.name):
            whale_rows[(rec, r["recording"], r["whale"])] = r
        bag = {}
        for r in rows_of(BASE / "minutes" / path.name):
            bag.setdefault((rec, r["recording"], r["whale"]), []).append(r)
        for k, lst in bag.items():
            lst.sort(key=lambda r: int(float(r["minute"])))
            minute_rows[k] = [
                (int(float(r["minute"])), num(r.get("bearing")), num(r.get("clicks")))
                for r in lst
            ]

    def kept_recording(rec, recording):
        row = recs.get((rec, recording))
        if row is None:
            return False
        fit = num(row.get("fit"))
        if fit is None or fit < 70.0:
            return False
        if kind.get((rec, recording[:8]), "") == "other":
            return False
        return True

    def tick(rec, row):
        if rec not in ("VAC2018-510", "VAC2019-510"):
            return False
        interval = num(row.get("interval"))
        low = num(row.get("low"))
        return interval is not None and low is not None and interval >= 1.4 and low >= 0.9

    def uneven_pass(row):
        u = num(row.get("uneven"))
        return u is None or u < 10.0

    def rotated(key, shift):
        lst = minute_rows.get(key, [])
        n = len(lst)
        out = {}
        for i, (minute, _b, _c) in enumerate(lst):
            src = lst[(i - shift) % n] if n else (minute, None, None)
            out[minute] = (src[1], src[2])
        return out

    kept = {k for k in recs if kept_recording(*k)}
    by = {}
    for key in whale_rows:
        if (key[0], key[1]) in kept:
            by.setdefault((key[0], key[1]), []).append(key[2])

    # New-track screen does not depend on the resident shift.
    counts_head = [len(kept), 0, 0, 0]
    pending = []
    residents = set()
    appearance = {}
    for rec_key, ids in by.items():
        rec, recording = rec_key
        ids = sorted(ids)
        news = []
        for wid in ids:
            row = whale_rows[(rec, recording, wid)]
            first = num(row.get("first"))
            if first is None or first < 90.0:
                continue
            m = int(math.floor(first / 60.0))
            got = None
            for minute, bearing, clicks in minute_rows.get((rec, recording, wid), []):
                if minute == m:
                    got = (bearing, clicks)
                    break
            if not got or got[0] is None or got[1] is None or got[1] <= 0:
                continue
            counts_head[1] += 1
            if tick(rec, row) or not uneven_pass(row):
                continue
            counts_head[2] += 1
            news.append((wid, first, m, got[0]))
            appearance[(rec, recording, wid)] = (m, got[0])
        for wid, first, m, bn in news:
            for rid in ids:
                if rid == wid:
                    continue
                rrow = whale_rows[(rec, recording, rid)]
                rf = num(rrow.get("first"))
                if rf is None or not (rf < first):
                    continue
                counts_head[3] += 1
                pending.append((rec, recording, wid, rid, m, bn))
                residents.add((rec, recording, rid))

    def run(shift_of):
        c = counts_head + [0, 0, 0, 0]
        maps = {}
        for key in residents:
            sh = 0 if shift_of is None else shift_of.get(key, 0)
            n = len(minute_rows.get(key, []))
            if shift_of is not None and n >= 2:
                sh = sh % n
            maps[key] = rotated(key, sh)
        scored = []
        for rec, recording, wid, rid, m, bn in pending:
            rrow = whale_rows[(rec, recording, rid)]
            if tick(rec, rrow) or not uneven_pass(rrow):
                continue
            c[4] += 1
            mp = maps[(rec, recording, rid)]
            got = []
            good = True
            for t in (m - 1, m, m + 1):
                cell = mp.get(t)
                if cell is None or cell[0] is None or cell[1] is None or cell[1] <= 0:
                    good = False
                    break
                got.append(cell[0])
            if not good:
                continue
            c[5] += 1
            if abs(ang(got[1], bn)) < 15.0:
                continue
            c[6] += 1
            seconds = num(recs[(rec, recording)].get("seconds"))
            if seconds is None or seconds < 60.0 * (m + 2):
                continue
            gap0 = abs(ang(got[0], bn))
            gap1 = abs(ang(got[1], bn))
            gap2 = abs(ang(got[2], bn))
            towards = gap1 - gap2
            placebo = gap0 - gap1
            scored.append((rec, recording[:8], towards, placebo, towards - placebo))
        c[7] = len(scored)
        return c, scored

    def summarize(scored):
        groups = {}
        for rec, day, towards, placebo, excess in scored:
            groups.setdefault((rec, day), []).append((towards, placebo, excess))
        means = {k: sum(x[2] for x in v) / len(v) for k, v in groups.items()}
        primary = (sum(means.values()) / len(means)) if means else 0.0
        return primary, means, groups

    counts, scored = run(None)
    primary, means, groups = summarize(scored)
    rng = random.Random(20261228)
    order = sorted(residents)
    beat = 0
    for _ in range(999):
        shift_of = {}
        for key in order:
            n = len(minute_rows.get(key, []))
            shift_of[key] = rng.randrange(1, n) if n >= 2 else 0
        _, shifted = run(shift_of)
        sp, _, _ = summarize(shifted)
        if sp >= primary:
            beat += 1
    p = (1 + beat) / 1000.0

    pairs = len(scored)
    nd = len(means)
    nr = len({k[0] for k in means})
    label = "inconclusive"
    if pairs >= 40 and nd >= 8 and nr >= 4:
        tw = {k: sum(x[0] for x in v) / len(v) for k, v in groups.items()}
        pl = {k: sum(x[1] for x in v) / len(v) for k, v in groups.items()}
        drop = sorted(groups, key=lambda k: (-len(groups[k]), k[0], k[1]))[0]
        kept_scored = [row for row in scored if (row[0], row[1]) != drop]
        primary_drop, _, _ = summarize(kept_scored)
        mean_tw = sum(tw.values()) / len(tw)
        mean_pl = sum(pl.values()) / len(pl)
        hi = pct(list(means.values()), 0.975)
        if primary > 0 and p <= 0.05 and primary_drop > 0 and mean_tw > mean_pl:
            label = "exploratory_support"
        elif primary <= 0 or (hi is not None and hi < 2.0):
            label = "failed"
        else:
            label = "inconclusive"

    names = [
        "recordings_kept",
        "new_tracks_step3",
        "new_tracks_step4",
        "pairs_before_resident",
        "pairs_step5",
        "pairs_step6",
        "pairs_step7",
        "scored",
    ]
    for name, val in zip(names, counts):
        print(f"{name} {val}")
    print(f"recorder_days {nd}")
    print(f"recorders {nr}")
    if groups:
        tw = [sum(x[0] for x in v) / len(v) for v in groups.values()]
        pl = [sum(x[1] for x in v) / len(v) for v in groups.values()]
        print(f"mean_towards {sum(tw) / len(tw):.6f}")
        print(f"mean_placebo {sum(pl) / len(pl):.6f}")
    else:
        print("mean_towards nan")
        print("mean_placebo nan")
    print(f"primary {primary:.6f}")
    if means:
        print(f"day_p025 {pct(list(means.values()), 0.025):.6f}")
        print(f"day_p975 {pct(list(means.values()), 0.975):.6f}")
        drop = sorted(groups, key=lambda k: (-len(groups[k]), k[0], k[1]))[0]
        kept_scored = [row for row in scored if (row[0], row[1]) != drop]
        primary_drop, _, _ = summarize(kept_scored)
        print(f"dropped_day {drop[0]} {drop[1]} pairs {len(groups[drop])}")
        print(f"primary_without_dropped_day {primary_drop:.6f}")
    print(f"shift_p {p:.4f}")
    print(f"VERDICT {label}")


if __name__ == "__main__":
    main()
