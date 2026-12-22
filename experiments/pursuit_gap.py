"""Predict signed vertical velocity at a marked pursuit onset. Times in UTC seconds."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter
from pathlib import Path
from statistics import mean
from typing import NamedTuple


# Recording start minus attachment in seconds, from the #148 clock audit.
OFFSET = {"182a": -282, "182b": 0, "186a": 0, "186b": 5}
SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def sec(h, m, s=0):
    return 3600*h + 60*m + s


# Tag-on A, tag-on B, earlier release, baseline start and stop.
DATES = {
    "182": (sec(17, 0, 35), sec(17, 17, 16), sec(30, 0, 52), sec(17, 36), sec(22, 18)),
    "186": (sec(17, 3, 51), sec(23, 8, 53), sec(35, 46, 32), sec(23, 40), sec(28, 12)),
}
TAGS = [d+k for d in DATES for k in "ab"]


class Buzz(NamedTuple):
    id: str
    start: float
    end: float
    rate: float
    z: float
    v: float


def load(path, attachment=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected original Data Sheet 1 ZIP")
    tags = {k: [] for k in TAGS}
    with zipfile.ZipFile(path) as archive:
        with archive.open("IsojunnoMiller_2018_btab.csv") as raw:
            for r in csv.DictReader(io.TextIOWrapper(raw, encoding="utf8")):
                k = r["ind"].removeprefix("sw17_")
                if k not in tags:
                    continue
                start = DATES[k[:3]][int(k[-1] == "b")] + float(r["sfromtot"])
                if not attachment:
                    start += OFFSET[k]
                rate = math.nan if r["rMax"] == "NA" else float(r["rMax"])
                tags[k].append(Buzz(r[""], start, start+float(r["duration"]), rate,
                                    float(r["depth_mean"]), float(r["vspeed_mean"])))
    for rows in tags.values():
        rows.sort(key=lambda r: r.start)
    return tags


class Trial(NamedTuple):
    tag: str
    ids: tuple
    gap: float
    direction: int
    sign: int
    v: float
    target: float
    baseline: bool

    def errors(self, sign):
        shared = self.v/2 + .1*self.direction
        update = .1*self.direction*sign
        return tuple(abs(self.target-x) for x in
                     (self.v/2, shared, shared+update, shared-update))

    @property
    def gain(self):
        _, shared, cue, _ = self.errors(self.sign)
        return shared-cue


def select(tags, k):
    _, begin, end, lo, hi = DATES[k[:3]]
    b = tags[k]
    a = tags[k[:3]+("b" if k[-1] == "a" else "a")]
    counts = Counter()
    for i, target in enumerate(b):
        t = target.start
        if not i or not 0 < t-b[i-1].end <= 600:
            counts["B history"] += 1
            continue
        prior = b[i-1]
        j = max((n for n, x in enumerate(a) if 30 <= t-x.end <= 600),
                key=lambda n: a[n].end, default=None)
        if j is None:
            counts["no A"] += 1
            continue
        if not j or not 0 <= a[j].start-a[j-1].end <= 600:
            counts["A history"] += 1
            continue
        old, cue = a[j-1:j+1]
        bouts = old, cue, prior, target
        if any(not begin <= x.start < x.end <= end for x in bouts):
            counts["coverage"] += 1
            continue
        if not (old.rate > 0 and cue.rate > 0 and math.isfinite(target.v)
                and all(math.isfinite(x.z) and math.isfinite(x.v) for x in bouts[:-1])):
            counts["fields"] += 1
            continue
        counts["eligible"] += 1
        yield Trial(k, tuple(x.id for x in bouts), t-prior.end,
                    (cue.z > prior.z)-(cue.z < prior.z),
                    (cue.rate > old.rate)-(cue.rate < old.rate),
                    prior.v, target.v, all(lo <= x.start and x.end <= hi for x in bouts))
    print("selection", k, len(b), dict(counts))


def summary(rows, label, details=True):
    contrasts = {}
    cells = {}
    for k in TAGS:
        gains = []
        for long in (False, True):
            cell = [r for r in rows if r.tag == k and (r.gap > 120) == long]
            if not cell:
                if details:
                    print(label, k, long, "empty")
                continue
            gains.append(mean(r.gain for r in cell))
            if details:
                errors = [mean(c) for c in zip(*(r.errors(r.sign) for r in cell))]
                # Over all cyclic offsets every sign visits every case once.
                null = mean(r.errors(s.sign)[2] for r in cell for s in cell)
                cells[k, long] = (*errors, null, gains[-1])
                print(label, k, "long" if long else "short", len(cell),
                      *(round(x, 5) for x in (*errors, null, gains[-1])))
        if len(gains) == 2:
            contrasts[k] = gains[1]-gains[0]
    if len(contrasts) != 4:
        if details:
            print(label, "incomplete", contrasts)
        return None
    if details:
        for d in DATES:
            print(label, d, "contrast", mean(contrasts[d+k] for k in "ab"))
        for long in (False, True):
            block = [cells[k, long] for k in TAGS]
            print(label, "pooled", "long" if long else "short",
                  *(round(mean(column), 6) for column in zip(*block)))
        print(label, "individual", contrasts)
    return mean(contrasts.values())


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--attachment"]):
        sys.exit("Expected ZIP [--attachment]")
    tags = load(Path(sys.argv[1]), bool(sys.argv[2:]))
    rows = [r for k in TAGS for r in select(tags, k)]
    by_id = {x.id: x for series in tags.values() for x in series}
    for date in DATES:
        leads = []
        for r in rows:
            if r.tag[:3] == date:
                cue, target = by_id[r.ids[1]], by_id[r.ids[3]]
                shift = OFFSET[r.tag] - OFFSET[cue.id[5:9]] if sys.argv[2:] else 0
                leads.append((round(target.start-cue.end+shift, 6), cue.id, target.id))
        print("recording lead", date, len(leads), sum(x[0] < 30 for x in leads),
              sum(x[0] < 0 for x in leads), min(leads, default=None))
    print("n B shared cue reverse rotation gain (m/s)")
    print("contrast", summary(rows, "full"))
    print("guard", summary([r for r in rows if r.v*r.direction <= 0], "guard"))
    print("baseline", summary([r for r in rows if r.baseline], "baseline"))
    counts = Counter(r.ids[1] for r in rows)
    print("distinct donors", len(counts), "most used", counts.most_common(1))
    # Post hoc sensitivity: equal weight per distinct A buzz in each cell.
    for long in (False, True):
        gains = []
        for k in TAGS:
            cell = [r for r in rows if r.tag == k and (r.gap > 120) == long]
            donors = sorted({r.ids[1] for r in cell})
            if donors:
                gains.append(mean(mean(r.gain for r in cell if r.ids[1] == d) for d in donors))
        print("equal donor gain", long, mean(gains) if len(gains) == 4 else None)
    for donor in counts:
        print("omit", donor, summary([r for r in rows if r.ids[1] != donor], "", False))
    for r in rows:
        print("trial", *r.ids, r.gap, r.direction, r.sign, r.v, r.target, int(r.baseline),
              *r.errors(r.sign))
