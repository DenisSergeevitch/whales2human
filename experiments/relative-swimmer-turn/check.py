"""Sign of a Norwegian swimmer's turn before and after removing the other turn."""

import csv
import gzip
import hashlib
import sys
import zlib
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import UTC, datetime
from math import atan2, cos, degrees, isfinite, prod, radians, sin
from pathlib import Path
from statistics import mean, median, quantiles
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
MIN = 60000  # milliseconds
PAIRS = {
    "186": ("sw17_186a", "sw17_186b"),
    "241": ("sw19_241a", "sw19_241b"),
    "244": ("sw19_244a", "sw19_245a"),
    "255": ("sw19_255b", "sw19_255c"),
    "259": ("sw19_259a", "sw19_259b"),
}
STREAMS = {
    184: "a6a414d4d455b1c9906db4b6b6d62f76968a4cf955a542886ecc4efe4272ecd8",
    197: "4a3468598f9c97b62243dd52e0907142dccd0589b38404bb8db4e2968c3e1574",
}


class Minute(NamedTuple):
    heading: float
    pitch: float
    depth: float
    baseline: bool
    sonar: bool


def utc(s):
    return round(datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp() * 1000)


def wrap(x):
    return (x + 180) % 360 - 180


def verify(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Expected SHA-256 {expected}")


def rows(path, digest):
    verify(path.read_bytes(), digest)
    with gzip.open(path, "rt") as f:
        yield from csv.DictReader(f)


def inputs():
    data, events = defaultdict(dict), defaultdict(list)
    for r in rows(
        ROOT / "tagged-course/norway/headings.csv.gz",
        "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    ):
        tag = r["tag"]
        if not any(tag in pair for pair in PAIRS.values()):
            continue
        end = utc(r["start_utc"]) + MIN
        if tag == "sw19_241a" and not utc("2019-08-29T11:01") <= end <= utc("2019-08-29T15:30"):
            continue
        if tag.startswith("sw19_259") and end > utc("2019-09-16T15:30"):
            continue
        assert r["usable"] == "yes" and end not in data[tag]
        data[tag][end] = Minute(
            float(r["heading_deg"]),
            float(r["pitch_deg"]),
            float(r["least_depth_m"]),
            r["session"] == "Baseline",
            r["sonar"] == "yes",
        )
    for r in rows(
        ROOT / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
        "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    ):
        if r["label"] == "BUZZ" and float(r["duration"]) > 0:
            t = float(r["GMTtime"])
            events[r["ind"]].append((round(t * 1000), round((t + float(r["duration"])) * 1000)))
    return data, events


def traces(directory, page):
    raw = zlib.decompress((directory / f"{page}.bin").read_bytes())
    verify(raw, STREAMS[page])
    lines = raw.decode("latin1").splitlines()
    h = lines.index("0.599609 G")
    legend = lines.index("0.599609 G", h + 1)
    p = lines.index("0 G", lines.index("0 G", legend) + 1)
    for start, stop in [(h, "0 G"), (p, "1 g")]:
        points = []
        for line in lines[start : lines.index(stop, start)]:
            if line.endswith((" m", " l")):
                x, y, _ = line.split()
                sec = (float(x) / 10 - 69.171) * 16200 / (744.485 - 69.171)
                points.append((sec, 755 - float(y) / 10))
        yield sorted(points)


def angle(points, start, pitch):
    segment = points[bisect_left(points, (start,)) : bisect_left(points, (start + 60,))]
    if len({x for x, _ in segment}) < 3:
        return float("nan")
    samples = []
    for i in range(60):
        t = start + i + 0.5
        x, y = min(segment, key=lambda point: abs(point[0] - t))
        if abs(x - t) > 6.1:
            return float("nan")
        a = 2 * (90 - (y - 307.25) * 180 / 72) if pitch else 100 - (y - 239.833) * 200 / 39.584
        samples.append(radians(a))
    return degrees(atan2(sum(map(sin, samples)), sum(map(cos, samples)))) / (2 if pitch else 1)


def plot(points, grid, offset=0):
    out = {}
    for end, row in grid.items():
        start = (end - MIN - utc("2019-08-29T11:00")) / 1000 - offset
        out[end] = row._replace(
            heading=angle(points[0], start, False), pitch=angle(points[1], start, True)
        )
    return out


def valid(r):
    return isfinite(r.heading) and isfinite(r.pitch)


def calibration(grid, drawn):
    keys = [k for k in grid if valid(grid[k]) and valid(drawn[k])]
    h = [abs(wrap(grid[k].heading - drawn[k].heading)) for k in keys]
    p = [abs(grid[k].pitch - drawn[k].pitch) for k in keys]
    if len(keys) < 100:
        return False
    q = quantiles(h, n=10, method="inclusive")[8]
    print(f"241a n={len(keys)} median/p90 heading {median(h):.3f}/{q:.3f} pitch median {median(p):.3f}")
    return median(h) <= 5 and q <= 20 and median(p) <= 5


def sign(x):
    return 0 if min(abs(x), 180 - abs(x)) <= 1e-8 else (1 if x > 0 else -1)


def issue(ends, tracks, marks, control):
    t = max(ends)
    history = [[track.get(end + i * MIN) for i in (-2, -1, 0)] for end, track in zip(ends, tracks)]
    if not all(r and valid(r) for seq in history for r in seq):
        return "history"
    for track in tracks:
        if any(not r.baseline for k, r in track.items() if k <= t):
            return "session"
        if any(r.sonar for k, r in track.items() if t - 3600000 <= k <= t):
            return "sonar"
    a, b = [seq[-1] for seq in history]
    if min(a.depth, b.depth) < 100 or max(abs(a.pitch), abs(b.pitch)) > 60:
        return "depth/pitch"
    side = sign(wrap(b.heading - a.heading))
    if not side:
        return "axis"
    recent, old = [
        [(x, y) for x, y in marks[0] if limit - MIN < y <= limit]
        for limit in (t - control - 30000, t - control - 210000)
    ]
    if bool(recent) == bool(old):
        return "both" if recent else "neither"
    if any(
        abs(x - u) <= 1000 and abs(y - v) <= 1000 for x, y in recent + old for u, v in marks[1] if v <= t
    ):
        return "duplicate"
    active = any(t - 270000 < y <= t for x, y in marks[1])
    return ("recent" if recent else "old"), side, active


class Grade(NamedTuple):
    caller: str
    time: int
    arm: str
    active: bool
    before: tuple
    after: tuple
    weight: float
    steep: bool
    angles: tuple


def rotation(a, b, side):
    da, db = wrap(a[1] - a[0]), wrap(b[1] - b[0])
    return sign(side * db), sign(side * wrap(db - da))


def vectors(a, b, anchor):
    # Independent calculation. Orient by the cross product at the decision.
    def unit(x):
        return complex(cos(radians(x)), sin(radians(x)))

    def direction(z):
        return 0 if abs(z.imag) <= sin(radians(1e-8)) else (1 if z.imag > 0 else -1)

    s = direction(unit(anchor[1]) / unit(anchor[0]))
    b_turn = unit(b[1]) / unit(b[0])
    gaps = [unit(y) / unit(x) for x, y in zip(a, b)]
    return s * direction(b_turn), s * direction(gaps[1] / gaps[0])


def grade(caller, ends, tracks, decision):
    arm, side, active = decision
    for end, track in zip(ends, tracks):
        for i in (1, 2):
            r = track.get(end + i * MIN)
            if not r or not r.baseline or r.sonar or (i == 2 and not valid(r)):
                return None
    samples = [[track[end + i * MIN] for i in (-2, 0, 2)] for end, track in zip(ends, tracks)]
    a, b = [[r.heading for r in seq] for seq in samples]
    signs = []
    for i in (0, 1):
        segment = a[i : i + 2], b[i : i + 2]
        pair = rotation(*segment, side)
        assert vectors(*segment, (a[1], b[1])) == pair
        signs.append(pair)
    weight = prod(cos(radians(r.pitch)) for seq in samples for r in seq)
    steep = any(abs(seq[-1].pitch) > 60 for seq in samples)
    return Grade(
        caller,
        max(ends),
        arm,
        active,
        *signs,
        weight,
        steep,
        (wrap(b[1] - a[1]), wrap(a[2] - a[1]), wrap(b[2] - b[1])),
    )


def sample(pair, data, events, shift=0, control=0, audit=False):
    tracks = [{k + d: v for k, v in data[tag].items()} for tag, d in zip(pair, (shift, 0))]
    marks = [[(x + d, y + d) for x, y in events[tag]] for tag, d in zip(pair, (shift, 0))]
    flow, cases = Counter(), []
    for caller in pair:
        origin = min(tracks[1])
        for a in sorted(tracks[0]):
            b = origin + ((a - origin + 29999) // MIN) * MIN
            t = max(a, b)
            decision = issue((a, b), tracks, marks, control)
            if isinstance(decision, str):
                flow[decision] += 1
                continue
            if audit:
                prefix = [{k: r for k, r in track.items() if k <= t} for track in tracks]
                past = [[(x, y) for x, y in rows if y <= t] for rows in marks]
                assert issue((a, b), prefix, past, control) == decision
            g = grade(caller, (a, b), tracks, decision)
            if g is None:
                flow["lost-" + decision[0]] += 1
            else:
                cases.append(g)
                flow[decision[0]] += 1
        tracks.reverse()
        marks.reverse()
    assert flow.total() == sum(map(len, tracks))
    return cases, flow


def contrast(cases, mode="primary"):
    arms = []
    for arm in ("recent", "old"):
        rows = [g for g in cases if g.arm == arm]
        if not rows:
            return None
        weights = [1 if mode == "unit" else g.weight for g in rows]
        arms.append(
            [
                sum(
                    w * (g.after[i] - (0 if mode == "future" else g.before[i]))
                    for w, g in zip(weights, rows)
                )
                / sum(weights)
                for i in range(2)
            ]
        )
    return tuple(x - y for x, y in zip(*arms))


def fmt(pair):
    return "NA" if pair is None else "/".join(f"{v:+.4f}" for v in pair)


def summarize(groups, mode):
    other = []
    print(mode, "recent old changed tied B/relative")
    for group, rows in groups.items():
        selected = [
            g for g in rows if not (mode == "level" and g.steep) and not (mode == "no-B" and g.active)
        ]
        score = contrast(selected, mode)
        if group != "241" and score:
            other.append(score)
        n = sum(g.arm == "recent" for g in selected)
        print(
            group,
            n,
            len(selected) - n,
            sum(g.after[0] != g.after[1] for g in selected),
            sum(0 in g.after for g in selected),
            fmt(score),
        )
    if len(other) > 1:
        leave = [tuple(map(mean, zip(*(other[:i] + other[i + 1 :])))) for i in range(len(other))]
        print(
            "others",
            fmt(tuple(map(mean, zip(*other)))),
            "omit min/max",
            fmt(tuple(map(min, zip(*leave)))),
            fmt(tuple(map(max, zip(*leave)))),
        )


def run(directory):
    data, events = inputs()
    a, b = PAIRS["241"]
    drawn = plot(list(traces(directory, 184)), data[a])
    points = list(traces(directory, 197))
    approved = calibration(data[a], drawn)
    data[b] = plot(points, data[a])
    groups = {}
    for group, pair in PAIRS.items():
        if group == "241" and not approved:
            print("241 abstain")
            continue
        cases, flow = sample(pair, data, events, audit=True)
        groups[group] = cases
        print(group, "A ends", flow.total(), dict(flow))
        hits = [
            (g.caller, x, y)
            for g in cases
            for x, y in events[g.caller]
            if 30000 <= g.time - y < 90000 or 210000 <= g.time - y < 270000
        ]
        print(
            "distinct times",
            len({g.time for g in cases}),
            "mark uses/distinct",
            len(hits),
            len(set(hits)),
        )
        for caller in pair:
            rows = [g for g in cases if g.caller == caller]
            print(
                caller,
                "recent/old",
                sum(g.arm == "recent" for g in rows),
                sum(g.arm == "old" for g in rows),
                fmt(contrast(rows)),
            )
        for arm in ("recent", "old"):
            rows = [g for g in cases if g.arm == arm]
            print(arm, "future (B,relative)", sorted(Counter(g.after for g in rows).items()))
            for g in rows:
                if g.after[0] != g.after[1]:
                    print(
                        "example",
                        g.caller,
                        datetime.fromtimestamp(g.time / 1000, UTC),
                        "B-A, dA, dB",
                        *(round(v, 2) for v in g.angles),
                        g.after,
                    )
                    break
        # After scoring: a directed turn can pass alignment or opposition.
        for arm in ("recent", "old"):
            rows = [g for g in cases if g.arm == arm]
            discrepancies = wider = 0
            for g in rows:
                gap, da, db = g.angles
                diff = abs(wrap(gap + db - da)) - abs(gap)
                direction = 0 if abs(diff) <= 1e-8 else (1 if diff > 0 else -1)
                discrepancies += direction != g.after[1]
                wider += direction > 0
            print("after scoring", arm, "wider", wider, "different from directed", discrepancies)
    print("Prefix and vector checks passed on", sum(map(len, groups.values())), "grades")
    for mode in ("primary", "future", "unit", "level", "no-B"):
        summarize(groups, mode)
    for shift, control in [(0, 180), (-15, 0), (15, 0), (-150, 0), (150, 0)]:
        revised = {}
        for name in groups:
            delta = shift if abs(shift) != 150 or name == "259" else 0
            revised[name] = sample(PAIRS[name], data, events, delta * 1000, control * 1000)[0]
        summarize(revised, f"clock {shift:+} s, earlier by {control} s")
    if approved:
        for mode, changes in [
            ("draw both", {a: drawn}),
            ("plot -3", {b: plot(points, data[a], -3)}),
            ("plot +3", {b: plot(points, data[a], 3)}),
        ]:
            summarize({"241": sample((a, b), data | changes, events)[0]}, mode)

        # Added after the draft. Intersect the prior-B screen with the clock checks.
        print("After scoring: 241 without a B end, 241a clock shift in seconds")
        for shift in (-15, 0, 15):
            rows, _ = sample((a, b), data, events, shift * 1000, audit=True)
            selected = [g for g in rows if not g.active]
            n = sum(g.arm == "recent" for g in selected)
            print(shift, "recent/old", n, len(selected) - n, "B/relative", fmt(contrast(selected)))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
