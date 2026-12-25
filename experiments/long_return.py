"""W02 / #211. From a fifth arrival, forecast the tag wearer's remaining trip."""
import argparse
import csv
import hashlib
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from math import prod
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

DEV = "106a 114b 119b 061b 078a 085a 090b".split()
ALT = "106b 114b 119a 061b 078c 085a 090a".split()
SPENT = "091b 097a 100b 115b 133a".split()
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390,
           "119a": 33470, "119b": 31620}
ROLES = "dswp-2014-2016-retagged-maor-2025.csv"
SECOND = 10_000_000
SAMPLE = SECOND // 10
TOL = SECOND // 500  # 2 ms


def checked(root, name):
    for manifest in ("inputs.sha256", "long-return.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, file = line.split()
            if name == file:
                with (root / name).open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() == digest:
                        return root / name
                raise ValueError(f"Unexpected bytes in {name}")
    raise ValueError(f"Missing checksum for {name}")


def annotations(root, tags):
    """Join only the opening, irrespective of the eventual length."""
    calls, labels, voices = defaultdict(list), defaultdict(list), defaultdict(list)
    for file in ("S01/sperm-whale-dialogues.csv", ROLES):
        with checked(root, file).open(encoding="utf-8-sig", newline="") as f:
            for row, r in enumerate(csv.DictReader(f), 2):
                tag = r["REC"][2:6]
                if tag not in tags:
                    continue
                n = int(r["nClicks"])
                # Only 103a needs a full timeline from the retagged table.
                # Some longer calls there outlast its 40 interval columns.
                if file == ROLES and tag != "103a":
                    n = min(n, 5)
                fields = ["TsTo"] + [f"ICI{k}" for k in range(1, n)]
                ts = tuple(accumulate(round(Decimal(r[k])*SECOND) for k in fields))
                if file == ROLES:
                    if r["Tag"][2:] != tag:
                        raise ValueError((tag, row))
                    focal = float(r["Focal"]) == 1
                    if n >= 5:
                        # Preserve exact ties at 0.10 ms (e.g. isolated row 950).
                        ipi = [Decimal(r[f"IPI{k}"] or "0") for k in range(1, 6)]
                        valid = [v for v in ipi if 0 < v < 65535]
                        voice = median(valid) if len(valid) >= 3 else None
                        labels[tag, ts[:5]].append((focal, voice))
                        if focal and voice is not None:
                            voices[tag].append(voice)
                    if tag != "103a":
                        continue
                else:
                    focal = int(r["Whale"]) == 1
                if any(b <= a for a, b in zip(ts, ts[1:])):
                    raise ValueError((file, row))
                calls[tag].append((row, focal, ts))

    def audit(tag, prefix):
        matches = labels[tag, prefix]
        if len(matches) != 1:
            return "unresolved"
        focal, voice = matches[0]
        if focal:
            return "wearer"
        ref = voices[tag]
        if voice is None or len(ref) < 5:
            return "other-unknown"
        return "other-far" if abs(voice - median(ref)) > Decimal(".10") else "other-near"

    return calls, audit


def sensors(root, tag):
    year = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16}.get(tag[:3], 15)
    path = checked(root, f"S06/sw{year}_{tag}prh10.mat")
    data = loadmat(path, variable_names=["fs", "p", "pitch"], squeeze_me=True)
    stop = (RELEASE[tag]-30)*10 if tag in RELEASE else None
    raw = data["p"][:stop].astype(float)
    pitch = np.degrees(data["pitch"][:stop])
    if data["fs"] != 10 or raw.ndim != 1 or raw.shape != pitch.shape or not np.isfinite(raw).all():
        raise ValueError(tag)
    raw[0] = raw[1]
    depth = median_filter(raw, 5, origin=2, mode="nearest")
    depth[:4] = np.nan
    # Each index is the first sample of a possible 5 s visit.
    shallow = (depth <= 10).astype(int)
    visits = np.flatnonzero(np.convolve(shallow, np.ones(50, int), "valid") == 50)
    return depth, pitch, visits


