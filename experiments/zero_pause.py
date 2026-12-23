"""T-312. Does a short pause identify a prompt regular train?"""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple

ORIGIN = {"sw17_182a": 60953, "sw17_182b": 62236,
          "sw17_186a": 61431, "sw17_186b": 83338}
BOUNDS = {"182": (62236, 108052), "186": (83333, 128792)}


class Mark(NamedTuple):
    key: str
    tag: str
    start: int
    end: int
    label: str
    count: float
    pause: int | None
    depth: float
    rate: float


class Case(NamedTuple):
    b: Mark
    previous: Mark
    a: Mark
    block: int
    base: float
    sign: int
    underway: bool
    outcome: int | None

    def saving(self, y):
        return (self.base-y)**2-(self.base+.05*self.sign-y)**2


def load(path, search):
    expected = ("6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
                if search else "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    if search:
        data = path.read_text(encoding="utf8")
    else:
        with zipfile.ZipFile(path) as z:
            data = z.read("IsojunnoMiller_2018_btab.csv").decode()
    result = defaultdict(list)
    for r in csv.DictReader(io.StringIO(data)):
        if r["ind"] == "NA":
            assert not search and r["sfromtot"] == "NA"
            continue

        def number(k):
            return float(r[k]) if r.get(k) not in (None, "", "NA") else math.nan
        t = round(1000*number("sfromtot"))
        end = t+round(1000*number("duration"))
        pause = number("pausedurl")
        result[r["ind"]].append(Mark(
            r[""], r["ind"], t, end, r.get("label", "BUZZ"), number("ClickN"),
            round(1000*pause) if pause >= 0 else None, number("depth_mean"), number("rMax")))
    for seq in result.values():
        seq.sort(key=lambda m: m.start)
    return result


def link(b, seq, limit=math.inf):
    same = [x for x in seq if x.label == "BUZZ" and
            (x.start, x.end) == (b.start, b.end)]
    if len(same) != 1:
        return "no unique buzz", "-"
    if any(x.start < b.end < x.end for x in seq):
        return "overlap", "-"
    later = [x for x in seq if b.end <= x.start < limit and x.end > x.start]
    if not later:
        return "no follow-up", "-"
    x = later[0]
    if len(later) > 1 and later[1].start == x.start:
        return "tie", x.key
    if x.end > limit:
        return "truncated", x.key
    if x.label != "RC":
        return "other", x.key
    if not 5 <= x.count <= (x.end-x.start)*.005:
        return "quality", x.key
    return ("early" if x.start-b.end < 2000 else "late"), x.key


def category(b):
    if b.pause is None:
        return "missing"
    return "zero" if b.pause == 0 else "short" if b.pause < 2000 else "long"


def audit(buzz, search, details):
    totals, empty = defaultdict(Counter), Counter()
    waits = []
    checks = Counter()
    for tag in sorted(search):
        counts = Counter()
        split = Counter()
        zeros = {x.start for x in search[tag] if x.label == "RC" and x.start == x.end}
        for b in buzz[tag]:
            field = category(b)
            status, key = link(b, search[tag])
            totals[field][status] += 1
            counts[field, status] += 1
            empty[field] += b.end in zeros
            if field == "zero":
                kind = status if status in ("early", "late") else "unknown"
                split[b.end in zeros, kind] += 1
                if kind == "late":
                    edge = [x for x in search[tag] if x.start == b.end and x.label == "RC"]
                    checks["empty only"] += bool(edge) and all(
                        x.count == 0 and x.start == x.end for x in edge)
                    delay = next(x.start for x in search[tag] if x.key == key)-b.end
                    waits.append(delay)
                    if details:
                        print("delay", b.key, key, delay, *(x.key for x in edge))
            if details:
                print("link", b.key, field, status, key, int(b.end in zeros))
        print("tag", tag, len(buzz[tag]), counts["zero", "early"],
              sum(v for (f, _), v in counts.items() if f == "zero"))
        print("split", tag, *(split[z, k] for z in (True, False)
                              for k in ("early", "late", "unknown")))
    for field, counts in totals.items():
        print("archive", field, counts.total(), "empty", empty[field], dict(counts))
    print("delays", len(waits), checks["empty only"], min(waits), max(waits),
          sum(w > 2200 for w in waits))


def forecast(day, buzz, search, details):
    rows = []
    for k in "ab":
        tag = "sw17_"+day+k
        other = "sw17_"+day+("a" if k == "b" else "b")
        lo, hi = (v*1000 for v in BOUNDS[day])
        shift = (ORIGIN[other]-ORIGIN[tag])*1000
        lo, hi = lo-ORIGIN[tag]*1000, hi-ORIGIN[tag]*1000
        count = Counter()
        for i, b in enumerate(buzz[tag]):
            if b.start < lo or b.end+2000 > hi:
                count["outside"] += 1
                continue
            p = buzz[tag][i-1]
            if not i or p.start < lo or not 0 < b.start-p.end <= 600000:
                count["B history"] += 1
                continue
            donors = [(a.end, j) for j, a in enumerate(buzz[other])
                      if 30000 <= b.start-a.end-shift <= 600000]
            if not donors:
                count["no A"] += 1
                continue
            j = max(donors)[1]
            a, q = buzz[other][j], buzz[other][j-1]
            if not j or q.start+shift < lo or not 0 < a.start-q.end <= 600000:
                count["A history"] += 1
                continue
            if b.pause is None or p.pause is None or p.end+p.pause > b.start:
                count["pause"] += 1
                continue
            if any(not math.isfinite(x.depth) or not 0 < x.rate < math.inf
                   for x in (a, q, p, b)):
                count["fields"] += 1
                continue
            if any(max(abs(x.start+shift-y.start), abs(x.end+shift-y.end)) <= 1000
                   for x in (q, a) for y in (p, b)):
                count["copy"] += 1
                continue
            base = .75 if p.pause < 2000 else .25
            if abs(p.depth-b.depth) > 100:
                base = (base+.5)/2
            sign = int(a.rate > q.rate)-int(a.rate < q.rate)
            status, key = link(b, search[tag], hi)
            y = {"early": 1, "late": 0}.get(status)
            row = Case(b, p, a, (b.end-lo)//600000, base, sign, (b.rate-p.rate)*sign > 0, y)
            rows.append(row)
            count[status] += 1
            if details:
                print("case", b.key, p.key, a.key, q.key, key, status.replace(" ", "_"),
                      category(b), base, sign, row.block, int(row.underway))
        print("selection", tag, len(buzz[tag]), dict(count))
    return rows


def report(label, rows, proxy=False):
    if not rows:
        print(label, "empty")
        return
    errors = []
    for r in rows:
        y = int(r.b.pause < 2000) if proxy else r.outcome
        flags = [q.sign for q in rows if q is not r and q.b.tag == r.b.tag]
        base = r.base-y
        errors.append((y, base**2, (base+.05*r.sign)**2, (base+.05)**2,
                       mean((base+.05*s)**2 for s in flags or [r.sign])))
    print(label, len(rows), len({r.a.key for r in rows}), sum(e[0] for e in errors),
          *(round(mean(v), 8) for v in list(zip(*errors))[1:]),
          round(mean(e[1]-e[2] for e in errors), 8))


def main(buzz, search, details):
    audit(buzz, search, details)
    zeros = {(m.tag, m.start) for seq in search.values() for m in seq
             if m.label == "RC" and m.end == m.start}
    for day in BOUNDS:
        rows = forecast(day, buzz, search, details)
        report(day+" proxy", rows, True)
        known = [r for r in rows if r.outcome is not None]
        report(day+" proxy matched", known, True)
        report(day+" return", known)
        no_empty = [r for r in rows if all((x.tag, x.end) not in zeros
                                          for x in (r.b, r.previous))]
        verified = [r for r in rows if link(r.previous, search[r.b.tag], r.b.start)[0]
                    == ("early" if r.previous.pause < 2000 else "late")]
        for label, subset in [("no empty", no_empty), ("checked history", verified)]:
            report(day+" "+label+" proxy", subset, True)
            report(day+" "+label, [r for r in subset if r.outcome is not None])
        for k in "ab":
            report(day+k, [r for r in known if r.b.tag.endswith(k)])
        report(day+" not underway", [r for r in known if not r.underway])
        report(day+" first", list({r.a.key: r for r in reversed(known)}.values()))
        blocks = {r.block for r in known}
        if len(blocks) > 1:
            drops = [mean(r.saving(r.outcome) for r in known if r.block != block)
                     for block in blocks]
            print(day, "drop", len(blocks), min(drops), max(drops))
        choices = [[r.saving(y) for y in (0, 1)] if r.outcome is None
                   else [r.saving(r.outcome)] for r in rows]
        print(day, "bounds", mean(map(min, choices)), mean(map(max, choices)))


if __name__ == "__main__":
    main(load(Path(sys.argv[1]), False), load(Path(sys.argv[2]), True), "--rows" in sys.argv)
