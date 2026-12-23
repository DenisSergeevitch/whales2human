"""T-1659. One landmark per receiver dive. Times in integer milliseconds."""
import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from statistics import mean

import rdata

ROOT = Path(sys.argv[1])
M = 60000
CAP = {"199": "2005-07-20", "182": "2017-07-02T00:54", "186": "2017-07-06T08:32"}
HASH = {
    "m.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "b.zip": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "r.csv": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
}


def ms(x):
    return round(float(x)*1000)


def load():
    for name, digest in HASH.items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    table = rdata.read_rda(ROOT/"m.Rd", constructor_dict=classes)["mtab"]
    with open(ROOT/"r.csv") as f:
        starts = {(r["ind"], ms(r["sfromtot"])): ms(r["duration"])
                  for r in csv.DictReader(f)
                  if r["label"] == "BUZZ"}
    with zipfile.ZipFile(ROOT/"b.zip") as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        rows = list(csv.DictReader(io.TextIOWrapper(f)))
    depths, buzz, supported, confirmed = {}, {}, set(), set()
    for day, stop in CAP.items():
        cap = ms(datetime.fromisoformat(stop).replace(tzinfo=timezone.utc).timestamp())
        for letter in ("abc" if day == "199" else "ab"):
            tag = ("sw05_" if day == "199" else "sw17_")+day+letter
            sub = table[table.Tag_ID == tag].sort_values("Start_UTC")
            origin, = {ms(r.Start_UTC)-ms(r.sfromtot) for r in sub.itertuples()}
            key = tag[-4:]
            depths[key] = {ms(r.Start_UTC): float(r.depth_first) for r in sub.itertuples()
                           if ms(r.Start_UTC) < cap}
            # Post hoc consistency check only. These minute totals do
            # not enter a forecast and may include other buzzes.
            bins = {ms(r.sfromtot) for r in sub.itertuples() if r.nBUZZ > 0}
            marks = []
            for line, r in enumerate(rows, 2):
                if r["ind"] == tag:
                    elapsed = ms(r["sfromtot"])
                    start = origin+elapsed
                    duration = float(r["duration"])
                    if any(0 <= elapsed-u < M for u in bins):
                        confirmed.add(line)
                    # Primary already requires an exact 2017 start to the ms.
                    if r["buzztype"].strip() not in ("", "NA") and (
                            day == "199" or any(abs(starts.get((tag, u), -1000)
                                               - ms(duration)) <= 10
                                               for u in range(elapsed-10, elapsed+11))):
                        supported.add(line)
                    marks.append((start+ms(duration), start, line, duration >= 10,
                                  day == "199" or (tag, elapsed) in starts))
            buzz[key] = marks
            print(key, "minutes, marks, unmatched", len(depths[key]), len(marks),
                  sum(not x[-1] for x in marks))
    return depths, buzz, supported, confirmed


def dives(d, counts):
    armed = False
    prev = None
    for u, z in d.items():
        if prev != u-M or not isfinite(z):
            armed = False
        prev = u
        if z <= 20:
            armed = True
        if armed and z >= 100:
            armed = False
            counts["cross"] += 1
            t = u+12*M
            if all(d.get(i, 0) > 20 for i in range(u, t+1, M)) and d[t] >= 100:
                yield t
            else:
                counts["early return, shallow or edge"] += 1


def choose(a, t, shift, records, marks):
    if not records:
        return "coverage"
    j = t-shift-(t-shift-min(records)) % M
    if any(not isfinite(records.get(j-i*M, float("nan"))) for i in range(12)):
        return "coverage"
    result = []
    for lag in (1, 6):
        pool = [x for x in marks[a] if lag*M <= t-shift-x[0] < (lag+5)*M]
        if not pool:
            return "missing "+str(lag)
        e, s, line, long, checked = min(pool, key=lambda x: (-x[0], x[1], x[2]))
        if not checked:
            return "unmatched"
        if any(f <= t and abs(f-e-shift) <= 1000 and abs(u-s-shift) <= 1000
               for k in marks if k != a and k[:3] == a[:3] for f, u, *_ in marks[k]):
            return "copy"
        result.append((line, "L" if long else "S"))
    return tuple(result)


def run(depths, buzz, shift, require=None):
    scores = defaultdict(list)
    choices = {}
    for b, d in depths.items():
        counts = Counter()
        for t in dives(d, counts):
            for a in depths:
                if a == b or a[:3] != b[:3]:
                    continue
                cue = choose(a, t, shift, depths[a], buzz)
                prefix = {k: [x for x in v if x[0]+(shift if k == a else 0) <= t]
                          for k, v in buzz.items()}
                assert cue == choose(a, t, shift, {i:z for i,z in depths[a].items()
                                                   if i+shift <= t}, prefix)
                if isinstance(cue, str):
                    counts[cue] += 1
                    continue
                if require is not None and any(line not in require for line, _ in cue):
                    print("excluded by attribution check", a, cue)
                    continue
                (_, recent), (_, old) = cue
                choices[b, t, a] = cue
                if not all(isfinite(d.get(t+i*M, float("nan"))) for i in range(6)):
                    counts["lost "+recent+old] += 1
                    continue
                counts["scored "+recent+old] += 1
                past, future = [max(d[u+i*M] for i in range(6))-d[u] for u in (t-5*M, t)]
                forecasts = [past]+[max(0, past+(-10 if c == "L" else 10))
                                    for c in (recent, old)]
                errors = [abs(x-future) for x in forecasts]
                scores[b, t].append(errors)
                # Descriptive timing check only, before recorded onset and at issue.
                onset = next(x[1] for x in buzz[a] if x[2] == cue[0][0])+shift
                u = max(i for i in d if i < onset)
                print("motion", shift, recent, round(d[u]-d[u-M], 3), round(d[t]-d[t-M], 3))
                when = datetime.fromtimestamp(t/1000, timezone.utc).strftime("%dT%H:%M:%S")
                print(shift, b, when, a, cue, "past, actual, errors",
                      *(round(x, 3) for x in [past, future]+errors))
        print(shift, b, dict(counts))
    dates = {}
    for day in CAP:
        units = [[mean(c) for c in zip(*v)] for (b,t), v in scores.items() if b[:3] == day]
        if units:
            dates[day] = [mean(c) for c in zip(*units)]
        print(shift, day, len(units), dates.get(day))
    for drop in [None]+list(dates):
        subset = [v for k,v in dates.items() if k != drop]
        if subset:
            x,y,z = map(mean, zip(*subset))
            print(shift, "omit", drop, "MAE and gains", x,y,z,x-y,x-z)
    return choices


if __name__ == "__main__":
    depths, buzz, supported, confirmed = load()
    data = depths, buzz
    base = run(*data, 0)
    for offset in (-15000, 15000):
        alt = run(*data, offset)
        print(offset, "changed", sorted(k for k in base.keys() | alt.keys()
                                        if base.get(k) != alt.get(k)))

    lines = [line for pair in base.values() for line, _ in pair]
    print("same-tag positive minutes", sum(x in confirmed for x in lines), len(lines))
    print("Attribution sensitivity only, original decisions retained without replacement")
    run(*data, 0, require=supported)