@dataclass(frozen=True)
class Trip:
    tag: str
    row: int
    span: int
    speed: float
    history: tuple
    earlier: tuple
    return_s: float | None  # start of sustained shallow visit, censored at 1,200 s
    later_deep: bool
    audit: str
    caller_row: int | None

    @property
    def away(self):
        return self.return_s is None

    @property
    def fast(self):
        return self.span < SECOND // 2

    @property
    def down(self):
        return self.speed >= .9


def select(tag, calls, audit, sensor, isolated, details):
    depth, pitch, visits = sensor
    marks = sorted((t, i) for i, _, ts in calls for t in ts)
    with Path(__file__).with_name("dive-events.csv").open(encoding="utf-8") as f:
        old_rows = {int(r["dialogue_row"]) for r in csv.DictReader(f) if r["tag"] == "sw"+tag}
    old_trips = {int(np.searchsorted(visits, ts[4] // SAMPLE)): i
                 for i, _, ts in calls if i in old_rows}

    def other(i, start, end):
        a = bisect_left(marks, (start,))
        b = bisect_right(marks, (end, float("inf")))
        return any(j != i for _, j in marks[a:b])

    def copy(i, ts):
        gaps = np.diff(ts[:5])
        return any(i != j and len(u) >= 5 and u[4] <= ts[4] and abs(ts[0]-u[0]) <= SECOND
                   and max(abs(gaps-np.diff(u[:5]))) <= TOL for j, _, u in calls)

    counts = Counter()
    trips = []
    used = set()
    candidates = []
    for i, focal, ts in calls:
        if focal:
            counts["wearer"] += 1
        elif len(ts) < 5:
            counts["short"] += 1
        else:
            candidates.append((ts[4], i, ts))
    for fifth, i, ts in sorted(candidates):
        t = ts[0]
        a, b = t // SAMPLE, fifth // SAMPLE
        # At depth >10 any preceding visit must already be complete.
        v = int(np.searchsorted(visits, b))
        if any(other(i, u-TOL, min(u+TOL, fifth)) for u in ts[:5]) or copy(i, ts):
            reason = "conflict"
        elif isolated and other(i, t, fifth):
            reason = "interleaved"
        elif a < 604 or not np.isfinite(pitch[b-9:b+1]).all():
            reason = "history"
        elif b+12050 > len(depth):
            reason = "followup"
        elif depth[b] <= 10:
            reason = "shallow"
        elif not v:
            reason = "no-prior-visit"
        elif v in used:
            reason = "repeat"
        else:
            used.add(v)
            age = (b - (visits[v-1] + 49)) / 10
            k = round(t/SAMPLE)-10
            speed = float(depth[k] - depth[k-50]) / 5
            prior = [wearer for _, wearer, u in calls if t-60*SECOND <= u[0] < t]
            history = (speed/.5, depth[b]/30, pitch[b-9:b+1].mean()/15,
                       age/120, prior.count(True)/5, prior.count(False)/5)
            # Diagnostic clock stops one second before the first arrival.
            j = np.searchsorted(visits, k-49, side="right")
            earlier = ()
            if j and np.isfinite(pitch[k-9:k+1]).all():
                earlier = (speed/.5, depth[k]/30, pitch[k-9:k+1].mean()/15,
                           (k-visits[j-1]-49)/1200)
            away = v == len(visits) or visits[v] >= b+12000
            later = np.any(depth[b+12050:] > 10)
            return_s = None if away else (visits[v]-b)/10
            trips.append(Trip(tag, i, fifth-t, speed, history, earlier, return_s,
                              bool(later), audit(tag, ts[:5]), old_trips.get(v)))
            reason = "kept"
        counts[reason] += 1
        if details:
            print("selection", tag, i, reason)
    print(tag, len(marks), "clicks", len(calls), "calls", dict(sorted(counts.items())))
    return trips


def baseline(e, library, earlier=False):
    """Smooth the vote on other dates with one long and one short trip."""
    def features(x):
        return x.earlier if earlier else x.history

    def distance(x):
        return sum((a-b)**2 for a, b in zip(features(e), features(x))), x.tag, x.row

    peers = sorted((x for x in library if x.tag[:3] != e.tag[:3] and features(x)), key=distance)[:5]
    if not peers:
        raise ValueError("Need training trips from a different date")
    return (sum(x.away for x in peers)+1)/(len(peers)+2)


def update(p, fast):
    """Double or halve the odds of remaining submerged."""
    return 2*p/(1+p) if fast else p/(2-p)


def gains(e, p, fast):
    return (int(fast == e.away)-int(e.down == e.away),
            (p-e.away)**2 - (update(p, fast)-e.away)**2)


def average(rows):
    return tuple(mean(col) for col in zip(*rows))


def by_day(rows):
    # Each run uses a single view per date, never two tags together.
    days = defaultdict(list)
    for e, p in rows:
        days[e.tag].append((e, p))
    return days


def scores(rows):
    return average(average(gains(e, p, e.fast) for e, p in group)
                   for group in by_day(rows).values())


def rotations(rows, conditional):
    """Rotate tempo in time order. Keep histories, outcomes and date weights fixed."""
    blocks = defaultdict(list)
    days = by_day(rows)
    obs = scores(rows)
    for e, p in rows:
        blocks[e.tag, e.down if conditional else None].append((e, p))
    movable = 0
    options = []
    for group in blocks.values():
        fast = [e.fast for e, _ in group]
        if len(set(fast)) > 1:
            movable += len(group)
        scale = len(group)/(len(days)*len(days[group[0][0].tag]))
        values = []
        for k in range(len(group) if len(set(fast)) > 1 else 1):
            value = average(gains(e, p, fast[i-k]) for i, (e, p) in enumerate(group))
            values.append(tuple(scale*v for v in value))
        options.append(values)
    n = prod(map(len, options))
    shifts = product(*options)
    if n > 100000:
        rng = random.Random(211)
        shifts = [tuple(g[0] for g in options)] + [
            tuple(rng.choice(g) for g in options) for _ in range(9999)]
        n = len(shifts)
    null = [tuple(map(sum, zip(*s))) for s in shifts]
    tails = [sum(a >= b-1e-12 for a in col) for b, col in zip(obs, zip(*null))]
    print("rotate", "date+down" if conditional else "date", movable, "movable",
          n, "shifts, at least observed", *tails, "mean gains", *average(null))


def describe(label, rows):
    group = [e for e, _ in rows]
    if not group:
        print(label, 0)
        return
    daily = by_day(rows)
    base, full, ceiling, confidence, sound, motion = average(
        average(((p-e.away)**2, (update(p, e.fast)-e.away)**2,
                 int(e.fast == e.away and e.down != e.away),
                 (update(p, p > .5)-e.away)**2, int(e.fast == e.away),
                 int(e.down == e.away)) for e, p in items)
        for items in daily.values())
    rates = []
    for flag in (True, False):
        subset = [e for e in group if e.fast == flag]
        rates.append(f"{sum(e.away for e in subset)}/{len(subset)}")
    print(label, len(group), "trips", len(daily), "dates, long fast/slow", *rates,
          "correct sound/motion", sum(e.fast == e.away for e in group),
          sum(e.down == e.away for e in group), f"Brier {base:.6f} {full:.6f}",
          "gains %.6f %.6f" % scores(rows), f"max switch {ceiling:.6f}",
          f"history confidence {confidence:.6f} accuracy {sound:.6f} {motion:.6f}")


def check_decisions(label, rows, early):
    """Compare with the independent recount only after producing predictions."""
    with Path(__file__).with_name("long-return.csv").open(encoding="utf-8") as f:
        reference = [r[1:] for r in csv.reader(f) if r[0] == label]
    # In all three recorded runs there are five neighbors, so p = (votes + 1)/7.
    found = []
    for e, p in rows:
        values = (e.tag, e.row, e.caller_row or "", int(e.fast), int(e.down), int(e.away),
                  round(7*p)-1, round(7*early[e.row])-1)
        found.append(list(map(str, values)))
    if found != reference:
        raise ValueError(f"Check {label} against long-return.csv")
    print(label, len(found), "decisions verified")


def report(label, sample, training=None, details=False):
    library = training if training is not None else sample
    rows = [(e, baseline(e, library)) for e in sample]
    describe(label, rows)
    if not rows:
        return
    daily = by_day(rows)
    for tag, items in daily.items():
        if tag != label:
            describe(tag, items)
    print("audit", dict(Counter(e.audit for e in sample)))
    early = {e.row: baseline(e, library, earlier=True) for e in sample if e.earlier}
    print("W02 overlap", sum(e.caller_row is not None for e in sample),
          "history correct", sum((p > .5) == e.away for e, p in rows),
          "confidence differs", [e.row for e, p in rows if (p > .5) != e.fast])
    print("pre-call majority", len(early), "scored, misses",
          [e.row for e in sample if e.earlier and (early[e.row] > .5) != e.away])
    # Retrospective ranges only. Do not use these extrema to fit a new rule.
    for away in (True, False):
        speeds = [(e.speed, e.row) for e in sample if e.away == away]
        if speeds:
            print("long" if away else "short", "speed and row, min/max",
                  "%.5f %d" % min(speeds), "%.5f %d" % max(speeds))
    if label != "103a":  # 103a has only S19A, so there is no second label.
        describe("agrees", [(e, p) for e, p in rows if e.audit.startswith("other")])
    for name, keep in [("IPI difference", lambda e: e.audit == "other-far"),
                       ("later deep", lambda e: e.later_deep)]:
        describe(name, [(e, p) for e, p in rows if keep(e)])
    if details:
        print("tag row span_ms speed fast down away p updated sound_miss motion_miss later audit"
              " W02 pre pre_pitch_deg return_s")
        for e, p in rows:
            prior = int(early[e.row] > .5) if e.earlier else -1
            tilt = f"{e.earlier[2]*15:.2f}" if e.earlier else "NA"
            follow = ">=1200" if e.away else f"{e.return_s:.1f}"
            print(e.tag, e.row, f"{e.span/10000:.4f}", f"{e.speed:.5f}",
                  int(e.fast), int(e.down), int(e.away), f"{p:.6f}", f"{update(p, e.fast):.6f}",
                  int(e.fast != e.away), int(e.down != e.away), int(e.later_deep), e.audit,
                  int(e.caller_row is not None), prior, tilt, follow)
    effects = [scores(items)[0] for items in daily.values()]
    flips = [mean(s*v for s, v in zip(signs, effects))
             for signs in product((-1, 1), repeat=len(effects))]
    print("date flips at least observed", sum(v >= mean(effects)-1e-12 for v in flips), "/", len(flips))
    rotations(rows, False)
    rotations(rows, True)
    if len(daily) >= 3:
        for tag in daily:
            subset = [e for e in sample if e.tag != tag]
            ref = training if training is not None else subset
            print("omit", tag, "gains %.6f %.6f" % scores([(e, baseline(e, ref)) for e in subset]))
    if label in ("primary", "103a", "spent"):
        check_decisions(label, rows, early)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--later", action="store_true", help="also score 103a and spent 10 Hz dates")
    args = parser.parse_args()
    tags = set(DEV + ALT + (SPENT + ["103a"] if args.later else []))
    calls, audit = annotations(args.root, tags)

    def run(label, views, isolated=False, training=None):
        if len({tag[:3] for tag in views}) != len(views):
            raise ValueError("Multiple views of the same date")
        print("\n", label)
        sample = []
        for tag in views:
            sample.extend(select(tag, calls[tag], audit, sensors(args.root, tag), isolated, args.details))
        report(label, sample, training, args.details)
        return sample

    primary = run("primary", DEV)
    run("alternate", ALT)
    run("isolated", DEV, isolated=True)
    if args.later:
        run("103a", ["103a"], training=primary)
        run("spent", SPENT, training=primary)


if __name__ == "__main__":
    main()
