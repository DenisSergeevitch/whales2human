"""Audit first listed starts, using only the 56 T-2619 cases. See plan.md."""
import csv
import gzip
import hashlib
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, pairwise
from pathlib import Path
from statistics import median
from typing import NamedTuple

import duckdb

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
SEASONS = ("2022", "2023", "2024")


def verify(directory):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (directory if name.endswith(".parquet") else HERE) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Wrong version of {name}")


def distance(a, b):
    return abs((a - b + 180) % 360 - 180)


class Bout(NamedTuple):
    start: float
    end: float
    gap: float
    bearing: float


def close(a, b):
    echo = (b.start - a.start < 8 and abs(b.end - a.end) < 8
            and abs(math.log(a.gap / b.gap)) < .02)
    return b.start - a.start <= 60 and not echo


def cases():
    found = {}
    for year in SEASONS:
        rows = defaultdict(list)
        with (EXP / f"slow-listeners/{year}-bouts.csv").open() as f:
            for r in csv.DictReader(f):
                rows[r["recording"]].append(Bout(*(float(r[k]) for k in ("begin", "end", "gap", "bearing"))))
        with (EXP / f"slow-listeners/{year}-recordings.csv").open() as f:
            for r in csv.DictReader(f):
                name = r["recording"]
                kept = []
                for b in sorted(rows[name], key=lambda b: b.start):
                    if all(distance(a.bearing, b.bearing) > 15 for a in kept):
                        kept.append(b)
                if len(kept) >= 2 and kept[0].start >= 10:
                    found[name] = year, kept
    with (HERE.parent / "cases.csv").open() as f:
        assert set(found) == {r["recording"] for r in csv.DictReader(f)}
    return found


class Click(NamedTuple):
    time: float
    bearing: float
    loud: float
    low: float


