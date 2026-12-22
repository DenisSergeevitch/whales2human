"""T-299. First detected interval of the next regular search train."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
SPAN = {"182": (62236, 108052), "186": (83333, 128792)}


class Train(NamedTuple):
    key: str
    start: int
    end: int
    gap: float
    depth: float
    count: float

    def clean(self):
        return self.end > self.start and 0 < self.count*1000/(self.end-self.start) < 5

    def contained(self):
        return self.count >= 2 and round(self.gap*1000000) <= (self.end-self.start)*1000

    def detector_limits(self):
        return 5 <= self.count <= 5*(self.end-self.start)/1000


class Trial(NamedTuple):
    tag: str
    block: int
    b: Train
    a: Train
    history: tuple
    base: float
    update: float
    keys: tuple

    def loss(self, step):
        return abs(self.b.gap-max(0, self.base+step))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"):
        raise ValueError("Expected MaskingIndicators Supplement_data.csv")
    trains, offsets = defaultdict(list), defaultdict(list)
    labels = Counter()
    seen, repeated = {}, set()
    with path.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            tag = r["ind"][5:]
            if not r["ind"].startswith("sw17_") or tag not in ORIGIN:
                continue
            t = ORIGIN[tag]*1000+round(float(r["sfromtot"])*1000)
            day = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            stamp = datetime.fromisoformat(r["GMTtime"])
            offsets[tag].append(t-round((stamp-day).total_seconds()*1000))
            labels[tag, r["label"]] += 1
            if r["label"] == "RC":
                values = [float(r[k]) if r[k] not in ("NA", "") else math.nan
                          for k in ("ICI_first", "depth_first", "ClickN")]
                end = t+round(float(r["duration"])*1000)
                if t == end:
                    assert r["ClickN"] == "0" and r["ICI_first"] == "NA"
                    labels[tag, "empty"] += 1
                    continue
                key = (tag, t, end, r["depth_first"], r["ClickN"], r["ICI_first"])
                if key in seen:
                    repeated.add(seen[key])
                    labels[tag, "duplicate"] += 1
                    continue
                seen[key] = r[""]
                trains[tag].append(Train(r[""], t, end, *values))
    for tag, seq in trains.items():
        seq.sort(key=lambda r: r.start)
        assert all(x.end <= y.start for x, y in zip(seq, seq[1:]))
        print(tag, "clock ms", min(offsets[tag]), max(offsets[tag]))
    print("marks", labels)
    assert len(set(seen.values())) == len(seen)
    return trains, repeated


def forecast(past, depth):
    typical = median(r.gap for r in past)
    close = min(past, key=lambda r: (abs(r.depth-depth), -r.start))
    return .75*typical+.25*close.gap


def select(day, trains, shift=0):
    lo, hi = [x*1000 for x in SPAN[day]]
    rows = []
    for tag, other in (("a", "b"), ("b", "a")):
        counts = Counter()
        donors = [r._replace(start=r.start+shift, end=r.end+shift)
                  for r in trains[day+other] if r.start+shift >= lo]
        targets = trains[day+tag]
        for i, b in enumerate(targets):
            t = b.start
            past = targets[max(0, i-3):i]
            eligible = [r for r in donors if r.end <= t]
            if not lo <= t < hi:
                counts["outside"] += 1
            elif len(past) < 3 or past[0].start < max(lo, t-600000):
                counts["B history"] += 1
            elif len(eligible) < 4 or eligible[-4].start < t-600000:
                counts["A history"] += 1
            elif not 5000 <= t-eligible[-1].end <= 120000:
                counts["lead"] += 1
            elif not all(math.isfinite(r.depth) and math.isfinite(r.gap) and r.gap > .22
                         for r in past+eligible[-4:]) or not eligible[-1].clean():
                counts["history fields"] += 1
            elif not (math.isfinite(b.depth) and math.isfinite(b.gap)
                      and b.gap > 0 and t+round(1000*b.gap) <= hi):
                counts["target"] += 1
            else:
                a = eligible[-1]
                residual = a.gap-forecast(eligible[-4:-1], a.depth)
                rows.append(Trial(day+tag, (t-lo)//600000, b, a, tuple(past),
                                  forecast(past, b.depth), .25*residual,
                                  tuple(r.key for r in past+eligible[-4:]+[b])))
                counts["kept"] += 1
        if not shift:
            print(day+tag, dict(counts))
    return rows


def report(label, rows):
    if not rows:
        print(label, "empty")
        return
    errors = []
    for r in rows:
        others = [q.update for q in rows if q.tag == r.tag and q is not r]
        errors.append((r.loss(0), r.loss(r.update),
                       abs(median(x.gap for x in r.history)-r.b.gap),
                       abs(r.history[-1].gap-r.b.gap), r.loss(-r.update),
                       mean(r.loss(u) for u in others or [r.update])))
    print(label, len(rows), len({r.a.key for r in rows}),
          sum(e[1] < e[0] for e in errors), sum(e[1] > e[0] for e in errors),
          *(round(mean(v)*1000, 6) for v in zip(*errors)))


def audit(path):
    """Count reported gaps that cannot fit between the audited boundaries."""
    raw, distinct = Counter(), Counter()
    seen = set()
    examples = []
    timeline = defaultdict(list)
    with path.open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            key = tuple(r[k] for k in ("ind", "sfromtot", "duration", "ClickN", "ICI_first"))
            width = round(1e6*float(r["duration"]))
            start = round(1e6*float(r["sfromtot"]))
            gap = round(1e6*float(r["ICI_first"])) if r["ICI_first"] not in ("NA", "") else 0
            count = int(r["ClickN"]) if r["ClickN"] not in ("NA", "") else 0
            if width > 0 and (r["label"] != "RC" or key not in seen):
                timeline[r["ind"]].append((start, start+width, r["label"], count, gap, r[""]))
            if r["label"] != "RC":
                continue
            flags = ["RC"]
            if r["ICI_first"] not in ("NA", "") and float(r["ICI_first"]) > 0:
                flags.append("gap")
                excess = round(1e6*float(r["ICI_first"]))-round(1e6*float(r["duration"]))
                if float(r["ClickN"]) < 2:
                    flags.append("under two")
                if excess > 0:
                    flags.append("long")
                    if count == 1:
                        flags.append("long single")
                if excess > 200000:
                    flags.append("over margin")
                    examples.append((excess, r["ind"], r[""]))
            raw.update(flags)
            if key not in seen:
                distinct.update(flags)
                seen.add(key)
    print("archive", raw, distinct, "largest excess us", max(examples, default=None))
    boundaries(timeline)


def boundaries(timeline):
    groups = defaultdict(Counter)
    for tag, times in timeline.items():
        times.sort()
        day = tag[5:8] if tag[5:] in ORIGIN else "other"
        for i, (s, e, label, n, gap, key) in enumerate(times):
            if label != "RC" or n != 1 or gap <= e-s:
                continue
            counts = groups[day]
            counts["overrun"] += 1
            if i == 0 or i+1 == len(times):
                continue
            prev, nxt = times[i-1], times[i+1]
            if any(x[2] != "RC" or x[3] < 2 for x in (prev, nxt)):
                continue
            if prev[1] > s or e > nxt[0]:
                continue
            if ((i >= 2 and times[i-2][0] == prev[0]) or
                    (i+2 < len(times) and times[i+2][0] == nxt[0])):
                continue
            left, right = s-prev[1], nxt[0]-e
            spans = (left <= gap <= e-prev[0], right <= gap <= nxt[1]-s)
            close = (abs(left-gap) <= 200000, abs(right-gap) <= 200000)
            counts["usable"] += 1
            counts["span", spans] += 1
            counts["close", close] += 1
            if "--rows" in sys.argv:
                print("edge", tag, prev[-1], key, nxt[-1], *map(int, spans+close))
    for day, counts in groups.items():
        print("boundary", day, counts)


def main(path):
    trains, repeated = read(path)
    audit(path)
    lookup = {x.key: x for seq in trains.values() for x in seq}
    for day in SPAN:
        rows = select(day, trains)
        report(day, rows)
        report("target contained", [r for r in rows if r.b.contained()])
        report("all contained", [r for r in rows if all(lookup[k].contained() for k in r.keys)])
        report("detector limits", [r for r in rows if all(
            lookup[k].detector_limits() for k in r.keys)])
        for role, keys in (("B", slice(0, 3)), ("A", slice(3, 7))):
            print(day, role, "past decision", sum(any(
                lookup[k].start+round(1000*lookup[k].gap) > r.b.start
                for k in r.keys[keys]) for r in rows))
        report("no duplicates", [r for r in rows if repeated.isdisjoint(r.keys)])
        for k in "ab":
            report(day+k, [r for r in rows if r.tag.endswith(k)])
        for shift in (-2000, 2000):
            report(day+str(shift), select(day, trains, shift))
        report("first", list({r.a.key: r for r in reversed(rows)}.values()))
        report("clean", [r for r in rows if r.b.gap > .22 and r.b.clean()])
        report("near", [r for r in rows if abs(r.b.depth-r.a.depth) <= 100])
        report("not underway", [r for r in rows if r.update * (
            r.history[-1].gap-r.history[-2].gap) <= 0])
        blocks = {r.block for r in rows}
        if len(blocks) > 1:
            drops = [mean(1000*(r.loss(0)-r.loss(r.update))
                          for r in rows if r.block != block) for block in blocks]
            print(day, "blocks", len(blocks), min(drops), max(drops))
        if "--rows" in sys.argv:
            for r in rows:
                print("row", r.tag, r.block, r.b.key, r.a.key, r.b.start-r.a.end,
                      r.base, r.update, r.b.gap, r.loss(0)-r.loss(r.update))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
