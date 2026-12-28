"""T-3716. Rebuild completed-train forecasts from S299R (Python 3.11+)."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime
from itertools import pairwise, product
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
WINDOW = {"182": (62236, 108052, 80280), "186": (83333, 128792, 101520)}


class Mark(NamedTuple):
    key: int
    start: int
    end: int
    buzz: bool
    good: bool
    ici: float
    depth: float
    speed: float
    lat: float
    lon: float

    @property
    def length(self):
        return (self.end - self.start) / 1000


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned Supplement_data.csv")
    tags = defaultdict(dict)
    counts = Counter()
    with path.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["ind"].removeprefix("sw17_")
            if tag not in ORIGIN:
                continue
            counts["rows"] += 1
            s = ORIGIN[tag]*1000 + round(float(r["sfromtot"])*1000)
            midnight = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            assert (datetime.fromisoformat(r["GMTtime"]) - midnight).total_seconds() == s//1000
            d = round(float(r["duration"])*1000)
            if not d:
                counts["empty"] += 1
                continue
            assert d > 0 and r["label"] in ("BUZZ", "RC")
            buzz = r["label"] == "BUZZ"
            if (s, d, buzz) in tags[tag]:
                counts["duplicate"] += 1
                continue
            fields = ("ICI_med", "depth_first", "vspeed_mean", "Lat_whale", "Lon_whale")
            values = [float(r[k]) if r[k] not in ("", "NA") else math.nan for k in fields]
            good = not buzz and 5 <= float(r["ClickN"]) <= d/200
            tags[tag][s, d, buzz] = Mark(int(r[""]), s, s+d, buzz, good, *values)
            counts[r["label"]] += 1
    print("input", dict(counts))
    out = {k: sorted(v.values(), key=lambda m: m.start) for k, v in tags.items()}
    for rows in out.values():
        assert all(x.end <= y.start for x, y in pairwise(rows))
    return out


def copy_of(m, rows):
    return any(abs(m.start-r.start) <= 1000 and abs(m.end-r.end) <= 1000 for r in rows)


def donor(rows, onset, lo):
    trains = [r for r in rows if r.good and r.start >= lo
              and 60000 <= onset-r.end <= 600000]
    if len(trains) < 2:
        return None
    old, new = trains[-2:]
    if all(math.isfinite(r.ici) and r.ici > 0 for r in (old, new)) and math.isfinite(new.depth):
        return old, new, (new.ici > old.ici) - (new.ici < old.ici)


def margin(a, b):
    u, v, dl = map(math.radians, (a.lat, b.lat, b.lon-a.lon))
    h = math.sin((u-v)/2)**2 + math.cos(u)*math.cos(v)*math.sin(dl/2)**2
    distance = math.hypot(12742000*math.asin(math.sqrt(h)), a.depth-b.depth)
    return (b.start-a.end)/1000 - distance/1450


class Issue(NamedTuple):
    b: Mark
    old: Mark
    new: Mark
    sign: int
    own: tuple
    extra: tuple
    self_sign: int | None
    overlap: bool
    clean: bool


def issue(b, recipient, sender, lo, hi, run):
    t = b.end
    if b.start < lo or t+15000 >= hi:
        return "coverage"
    bs = [m for m in recipient if m.start < t and m.end <= t]
    aa = [m for m in sender if m.start < t and m.end <= t]
    assert bs[-1].key == b.key
    if len(bs) < 2 or bs[-2].start < lo:
        return "previous"
    if not all(map(math.isfinite, (b.depth, b.speed))):
        return "motion"
    cue = donor(aa, b.start, lo)
    if cue is None:
        return "donor"
    old, new, sign = cue
    if copy_of(b, aa) or copy_of(old, bs) or copy_of(new, bs):
        return "shared"
    prior = [(p, q) for p, q in pairwise(bs[:-1]) if p.buzz and q.good
             and p.start >= lo and b.start-p.end <= 600000]
    wait = 7.5
    inputs = [bs[-2]]
    if prior:
        p, q = prior[-1]
        inputs.extend((p, q))
        wait = min(15, (q.start-p.end)/1000)
    own = (math.log1p(b.length), b.depth/200, b.speed,
           math.log1p((b.start-bs[-2].end)/1000), wait/5, not prior, t >= run)
    extra = (new.depth/200, math.log1p(new.length), (b.start-new.end)/300000,
             (new.ici+old.ici)/2)
    overlap = any(r.good and r.start >= lo and math.isfinite(r.ici) and r.ici > 0
                  and min(r.end, new.end)-max(r.start, new.start) >= 5000
                  and abs(r.ici-new.ici) >= 0.1*new.ici for r in bs)
    self_cue = donor(bs, b.start, lo)
    return Issue(b, old, new, sign, own, extra, self_cue[2] if self_cue else None,
                 overlap, not any(copy_of(r, aa) for r in inputs))


class Case(NamedTuple):
    tag: str
    x: Issue
    target: Mark | None
    y: float | None
    unique: bool
    pre: bool


def select(tags, day, offset):
    lo, hi, run = [s*1000 for s in WINDOW[day]]
    cases = []
    for side, other in ("ab", "ba"):
        tag = day+side
        bs = tags[tag]
        aa = [r._replace(start=r.start+offset, end=r.end+offset) for r in tags[day+other]]
        counts = Counter()
        for i, b in enumerate(bs):
            if not b.buzz:
                continue
            counts["buzz"] += 1
            x = issue(b, bs, aa, lo, hi, run)
            if not offset:
                # A new train beginning at issue cannot enter the history.
                fake = b._replace(start=b.end, end=b.end+5000, buzz=False, good=True, key=-1)
                prefixes = [[r for r in rows if r.end <= b.end] for rows in (bs, aa)]
                assert issue(b, *prefixes, lo, hi, run) == x
                assert issue(b, *(p+[fake] for p in prefixes), lo, hi, run) == x
                if isinstance(x, Issue):
                    # Inject a second view of B's buzz on A, completed at issue.
                    copied = prefixes[1]+[b._replace(key=-2)]
                    assert issue(b, prefixes[0], copied, lo, hi, run) == "shared"
            if isinstance(x, str):
                counts[x] += 1
                continue
            q = bs[i+1] if i+1 < len(bs) else None
            reason = ("missing" if q is None else "late" if q.end >= hi else
                      "buzz_next" if q.buzz else "weak" if not q.good else "graded")
            counts[reason] += 1
            y = min(15, (q.start-b.end)/1000) if reason == "graded" else None
            cases.append(Case(tag, x, q, y, bool(q and not copy_of(q, aa)), bool(q and q.end < run)))
        if not offset:
            print(tag, dict(counts))
    return cases


def shift(base, sign, step=0.5):
    return max(0, min(15, base + sign*step))


def predict(x, train, both):
    def features(row):
        return row.own + (row.extra if both else ())

    def rank(r):
        return sum(abs(a-b) for a, b in zip(features(r.x), features(x))), r.x.b.key

    assert len(train) >= 9
    return fmean(r.y for r in sorted(train, key=rank)[:9])


def error(y, value):
    return (y-value)**2


class Forecast(NamedTuple):
    case: Case
    own: float
    context: float

    def saving(self, y, sign=None):
        sign = self.case.x.sign if sign is None else sign
        return error(y, self.context)-error(y, shift(self.context, sign))


def mean_gain(rows):
    return fmean(r.saving(r.case.y) for r in rows) if rows else math.nan


def rotations(rows):
    totals = []
    for side in "ab":
        groups = defaultdict(list)
        for r in rows:
            if r.case.tag.endswith(side):
                groups[r.case.x.new.end].append(r)
        ordered = [groups[k] for k in sorted(groups)]
        signs = [g[0].case.x.sign for g in ordered]
        assert all(all(r.case.x.sign == s for r in g) for g, s in zip(ordered, signs))
        totals.append([sum(r.saving(r.case.y, s) for g, s in zip(ordered, signs[i:]+signs[:i])
                           for r in g) for i in range(len(signs))])
    values = [a+b for a, b in product(*totals)]
    return sum(v >= values[0]-1e-10 for v in values), len(values)


def secondary(rows):
    """Outcome-dependent checks in checks.md, never used to choose the forecast."""
    data = [(r.context, r.case.x.sign, r.case.y) for r in rows]
    cuts = sorted({0, 15} | {15-c if s > 0 else c for c, s, y in data if s})
    steps = cuts.copy()
    for left, right in pairwise(cuts):
        # On this interval, only still-moving predictions contribute slope.
        moving = [s*(y-c) for c, s, y in data if s and 0 < c+s*(left+right)/2 < 15]
        if moving and left < fmean(moving) < right:
            steps.append(fmean(moving))
    print("best MSE, step", min((fmean(error(y, shift(c, s, step)) for c, s, y in data),
                                 step) for step in steps))
    for sign in (-1, 1):
        sub = [r for r in rows if r.case.x.sign == sign]
        if sub:
            print("sign, N, wins, context, updated", sign, len(sub),
                  sum(r.saving(r.case.y) > 0 for r in sub),
                  fmean(error(r.case.y, r.context) for r in sub),
                  fmean(error(r.case.y, shift(r.context, sign)) for r in sub))
    for label, sub in ((">0", [r for r in rows if r.case.y > 0]),
                       (">=1", [r for r in rows if r.case.y >= 1]),
                       (">1", [r for r in rows if r.case.y > 1])):
        print("delay", label, len(sub), mean_gain(sub))


def report(day, offset, test, train, details):
    train = [r for r in train if r.y is not None]
    forecasts = [Forecast(r, predict(r.x, train, False), predict(r.x, train, True)) for r in test]
    rows = [r for r in forecasts if r.case.y is not None]
    mean = fmean(r.y for r in train)
    losses = [fmean(error(r.case.y, func(r)) for r in rows) for func in (
        lambda r: mean, lambda r: r.own, lambda r: r.context,
        lambda r: shift(r.context, r.case.x.sign),
        lambda r: shift(r.context, -1), lambda r: shift(r.context, 1))]
    print(day, offset, "graded", len(rows), "mean/own/context/updated/minus/plus",
          *(round(v, 6) for v in losses))
    if offset:
        return {r.x.b.key: (r.x.new.key, r.x.sign) for r in test}
    print("tag/sign/graded?", Counter((r.tag, r.x.sign, r.y is not None) for r in test))
    print("distinct old/new, zeros, capped, prior missing",
          len({r.case.x.old.key for r in rows}), len({r.case.x.new.key for r in rows}),
          sum(r.case.y == 0 for r in rows), sum(r.case.y == 15 for r in rows),
          sum(r.case.x.own[-2] for r in rows))
    margins = [margin(r.x.new, r.x.b) for r in test]
    print("missing, nonpositive, min margin", sum(not math.isfinite(m) for m in margins),
          sum(m <= 0 for m in margins), min(filter(math.isfinite, margins), default=None))
    for op in (min, max):
        print(op.__name__, "gain", fmean(r.saving(r.case.y) if r.case.y is not None
              else op(r.saving(0), r.saving(15)) for r in forecasts))
    hours = {r.case.x.b.end//3600000 for r in rows}
    drops = [mean_gain([r for r in rows if r.case.x.b.end//3600000 != h]) for h in hours]
    print("hours", len(hours), min(drops), max(drops), "rotations", rotations(rows))
    first = {}
    for r in rows:
        first.setdefault(r.case.x.new.key, r)
    common = [r for r in rows if r.case.x.self_sign is not None]
    for name, sub in (
        ("a", [r for r in rows if r.case.tag.endswith("a")]),
        ("b", [r for r in rows if r.case.tag.endswith("b")]),
        ("pre", [r for r in rows if r.case.pre]),
        ("overlap", [r for r in rows if r.case.x.overlap]),
        ("clean", [r for r in rows if r.case.x.clean]),
        ("unique", [r for r in rows if r.case.unique]),
        ("first", list(first.values())),
        ("common", common)):
        print(name, len(sub), round(mean_gain(sub), 6))
    print("self", fmean(r.saving(r.case.y, r.case.x.self_sign) for r in common) if common else None)
    secondary(rows)
    if details:
        for r in forecasts:
            c = r.case
            print("case", c.tag, c.x.b.key, c.x.old.key, c.x.new.key, c.x.sign,
                  c.target.key if c.target else None, c.y, r.own, r.context,
                  shift(r.context, c.x.sign), c.x.self_sign, c.x.overlap)
    return {r.x.b.key: (r.x.new.key, r.x.sign) for r in test}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    data = read(args.source)
    original = {}
    for offset in (0, -10000, 10000):
        samples = {day: select(data, day, offset) for day in WINDOW}
        for day, other in (("182", "186"), ("186", "182")):
            cues = report(day, offset, samples[day], samples[other], args.rows)
            if not offset:
                original[day] = cues
            else:
                before = original[day]
                print("lost/added/changed", len(before.keys()-cues.keys()), len(cues.keys()-before.keys()),
                      sum(before[k] != cues[k] for k in before.keys() & cues.keys()))