def readings(directory, sample):
    data = defaultdict(list)
    meta = {}
    for year in SEASONS:
        keys = [k.split(".")[1] for k, (y, _) in sample.items() if y == year]
        with gzip.open(EXP / f"whale-minutes/recordings/{year}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                if r["recording"] in keys:
                    meta[r["recording"]] = int(r["seconds"]), float(r["fit"] or 0)
        rows = duckdb.execute("""
            SELECT recording, second, bearing, loud, low FROM read_parquet(?)
            WHERE recording IN (SELECT unnest(?)) AND NOT echo
              AND loud::DOUBLE > 11.8 AND alike::DOUBLE > 0.4
              AND abs(sqrt(x::DOUBLE**2 + y::DOUBLE**2 + up::DOUBLE**2)-1) < 0.12
            ORDER BY recording, second
        """, [str(directory / f"{year}.parquet"), keys])
        for stamp, *c in rows.fetchall():
            data[stamp].append(Click(*c))
    return meta, data


class Group(NamedTuple):
    start: float
    end: float

    @property
    def ready(self):
        return math.floor(self.end + 2.5) + 1


def groups(clicks, angle, stop):
    clusters = []
    for c in clicks:
        if c.time >= stop:
            break
        if distance(c.bearing, angle) >= 6:
            continue
        if not clusters or c.time - clusters[-1][-1].time > .7:
            clusters.append([])
        clusters[-1].append(c)
    for i, block in enumerate(clusters):
        g = Group(block[0].time, block[-1].time)
        if g.end - g.start >= .6 or g.ready > stop:
            continue
        if i and g.start - clusters[i-1][-1].time <= 2.5:
            continue
        if i+1 < len(clusters) and clusters[i+1][0].time - g.end <= 2.5:
            continue
        if max(block, key=lambda c: c.loud).low > .55:
            yield g


def segments(row):
    part = []
    for g in row:
        if part and g.start - part[-1].start > 20:
            yield part
            part = []
        part.append(g)
    if part:
        yield part


def anchored(clicks, anchor, stop):
    row = (g for g in groups(clicks, anchor.bearing, stop) if g.start >= anchor.time)
    part = next(segments(row), [])
    return part if part and part[0].start == anchor.time else []


def passes(row):
    logs = [math.log(b.start-a.start) for a, b in pairwise(row) if 3.5 < b.start-a.start < 9]
    if len(logs) < 4 or 2 * len(logs) < len(row)-1 or not 4.3 < math.exp(median(logs)) < 8:
        return False
    residuals = [x - median(logs[max(0, i-2):i+3]) for i, x in enumerate(logs)]
    return sum(min(abs(r), .4)**2 for r in residuals) < .12**2 * len(logs)


def prefix(row):
    for n in range(5, len(row)+1):
        if passes(row[:n]):
            return row[:n]
    return []


def phase(t, p, onset):
    d = abs((onset-t) / p - round((onset-t) / p))
    return "beat" if d <= .1 else "half" if d >= .4 else "other"


def predictions(clicks, cutoff):
    # No target time, direction or future row used to build the grid.
    for angle in range(-180, 180):
        last = [g.start for g in groups(clicks, angle, cutoff) if g.ready < cutoff][-3:]
        if len(last) != 3 or cutoff - last[-1] > 20:
            continue
        u, v = (b-a for a, b in pairwise(last))
        if 4.3 < min(u, v) and max(u, v) < 8 and abs(math.log(u/v)) < .12:
            yield -last[-1], abs(math.log(u/v)), angle, (u+v)/2


def history(clicks, cutoff, target, onset):
    forecasts = list(predictions(clicks, cutoff))
    before = [c for c in clicks if c.time < cutoff]
    assert forecasts == list(predictions(before + [Click(cutoff, 0, 40, 1)], cutoff))
    compatible = [f for f in forecasts if distance(f[2], target) < 6]
    if not compatible:
        return "unknown"
    neg_t, _, angle, p = min(compatible)
    print(f"  prior cutoff={cutoff} bearing={angle} last={-neg_t:.4f} period={p:.4f}")
    return phase(-neg_t, p, onset)


def mask(row):
    if (len(row) < 11 or not passes(row[:5]) or not passes(row)
            or not all(4.3 < b.start-a.start < 8 for a, b in pairwise(row[:11]))):
        return "-"
    outcomes = []
    for n in (0, 1, 3):
        found = next((s for s in segments(row[:3]+row[3+n:]) if prefix(s)), None)
        if not found:
            outcomes.append("lost")
        elif found[0] == row[0]:
            outcomes.append("same")
        else:
            p = (row[2].start-row[0].start)/2
            outcomes.append("split-" + phase(row[2].start, p, found[0].start))
    return "/".join(outcomes)


def examine(bouts, info, clicks):
    a, b = bouts[:2]
    result = dict(any_pair=any(close(x, y) for x, y in combinations(bouts, 2)),
                  first=close(a, b), early=b.start <= a.start+14, overlap=b.start <= a.end,
                  status="outside", Bcheck="-", prior="-", at_D="-", D="-", masks=["-", "-"])
    seconds, fit = info
    anchors = []
    for i, bout in enumerate((a, b)):
        nearby = [c for c in clicks if abs(c.time-bout.start) <= .006]
        c = nearby[0] if fit >= 70 and len(nearby) == 1 and bout.start < seconds else None
        anchors.append(c)
        if c:
            result["masks"][i] = mask(anchored(clicks, c, seconds))
    if not result["first"]:
        return result
    ca, cb = anchors
    limit = a.start+60
    if fit < 70 or limit > seconds:
        result["status"] = "fit/length"
    elif not ca or not cb:
        result["status"] = "anchor"
    elif distance(ca.bearing, cb.bearing) <= 15:
        result["status"] = "bearing"
    else:
        result["prior"] = history(clicks, a.start, cb.bearing, b.start)
        result["Bcheck"] = bool(prefix(anchored(clicks, cb, seconds)))
        cue = prefix(anchored(clicks, ca, limit))
        if not cue:
            result["status"] = "no-prefix"
            return result
        d = result["D"] = cue[-1].ready
        assert cue == prefix(anchored([c for c in clicks if c.time < d], ca, d))
        if b.start > d:
            result["at_D"] = history(clicks, d, cb.bearing, b.start)
        if b.start <= d:
            result["status"] = "already"
        elif b.start <= d+.5 or any(0 <= b.start-g.start <= .5 for g in cue):
            result["status"] = "guard"
        else:
            result["status"] = "later"
    return result


def summarize(rows):
    hits = [r for r in rows if r["first"]]
    later = [r for r in hits if r["status"] == "later"]
    print(len(rows), "any", sum(r["any_pair"] for r in rows), "first", len(hits),
          "within14", sum(r["early"] for r in hits), "by-end", sum(r["overlap"] for r in hits))
    print("order", dict(Counter(r["status"] for r in hits)))
    for label, subset in [("hits", hits), ("later", later),
                          ("both", [r for r in later if r["Bcheck"]])]:
        print(label, len(subset), *(f"{k}={dict(Counter(r[k] for r in subset))}"
                                    for k in ("Bcheck", "prior", "at_D")))


def main(directory):
    verify(directory)
    sample = cases()
    meta, data = readings(directory, sample)
    rows, first = [], {}
    print("stamp date-first A B any first D order Bcheck prior at_D masks-A masks-B")
    for name in sorted(sample):
        stamp = name.split(".")[1]
        day = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        assert day.hour*3600+day.minute*60+day.second+meta[stamp][0] < 86400
        bouts = sample[name][1]
        r = examine(bouts, meta[stamp], data[stamp])
        r.update(date=day.date(), week=day.strftime("%G-W%V"))
        rows.append(r)
        first.setdefault(day.date(), r)
        print(stamp, int(first[day.date()] is r), bouts[0].start, bouts[1].start,
              int(r["any_pair"]), int(r["first"]), r["D"], r["status"], r["Bcheck"],
              r["prior"], r["at_D"], *r["masks"])
    for label, subset in [("files", rows), ("dates", list(first.values()))]:
        print(label)
        summarize(subset)
        masks = Counter(x for r in subset for x in r["masks"])
        print("masks", dict(masks), "dates", len({r["date"] for r in subset if r["masks"] != ["-", "-"]}))
    print("omitted week / hits / already / later / both / prior beat / prior half")
    for week in sorted({r["week"] for r in rows}):
        hits = [r for r in first.values() if r["first"] and r["week"] != week]
        print(week, len(hits), sum(r["status"] == "already" for r in hits),
              sum(r["status"] == "later" for r in hits),
              sum(r["status"] == "later" and r["Bcheck"] for r in hits),
              sum(r["prior"] == "beat" for r in hits), sum(r["prior"] == "half" for r in hits))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
