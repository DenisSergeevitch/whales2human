"""T-402. Retrospective path checks only. Print no coordinates."""
import argparse
import csv
import hashlib
import math
import re
import runpy
from collections import Counter, defaultdict
from datetime import datetime
from itertools import pairwise, product
from pathlib import Path

import numpy as np
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE / "score.py"))
parent = runpy.run_path(str(HERE.parent / "buzz_ends.py"))
ORIGIN = parent["ORIGIN"]
RUNS = {"182": [(80280, 82681), (89640, 92041), (98880, 101299), (106740, 109141)],
        "186": [(101520, 103921), (117120, 119521), (124380, 126799), (131820, 134221)]}


def xyz(lat, lon, depth):
    phi, lam = math.radians(lat), math.radians(lon)
    r = 6371000 - depth
    return (r*math.cos(phi)*math.cos(lam), r*math.cos(phi)*math.sin(lam), r*math.sin(phi))


def tracks(folder):
    report, trains = folder/"S101T.pdf", folder/"trains.csv"
    for path, digest in [
        (report, "1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889"),
        (trains, "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"),
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check {path.name}")
    pdf = PdfReader(report)
    text = " ".join(" ".join(pdf.pages[p].extract_text() for p in (30, 31)).split())
    # Verify both the no-sonar approach and the three active sessions in Table 3.8.
    for day, expected in RUNS.items():
        base = datetime(2017, 7, 1 if day == "182" else 5)
        runs = []
        for line in pdf.pages[37].extract_text().splitlines():
            if line.startswith(f"sw17_{day}b & sw17_{day}a") and line.split()[3] in {
                    "NS", "MPAS", "CAS", "HPAS"}:
                times = re.findall(r"\d\d\.\d\d\.2017 \d\d:\d\d:\d\d", line)
                runs.append(tuple((datetime.strptime(x, "%d.%m.%Y %H:%M:%S")-base).total_seconds()
                                  for x in times))
        assert runs == expected
    points, seen, counts = defaultdict(dict), {}, Counter()
    with trains.open(encoding="utf-8", newline="") as src:
        for r in csv.DictReader(src):
            tag = r["ind"].removeprefix("sw17_")
            if tag not in ORIGIN or tag[:3] not in RUNS:
                continue
            counts["trains"] += 1
            t = 1000*ORIGIN[tag] + round(1000*float(r["sfromtot"]))
            day = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            printed = (datetime.fromisoformat(r["GMTtime"])-day).total_seconds()
            assert 0 <= t - 1000*printed < 1000
            width = round(1000*float(r["duration"]))
            if not width:
                assert float(r["ClickN"]) == 0
                counts["empty_ms"] += 1
                continue
            fields = (r["label"], width, r["Lat_whale"], r["Lon_whale"], r["depth_first"])
            if (tag, t) in seen:
                assert fields == seen[tag, t]
                counts["repeated"] += 1
                continue
            seen[tag, t] = fields
            if any(v in ("NA", "") for v in fields[2:]):
                counts["no_fix"] += 1
                continue
            counts[fields[0]] += 1
            lat, lon, z = map(float, fields[2:])
            points[tag][t] = xyz(lat, lon, 0), xyz(lat, lon, z)
    print("track records", dict(counts))
    for tag in sorted(points):
        # Table 3.7 uses HH:MMSS on attachment. Check feasible step lengths
        # and displacement from the attachment location, including vertical-free fixes.
        hit = re.search("sw17_" + tag + r" Sperm whale .{0,80}? "
                        r"(\d\d\.07\.2017 \d\d:\d{4}) ([\d.]+) ([\d.]+) ", text)
        dt = datetime.strptime(hit[1], "%d.%m.%Y %H:%M%S")
        time = dt.hour*3600 + dt.minute*60 + dt.second
        anchor = xyz(float(hit[2]), float(hit[3]), 0)
        fixes = sorted((t/1000, xy) for t, (xy, _) in points[tag].items())
        assert all(math.dist(x, anchor) <= 2000 + 10*abs(t-time) for t, x in fixes)
        assert all(math.dist(x, y) <= 2000 + 10*(u-t) for (t, x), (u, y) in pairwise(fixes))
        print("track", tag, len(fixes), "origin minus attachment", ORIGIN[tag]-time,
              "first fix s / m", round(fixes[0][0]-time, 1), round(math.dist(fixes[0][1], anchor)))
    return {k: (points[k[0]][k[1]][1], f[1]) for k, f in seen.items()
            if f[0] == "BUZZ" and k[1] in points[k[0]]}


def bounds(a, b, when_a, when_b, positions):
    """Time arguments in ms. Return lead seconds, nominal travel, stressed shortfall m."""
    if when_a is None or when_b is None:
        return None
    if (a[0], a[1]) not in positions or (b[0], b[1]) not in positions:
        return None
    u, v = positions[a[0], a[1]], positions[b[0], b[1]]
    distance = math.dist(u[0], v[0])
    lag = (when_b-when_a)/1000
    motion = 10*((when_a-a[1]+when_b-b[1])/1000 + 4)
    return lag, distance/1500, distance - 1600*(lag+2) - 2000 - motion


def summarize(label, results):
    known = [r for r in results if r is not None]
    print(label, "n", len(results), "unknown", len(results)-len(known),
          "nominal late", sum(lag < travel for lag, travel, _ in known),
          "still late", sum(short > 0 for _, _, short in known))
    if known:
        print("  nominal seconds %.3f to %.3f, stress shortfall m %.0f to %.0f" %
              (min(r[1] for r in known), max(r[1] for r in known),
               min(r[2] for r in known), max(r[2] for r in known)))


def last(m, pulses):
    # Half-open S101B marks with S243C detections.
    times = pulses[m[0]][0]
    lo, hi = np.searchsorted(times, np.array(m[1:])*1_000_000)
    return int(times[hi-1])/1_000_000 if hi > lo else None


def earlier(day, data, marks, pulses, positions):
    rows, _ = parent["decisions"](day, *data)
    mixed = defaultdict(list)
    for r in rows:
        mixed[r.b[:9], r.a[:9], r.age, r.old].append(r)
    print(day, "T-246", len(rows), parent["score"](rows))
    hits = Counter()
    for cell in mixed.values():
        for p, q in product([r for r in cell if r.cue], [r for r in cell if not r.cue]):
            if p.hit != q.hit:
                print("discordant", p.b, p.a, q.b, q.a, p.age, int(p.hit))
                hits[p] += 1
    stats = defaultdict(list)
    for r in rows:
        if not r.cue:
            continue
        a, b = marks[r.a], marks[r.b]
        deadline = b[1] + r.age*1000
        ac, bc = last(a, pulses), last(b, pulses)
        for label, ta, tb in [("mark at decision", a[2], deadline),
                              ("click at decision", ac, deadline),
                              ("onset at end", a[1], b[2]),
                              ("mark at end", a[2], b[2]),
                              ("click at last", ac, bc)]:
            x = bounds(a, b, ta, tb, positions)
            stats[label].append(x)
            if r.hit:
                stats[label+" (hit)"].append(x)
            if hits[r]:
                print("T-246 win", r.b, r.a, hits[r], label,
                      "unknown" if x is None else "%.3f %.3f %.0f" % x)
    for name, results in stats.items():
        summarize(name, results)


def offset_check(day, marks, pulses, positions):
    """Second ±60 s count, enumerating deadlines from B and favoring earliest A."""
    counts, deficits = Counter(), []
    chosen = [m for m in marks.values() if m[0][:3] == day]
    for b in chosen:
        for t in range(b[1]+5000, b[2], 5000):
            if b[2] > t+5000:
                continue
            for a in chosen:
                if a[0] == b[0]:
                    continue
                # Earliest feasible limit, including an open boundary in favor of A.
                shift = max(-60000, t-5000-a[2])
                if a[2]+60000 <= t-5000 or a[1]+shift > t-5000 or a[2]+shift > t-2000:
                    continue
                counts["pairs"] += 1
                tc = last(a, pulses)
                if tc is None or a[:2] not in positions or b[:2] not in positions:
                    counts["unknown"] += 1
                    continue
                d = math.dist(positions[a[:2]][0], positions[b[:2]][0])
                sec = (b[2]-tc-shift)/1000 + 2
                motion = (a[2]-a[1]+b[2]-b[1])/1000 + 4
                deficits.append(d - 1600*sec - 2000 - 10*motion)
                counts["compatible"] += deficits[-1] <= 0
    print(day, "offset check", dict(counts), "min shortfall m %.1f" % min(deficits))


def run(folder, log):
    positions = tracks(folder)
    data = parent["read"](folder/"sheet.zip")
    marks = {key: (tag, start, end) for tag, seq in data[0].items() for start, end, key in seq}
    tags = {k[:9]: tag for k, (tag, _, _) in marks.items()}
    pulses = score["clicks"](folder, tags)
    lines = [line.split() for line in log.read_text(encoding="utf-8-sig").splitlines()
             if line.startswith("case ")]
    for day in ("199", "182", "186"):
        earlier(day, data, marks, pulses, positions)
        if day in RUNS:
            offset_check(day, marks, pulses, positions)
        forecasts, contacts, unmatched = [], Counter(), set()
        for _, kb, ka, lag, *rest in lines:
            a, b = marks[ka], marks[kb]
            if b[0][:3] != day:
                continue
            assert b[1]-a[1]-5000 == int(lag)
            x = bounds(a, b, a[1]+5000, b[1]+5000, positions)
            forecasts.append(x)
            if day not in RUNS:
                continue
            for key, m in ((ka, a), (kb, b)):
                if m[:2] not in positions:
                    unmatched.add(key)
                elif positions[m[:2]][1] != m[2]-m[1]:
                    contacts["duration_disagreement"] += 1
            for index, (s, e) in enumerate(RUNS[day]):
                if ((a[1] < e*1000 and a[1]+5000 > s*1000)
                        or (b[1] < e*1000 and b[1]+10000 > s*1000)):
                    contacts["active" if index else "no_sonar"] += 1
        summarize(day+" five-second prefixes", forecasts)
        print("run and link checks", day, dict(contacts), "unlocated 2017", sorted(unmatched))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    run(args.folder, args.log)
