"""T01. Does a fast incoming opening improve a one-minute departure forecast?"""
import argparse
import csv
import hashlib
import random
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, groupby, pairwise, product
from math import dist, prod
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
EARLY = ("106ab", "114b", "119ab", "061b", "078abc", "085a", "090ab")
LATE = ("091ab", "097a", "100ab", "115b", "133ab", "134a")
# Seconds before the W02 release buffer is subtracted.
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390,
           "119a": 33470, "119b": 31620}
EXTRA = "S14/dswp-2014-2016-retagged-maor-2025.csv"
SEC = 10_000_000  # S01 records up to seven decimal places
TOL = SEC // 500


class Call(NamedTuple):
    row: int
    tag: str
    role: int
    times: tuple[int, ...]

    @property
    def gaps(self):
        return tuple(b - a for a, b in pairwise(self.times[:5]))


class Event(NamedTuple):
    call: Call | None  # time-grid training examples have no call
    features: tuple[float, ...]
    fast: bool
    left: bool
    turning: bool


def checked(root, name):
    lines = (HERE.parent / "inputs.sha256").read_text().splitlines()
    lines.extend((HERE / "inputs.sha256").read_text().splitlines())
    hashes = {f: h for h, f in map(str.split, lines)}
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Wrong input version: {name}")
    return path


def label_audit(root, early_only):
    """A separate consistency check on overlapping labels, never a predictor."""
    def rows(name):
        with checked(root, name).open(newline="") as stream:
            yield from csv.DictReader(stream)

    clicks = Counter(r["codanum"] for r in rows("S13/clickspec.csv"))
    focal = Counter((Decimal(r["Duration"]), clicks[r["codanum"]])
                    for r in rows("S13/codamd.csv") if r["focal"] == "True")
    print(f"{focal.total()} focal codas")
    phases = {"early": EARLY}
    if not early_only:
        phases["later"] = LATE
    for label, phase in phases.items():
        days = {day[:3] for day in phase}
        calls = [(r["Whale"], (Decimal(r["Duration"]), int(r["nClicks"])))
                 for r in rows("S01/sperm-whale-dialogues.csv") if r["REC"][2:5] in days]
        seen = Counter(key for _, key in calls)
        roles = Counter(role for role, key in calls if seen[key] == focal[key] == 1)
        print(label, "unique exact matches by role:", dict(roles), "of", len(calls))


