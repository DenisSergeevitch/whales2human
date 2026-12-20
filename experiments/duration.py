"""T-123. Forecast audited buzz duration in seconds from completed bouts."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

# Recording start minus attachment in seconds, from the #148 clock audit.
OFFSET = {"182a": -282, "182b": 0, "186a": 0, "186b": 5}
SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# S101T: UTC tag starts a, b and earlier release, hours from date midnight.
CLOCK = {"182": ("17:00:35", "17:17:16", "30:00:52"),
         "186": ("17:03:51", "23:08:53", "35:46:32")}


def seconds(clock):
    h, m, s = map(int, clock.split(":"))
    return 3600*h + 60*m + s


@dataclass(frozen=True)
class Bout:
    name: str
    start: float
    duration: float
    depth: float
    speed: float

    @property
    def end(self):
        return self.start + self.duration


def read(path, starts=None, prefix="sw17_", attachment=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected original S101B Data Sheet 1 ZIP")
    if starts is None:
        starts = {day+k: seconds(CLOCK[day][i]) + (0 if attachment else OFFSET[day+k])
                  for day in CLOCK for i, k in enumerate("ab")}
    tags = {k: [] for k in starts}
    with zipfile.ZipFile(path) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf8")):
            key = row["ind"].removeprefix(prefix)
            if key in tags:
                offset = starts[key]
                tags[key].append(Bout(row[""], offset + float(row["sfromtot"]),
                                      float(row["duration"]), float(row["depth_mean"]),
                                      abs(float(row["vspeed_mean"])) if row["vspeed_mean"] != "NA"
                                      else math.nan))
    for rows in tags.values():
        rows.sort(key=lambda x: x.start)
    return tags


def select(key, b, a, strict=False):
    _, begin, stop = map(seconds, CLOCK[key[:3]])
    count = Counter()
    for i, target in enumerate(b):
        if i < 2 or not (0 < target.start-b[i-1].end <= 600 and
                         0 < b[i-1].start-b[i-2].end <= 600):
            count["history"] += 1
            continue
        old, last = b[i-2:i]
        cue = max((x for x in a if x.end <= target.start-30),
                  key=lambda x: x.end, default=None)
        if cue is None or cue.start <= last.end:
            count["timing"] += 1
            continue
        if not begin <= old.start < target.end <= stop:
            count["coverage"] += 1
            continue
        # Exclude nominal equality after selecting, without substituting a donor.
        if strict and round(target.start-cue.end, 6) <= 30:
            count["boundary"] += 1
            continue
        near = abs(last.depth-cue.depth) <= 100
        trend = (last.duration-old.duration)*(cue.duration-last.duration) <= 0
        count["near" if near else "far"] += 1
        yield old, last, cue, target, near, trend
    print(key, len(b), dict(count))


def score(rows, key, label):
    print(key, label, len(rows))
    for old, last, cue, target, _, _ in rows:
        base = (old.duration+last.duration)/2

        def error(d):
            return abs(target.duration-(.75*base+.25*d))

        history = abs(target.duration-base)
        actual = error(cue.duration)
        # Over all nonzero rotations each other row supplies the cue once.
        shifted = (mean(error(r[2].duration) for r in rows if r[3] != target)
                   if len(rows) > 1 else math.nan)
        print("case", label, old.name, last.name, cue.name, target.name,
              history, actual, shifted)
        yield history, actual, shifted


def main(path, attachment, strict):
    tags = read(path, attachment=attachment)
    for day in CLOCK:
        groups = {day+k: list(select(day+k, tags[day+k], tags[day+other], strict))
                  for k, other in ("ab", "ba")}
        leads = []
        for key, rows in groups.items():
            for _, _, cue, target, _, _ in rows:
                shift = OFFSET[key] - OFFSET[cue.name[5:9]] if attachment else 0
                leads.append((round(target.start-cue.end+shift, 6), cue.name, target.name))
        print("recording lead", day, len(leads), sum(x[0] < 30 for x in leads),
              sum(x[0] < 0 for x in leads), min(leads, default=None))
        for label in ("near", "far", "guard"):
            errors = []
            for key, rows in groups.items():
                subset = [r for r in rows if (r[4] == (label != "far"))
                          and (label != "guard" or r[5])]
                errors.extend(score(subset, key, label))
            if errors:
                gains = [h-c for h, c, _ in errors]
                # Each cue falls strictly inside one disjoint recipient gap.
                drops = [(sum(gains)-g)/(len(gains)-1) for g in gains] if len(gains)>1 else [math.nan]
                print("summary", day, label, len(errors), *map(mean, zip(*errors)),
                      "wins", sum(g > 0 for g in gains), "gain", mean(gains),
                      "drop range", min(drops), max(drops))


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--attachment"], ["--strict"]):
        sys.exit("Expected ZIP [--attachment | --strict]")
    main(Path(sys.argv[1]), "--attachment" in sys.argv, "--strict" in sys.argv)
