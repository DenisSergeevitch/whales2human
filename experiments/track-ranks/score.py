"""Match two anonymous tracks across two minutes in the T-2986 tables."""
import csv
import gzip
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
PANELS = {
    "Blake": ("20171129", "20180610", ["BLE2017-501"]),
    "Other": ("20180612", "20181104", ["HAT2018-381", "WIL2018-379",
                                     "SAV2018-505", "JAX2018-494"]),
}


def rows(kind, site):
    with gzip.open(DATA / kind / (site + ".csv.gz"), "rt") as f:
        yield from csv.DictReader(f)


def angle(a, b):
    return abs((a - b + 1800) % 3600 - 1800)  # tenths of a degree


def credit(difference):
    return 1 if difference > 0 else 0 if difference < 0 else 0.5


def compare(window):
    (a, b), _, (c, d) = window
    bearings = [(round(float(x["bearing"]) * 10), round(float(y["bearing"]) * 10))
                for x, y in window]
    (i, j), _, (k, l) = bearings
    geometry = credit(angle(i, l) + angle(j, k) - angle(i, k) - angle(j, l))

    def rank(field):
        return credit((float(a[field]) - float(b[field])) *
                      (float(c[field]) - float(d[field])))

    return min(angle(x, y) for x, y in bearings), rank("interval"), rank("loud"), geometry


def select(site, start, end, other, counts):
    slow = {r["recording"] for r in rows("slow", site)}
    files = {}
    for r in rows("recordings", site):
        stamp = r["recording"]
        datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        counts["listed"] += 1
        if not start <= stamp[:8] <= end:
            counts["outside"] += 1
        elif (site, stamp[:8]) in other:
            counts["other"] += 1
        elif not r["fit"] or float(r["fit"]) < 70:
            counts["poor fit"] += 1
        elif stamp in slow:
            counts["slow"] += 1
        else:
            files[stamp] = {}
    counts["files"] += len(files)
    minutes = defaultdict(dict)
    for r in rows("whales", site):
        if r["recording"] in files:
            counts["tracks"] += 1
            if (r["steady"] and int(r["steady"]) >= 60 and r["uneven"]
                    and 0.5 <= float(r["uneven"]) < 10):
                files[r["recording"]][int(r["whale"])] = float(r["loud"] or "-inf")
                counts["paced"] += 1
    for r in rows("minutes", site):
        minutes[r["recording"], int(r["whale"])][int(r["minute"])] = r

    for stamp, tracks in files.items():
        for a, b in combinations(sorted(tracks), 2):
            counts["pairs"] += 1
            x, y = minutes[stamp, a], minutes[stamp, b]
            common = x.keys() & y.keys()
            for m in sorted(common):
                counts["starts"] += 1
                if not {m + 1, m + 2} <= common:
                    counts["incomplete"] += 1
                    continue
                w = [(x[t], y[t]) for t in range(m, m + 3)]
                if any(not r["bearing"] or int(r["clicks"] or 0) < 12
                       for pair in w for r in pair):
                    counts["sparse"] += 1
                    continue
                if any(not r["interval"] or not r["loud"] for pair in w[::2] for r in pair):
                    counts["missing"] += 1
                    continue
                separation, pace, level, bearing = compare(w)
                if separation < 200:
                    counts["close"] += 1
                    continue
                yield (site, stamp, a, b, m, separation, min(tracks[a], tracks[b]) >= 20,
                       pace, level, bearing)


def summary(sample, dated=False):
    days = defaultdict(list)
    for row in sample:
        days[row[1][:8]].append(row[-3:])
    if not days:
        print("no windows")
        return
    weeks = defaultdict(list)
    if dated:
        print("UTC date  windows  pace   level  bearing  (percent correct, ties split)")
    totals = []
    for date, scores in sorted(days.items()):
        rates = [100 * mean(column) for column in zip(*scores)]
        totals.append(rates)
        weeks[datetime.strptime(date, "%Y%m%d").isocalendar()[:2]].append(rates[0] - rates[1])
        if dated:
            print(date, f"{len(scores):8}", *(f"{x:7.2f}" for x in rates))
    print(len(sample), "windows on", len(days), "dates in", len(weeks), "weeks")
    print("date means", *(f"{mean(col):.2f}" for col in zip(*totals)))
    for field, index in [("pace", -3), ("level", -2), ("bearing", -1)]:
        counts = Counter(r[index] for r in sample)
        print(field, "correct/reversed/tied", *(counts[v] for v in [1, 0, 0.5]))

    keys = sorted(weeks)

    def gain(draw):
        return sum(sum(weeks[k]) for k in draw) / sum(len(weeks[k]) for k in draw)

    rng = random.Random(2986)
    sims = sorted(gain([rng.choice(keys) for _ in keys]) for _ in range(10000))
    print(f"pace - level {gain(keys):+.2f} pp, 95% [{sims[249]:+.2f}, {sims[9749]:+.2f}]")
    if len(keys) > 1:
        drop = [round(gain([j for j in keys if j != k]), 10) + 0.0 for k in keys]
        print(f"omit one week [{min(drop):+.2f}, {max(drop):+.2f}]")


def robust_tracks():
    """Keep slow tracks and fast tracks that pass on at least one half."""
    keep = set()
    with gzip.open(DATA / "halved.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if (int(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10
                    and 0.8 <= float(r["interval"] or 0) <= 1.2):
                keep.add((r["recorder"], r["recording"], int(r["whale"])))
    for _, _, sites in PANELS.values():
        for site in sites:
            for r in rows("whales", site):
                if float(r["interval"] or 0) > 0.66:
                    keep.add((site, r["recording"], int(r["whale"])))
    return keep


def main():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = line.split()
        if hashlib.sha256((HERE.parents[1] / path).read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    with (DATA / "days.csv").open() as f:
        other = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    keep = robust_tracks()
    out = csv.writer(sys.stdout, lineterminator="\n") if "--cases" in sys.argv else None
    if out:
        out.writerow("site recording a b minute separation_tenths bright pace level bearing".split())
    for name, (start, end, sites) in PANELS.items():
        counts = Counter()
        sample = [row for site in sites for row in select(site, start, end, other, counts)]
        if out:
            out.writerows(sample)
            continue
        print(name, dict(sorted(counts.items())))
        print("scored files, tracks, pairs", len({r[:2] for r in sample}),
              len({(*r[:2], t) for r in sample for t in r[2:4]}), len({r[:4] for r in sample}))
        print("windows by recorder", {s: sum(r[0] == s for r in sample) for s in sites})
        summary(sample, dated=True)
        print("At least 40 degrees")
        summary([r for r in sample if r[5] >= 400])
        print("Both at least 20 dB")
        summary([r for r in sample if r[6]], dated=True)
        print("Fast tracks checked with half their clicks")
        summary([r for r in sample if all((*r[:2], t) in keep for t in r[2:4])])

        # Post-score diagnostics. How much comes from the choice of dates?
        if sample:
            print("Window-weighted gain, pp", round(100 * mean(r[7] - r[8] for r in sample), 2))
        dates = sorted({r[1][:8] for r in sample if r[6]})
        if dates:
            gains = [mean(r[7] - r[8] for r in sample if r[1].startswith(d)) for d in dates]
            print("All windows on dates with a loud pair, gain in pp", round(100 * mean(gains), 2))


if __name__ == "__main__":
    main()