def dialogues(root, days, name="S01/sperm-whale-dialogues.csv"):
    groups = defaultdict(list)
    with checked(root, name).open(newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in days:
                continue
            if name == EXTRA:
                focal = float(r["Focal"])
                if r["Tag"] != "sw" + tag or focal != (r["Whale"] == "1"):
                    raise ValueError(f"Conflicting S14 tag or role at row {row}")
            fields = ["TsTo"] + [f"ICI{i}" for i in range(1, int(r["nClicks"]))]
            times = tuple(accumulate(int(Decimal(r[k]) * SEC) for k in fields))
            groups[tag].append(Call(row, tag, int(r["Whale"]), times))
    return groups


def shared_onsets(root, groups):
    """Use only mutually unique tag/onset keys to check overlapping S14 labels."""
    with checked(root, EXTRA).open(newline="") as stream:
        records = list(csv.DictReader(stream))
    by_key = defaultdict(list)
    for r in records:
        by_key[r["Tag"][2:], int(Decimal(r["TsTo"]) * SEC)].append(r)
    counts, missing = Counter(), Counter()
    for tag, calls in groups.items():
        onsets = Counter(c.times[0] for c in calls)
        for c in calls:
            matches = by_key[tag, c.times[0]]
            if onsets[c.times[0]] == len(matches) == 1:
                other = matches[0]
                counts[other["Focal"]] += 1
                if not other["Focal"]:
                    missing[tag] += 1
                if int(other["Whale"]) != c.role:
                    raise ValueError(f"Different role on S01 row {c.row}")
    print("S01/S14 same tag, onset and role, by focal field:", dict(counts), "missing", dict(missing))


def similar(a, b):
    return all(abs(x - y) < TOL for x, y in zip(a.gaps, b.gaps, strict=True))


def sources(groups, tag):
    """Retrospective audit only. Never selects events or changes predictions."""
    claims = defaultdict(list)
    for other, calls in groups.items():
        if other == tag or other[:3] != tag[:3]:
            continue
        # Narrow candidates by gap one before comparing the other three.
        keys = sorted((b.gaps[0], b) for b in calls if len(b.times) >= 5)
        pairs = []
        for a in groups[tag]:
            if len(a.times) < 5:
                continue
            lo = bisect_left(keys, (a.gaps[0] - TOL,))
            hi = bisect_left(keys, (a.gaps[0] + TOL,))
            for _, b in keys[lo:hi]:
                if similar(a, b):
                    pairs.append((a, b, b.times[0] - a.times[0]))
        for a, b, offset in pairs:
            if b.role != 1:
                continue
            support = [(x.row, y.row) for x, y, delta in pairs
                       if abs(delta - offset) <= SEC // 2 and x != a and y != b]
            if len({x for x, y in support}) >= 2 and len({y for x, y in support}) >= 2:
                claims[a.row].append(b)
    return claims


def conflict(call, marks, prefixes):
    first, *_, decision = call.times[:5]
    for t in call.times[:5]:
        i = bisect_left(marks, (t - TOL,))
        while i < len(marks) and marks[i][0] <= min(t + TOL, decision):
            if marks[i][1] != call.row:
                return True
            i += 1
    lo = bisect_left(prefixes, (first - SEC,))
    hi = bisect_left(prefixes, (first + SEC + 1,))
    return any(a != call and a.times[4] <= decision and similar(a, call)
               for _, a in prefixes[lo:hi])


def sensor_name(tag):
    day = int(tag[:3])
    if day in (106, 114, 119):
        year = 14
    elif day in (103, 115, 133, 134):
        year = 16
    else:
        year = 15
    suffix = "13" if tag in ("133b", "134a") else "10"
    return f"sw{year}_{tag}prh{suffix}.mat"


def sensor(root, tag):
    path = checked(root, "S06/" + sensor_name(tag))
    data = loadmat(path, squeeze_me=True, variable_names=["p", "fs", "pitch"])
    fs = float(data["fs"])
    if fs not in (10, 12.5):
        raise ValueError(f"Unexpected rate on {tag}")
    step = round(SEC / fs)
    pressure = data["p"]
    if tag in RELEASE:
        pressure = pressure[:int((RELEASE[tag] - 30) * fs)]
    pressure[0] = pressure[1]
    # A centered window shifted two samples back ends exactly at i.
    depth = median_filter(pressure, 5, origin=2, mode="nearest")
    for i in np.flatnonzero(~np.isfinite(pressure)):
        depth[i:i + 5] = np.nan
    depth[:4] = np.nan
    pitch = np.degrees(data["pitch"][:len(depth)])
    return depth, pitch, step


def crossing(depth, decision, step):
    """A real sample within 60 s reaches 30 m, then >20 m through 10 s."""
    start = decision // step + 1
    stop = (decision + 60 * SEC) // step + 1
    for i in np.flatnonzero(depth[start:stop] >= 30) + start:
        end = i + 10 * SEC // step
        if end < len(depth) and np.all(depth[i:end+1] > 20):
            return int(i)
    return None


def opportunities(calls, trace, allow_turns, *, grid=False, audit=False, details=False):
    depth, pitch, step = trace
    marks = sorted((t, c.row) for c in calls for t in c.times)
    starts = sorted((c.times[0], c.role) for c in calls)
    prefixes = sorted((c.times[0], c) for c in calls if len(c.times) >= 5 and min(c.gaps) > 0)
    counts = Counter(total=len(calls), wearer=sum(c.role == 1 for c in calls))
    eligible = [c for _, c in prefixes if c.role > 1]
    counts["short"] = len(calls) - counts["wearer"] - len(eligible)

    if grid:
        # Training-only time samples. Do not infer silence from missing marks.
        last = max(c.times[0] for c in calls)
        schedule = [(t, t - SEC // 2, None) for t in range(70 * SEC, last + 1, 70 * SEC)
                    if t >= marks[0][0]]
        counts = Counter(total=len(schedule))
    else:
        schedule = sorted((c.times[4], c.times[0], c) for c in eligible)

    def state(t):
        i = t // step
        j = (t - 5 * SEC) // step
        speed = (depth[i] - depth[j]) / 5
        angle = pitch[(t - SEC) // step + 1:i + 1].mean()
        return speed, angle

    events = []
    available = 0
    positives, before_spacing = Counter(), Counter()
    for t, onset, c in schedule:
        i = t // step
        lo, hi = (onset - 10 * SEC) // step, (t + 70 * SEC) // step
        if c and conflict(c, marks, prefixes):
            counts["conflict"] += 1
            continue
        if (lo < 4 or hi >= min(len(depth), len(pitch))
                or not np.isfinite(depth[lo:hi+1]).all() or not np.isfinite(pitch[lo:hi+1]).all()):
            counts["coverage"] += 1
            continue
        speed, angle = state(t)
        prior_speed, prior_angle = state(onset)
        turning = max(speed, prior_speed) >= .2 or min(angle, prior_angle) <= -5
        if depth[(onset - 5 * SEC) // step:i+1].max() > 10:
            status = "deep"
        elif turning and not allow_turns:
            status = "underway"
        elif t < available:
            status = "lockout"
        else:
            status = "used"
        counts[status] += 1
        if status != "used" and not audit:
            continue
        hit = crossing(depth, t, step)
        fast = t - onset < SEC // 2
        if hit is not None:
            positives[status] += 1
        if status in ("used", "lockout"):
            before_spacing["fast" if fast else "slow"] += 1
        if details and c and (status == "used" or (status == "underway" and hit is not None)):
            peak = depth[i+1:(t + 60 * SEC) // step + 1].max()
            reached = "-" if hit is None else f"{hit * step / SEC:.2f}"
            print(f"  {c.row} {status} fifth_s={t/SEC:.5f} span_ms={(t-onset)*1000/SEC:.4f} "
                  f"prior_pitch={prior_angle:.4f} pitch5={angle:.4f} depth5={depth[i]:.3f} "
                  f"peak60={peak:.3f} crossing_s={reached}")
        if status != "used":
            continue

        available = t + 70 * SEC
        j = i
        while j >= 4 and depth[j] <= 10 and (i - j) * step < 60 * SEC:
            j -= 1
        shallow = min(60, (i - j) * step / SEC)
        lo = bisect_left(starts, (onset - 30 * SEC,))
        hi = bisect_left(starts, (onset,))
        history = [role for _, role in starts[lo:hi]]
        own = history.count(1)
        features = (depth[i] / 5, speed / .5, angle / 15,
                    (angle - state(t - 5 * SEC)[1]) / 15,
                    shallow / 30, own / 5, (len(history) - own) / 5)
        events.append(Event(c, features, fast, hit is not None, turning))
    if audit:
        print("  endpoint by stage", calls[0].tag, dict(positives))
        print("  Before spacing (can overlap)", dict(before_spacing))
    return events, counts


def forecast(train, event):
    def rank(peer):
        # Stable sort keeps date and grid order for training without calls.
        return dist(peer.features, event.features), peer.call.row if peer.call else 0

    near = sorted(train, key=rank)[:10]
    if not near:
        raise ValueError("No training neighbors")
    p = (sum(a.left for a in near) + .5) / (len(near) + 1)
    return p, 2 * p / (1 + p)


def rotation_test(gains):
    """Each date is a unit. Rotate only its tempo flags, keeping outcomes fixed."""
    observed = mean(row[0] for row in gains)
    count = prod(map(len, gains))
    if count <= 100_000:
        better = sum(mean(x) >= observed - 1e-12 for x in product(*gains))
    else:
        rng = random.Random(1)
        count = 10_000
        better = 1 + sum(mean(rng.choice(g) for g in gains) >= observed - 1e-12
                         for _ in range(count - 1))
    return observed, better, count


def compare(train, test, details):
    if not (train and test):
        print("Insufficient support for a forecast.")
        return
    baselines, gains, levels = [], [], set()
    for tag, group in groupby(test, lambda e: e.call.tag):
        rows = list(group)
        losses, changes = [], []
        for e in rows:
            p, boosted = forecast(train, e)
            levels.add(p)
            losses.append((p - e.left)**2)
            changes.append(losses[-1] - (boosted - e.left)**2)
            if details:
                q = boosted if e.fast else p
                print(f"score {e.call.row}: y={int(e.left)} base={p:.6f} sound={q:.6f} "
                      f"errors={(p-e.left)**2:.6f},{(q-e.left)**2:.6f}")
        base = mean(losses)
        shifts = [mean(change * rows[(i + k) % len(rows)].fast
                       for i, change in enumerate(changes)) for k in range(len(rows))]
        baselines.append(base)
        gains.append(shifts)
        print(f"{tag}  base={base:.6f} sound={base-shifts[0]:.6f} gain={shifts[0]:+.6f}")
    gain, tail, n = rotation_test(gains)
    base = mean(baselines)
    print(f"Baseline levels: {len(levels)}")
    print(f"Date mean: base={base:.6f} sound={base-gain:.6f} gain={gain:+.6f} "
          f"rotation mean={mean(map(mean, gains)):+.6f} tail={tail}/{n}")
    if len(gains) > 1:
        drops = [mean(g[0] for g in gains[:i] + gains[i+1:]) for i in range(len(gains))]
        print(f"Omit one date: {min(drops):+.6f} to {max(drops):+.6f}")


def rates(events):
    fast = [e.left for e in events if e.fast]
    slow = [e.left for e in events if not e.fast]
    return f"fast {sum(fast)}/{len(fast)} slow {sum(slow)}/{len(slow)}"


def collect(root, groups, dates, first, turns, details):
    result, paired = [], []
    total = Counter()
    clicks = 0
    for choices in dates:
        tag = choices[:3] + (choices[3] if first else choices[-1])
        clicks += sum(len(c.times) for c in groups[tag])
        events, counts = opportunities(groups[tag], sensor(root, tag), turns,
                                       audit=not (first or turns), details=details)
        claims = sources(groups, tag)
        disputed = [a.row for a in groups[tag] if a.role == 1 and a.row in claims]
        print(tag, dict(counts), rates(events), "dual wearer credits", len(disputed))
        total.update(counts)
        result.extend(events)
        for e in events:
            matches = claims[e.call.row]
            if len(matches) == 1:
                paired.append(e)
            if details:
                print(f"case {e.call.row} fast={int(e.fast)} y={int(e.left)} "
                      f"turn={int(e.turning)} other_wearer_rows={[b.row for b in matches]}")
                for b in matches:
                    delta = max(abs(x-y) for x, y in zip(e.call.gaps, b.gaps, strict=True))
                    print(f"  pair {e.call.row}/{b.row} max_gap_difference_ms={delta*1000/SEC:.4f} "
                          f"click_counts={len(e.call.times)}/{len(b.times)}")
    print("Click marks:", clicks)
    print("Total", dict(total), rates(result))
    print("Single cross-tag claimant:", rates(paired))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing S01, S06 and optional S13/S14")
    parser.add_argument("--details", action="store_true", help="show rows, angles, crossings and errors")
    parser.add_argument("--early-only", action="store_true", help="read only the seven early dates")
    parser.add_argument("--labels", action="store_true", help="only check role coding against S13")
    parser.add_argument("--extra", action="store_true", help="test S14 sw103a separately")
    args = parser.parse_args()
    if args.extra and (args.early_only or args.labels):
        parser.error("Run --extra separately from --early-only and --labels")
    if args.labels:
        label_audit(args.root, args.early_only)
        raise SystemExit
    dates = EARLY if args.early_only else EARLY + LATE
    groups = dialogues(args.root, {day[:3] for day in dates})
    evaluation, target = LATE, groups
    variants = [("Primary", False, False), ("Allow turns", False, True)]
    if args.extra:
        shared_onsets(args.root, groups)
        evaluation = ("103a",)
        target = dialogues(args.root, {"103"}, EXTRA)
        print("Separate date: evaluation rows refer to S14, training rows to S01.")
    else:
        variants.append(("First tag", True, False))
    for title, first, turns in variants:
        print("\n" + title)
        train = collect(args.root, groups, EARLY, first, turns, args.details)
        if not args.early_only:
            test = collect(args.root, target, evaluation, first, turns, args.details)
            compare(train, test, args.details)
        if not first and not turns:
            print("\nTime-grid training control")
            grid = []
            for day in EARLY:
                tag = day[:3] + day[-1]
                rows, counts = opportunities(groups[tag], sensor(args.root, tag), False, grid=True)
                print(tag, dict(counts), "departures", sum(e.left for e in rows))
                grid.extend(rows)
            print("Grid departures:", sum(e.left for e in grid), "/", len(grid))
            if not args.early_only:
                compare(grid, test, args.details)
