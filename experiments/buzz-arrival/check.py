"""Independent T-385 recount and retrospective sensitivity checks.

Use printed UTC plus elapsed fractions, work from A toward B, and solve
by augmented least squares. No imports from the scorer.
"""
import csv
import hashlib
import io
import math
import sys
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np


def sec(clock):
    hh, mm, ss = map(int, clock.split(":"))
    return hh * 3600 + mm * 60 + ss


def ms(x):
    return round(Decimal(x) * 1000)


def number(x):
    return math.nan if x in ("NA", "") else float(x)


class Event(NamedTuple):
    row: int
    start: int
    stop: int
    kind: str
    depth: float
    pitch: float
    speed: float
    lat: float
    lon: float
    elapsed: int
    regular_screen: bool


def inputs(path, sheet):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d")
    groups, seen = defaultdict(list), set()
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tag = r["ind"]
            if tag not in ("sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"):
                continue
            t = datetime.fromisoformat(r["GMTtime"])
            base = datetime(2017, 7, 1 if "182" in tag else 5)
            elapsed, width = ms(r["sfromtot"]), ms(r["duration"])
            start = (t - base).seconds * 1000 + (t - base).days * 86400000 + elapsed % 1000
            key = tag, start, width, r["label"]
            if width and key not in seen:
                seen.add(key)
                n = number(r["ClickN"])
                screen = r["label"] == "RC" and n > 5 and n / float(r["duration"]) <= 5
                groups[tag[-4:]].append(Event(int(r[""]), start, start + width, r["label"],
                    *(number(r[x]) for x in ("depth_first", "pitch_first", "vspeed_mean",
                                            "Lat_whale", "Lon_whale")), elapsed, screen))
    assert hashlib.sha256(sheet.read_bytes()).hexdigest() == (
        "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    starts, bins = {}, defaultdict(list)
    with zipfile.ZipFile(sheet) as z:
        for name in ("btab", "ltab"):
            with z.open("IsojunnoMiller_2018_" + name + ".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
                    if r["ind"] not in {"sw17_" + t for t in groups}:
                        continue
                    tag, x = r["ind"][-4:], ms(r["sfromtot"])
                    if name == "btab":
                        assert (tag, x) not in starts
                        starts[tag, x] = ms(r["duration"])
                    elif ms(r["duration"]) == 500:
                        bins[tag].append((x, number(r["clickrate"])))
    good, three = set(), set()
    for tag, seq in groups.items():
        seq.sort(key=lambda r: r.start)
        for a in seq:
            if a.kind == "BUZZ" and (tag, a.elapsed) in starts:
                last = a.elapsed + min(2000, starts[tag, a.elapsed], a.stop - a.start)
                rates = {x - a.elapsed: v for x, v in bins[tag] if a.elapsed <= x <= last - 500}
                # The initial bin is partial, followed by three full bins
                # inside two seconds when the series is available.
                finite = sorted(k for k, v in rates.items() if math.isfinite(v))
                if len(finite) == 3 and np.all(np.diff(finite) == 500):
                    three.add(a.row)
                elif last == a.elapsed + 2000:
                    assert not finite
                if any(v > 10 for v in rates.values()):
                    good.add(a.row)
    return groups, starts, good, three


def chord(a, b):
    hav = lambda angle: math.sin(math.radians(angle) / 2) ** 2
    h = (hav(a.lat - b.lat) + math.cos(math.radians(a.lat))
         * math.cos(math.radians(b.lat)) * hav(a.lon - b.lon))
    return math.sqrt((a.depth - b.depth)**2 + 4*(6371000-a.depth)*(6371000-b.depth)*h)


def matches(data, day, low, high, offset):
    cells = defaultdict(list)
    for k, j in ("ab", "ba"):
        d, e = (offset, 0) if k == "a" else (0, offset)
        # B belongs to the first A onset >= B start + 5. Partition B starts
        # by consecutive A onsets instead of searching ahead from each B.
        left = -math.inf
        bs = [m for m in data[day+j] if m.kind == "RC" and low <= m.start + e < high]
        for a in data[day+k]:
            s = a.start + d
            right = s - 5000 - e
            if a.stop - a.start > 2000 and s + 7000 <= high and math.isfinite(a.depth):
                for b in bs:
                    if (left < b.start <= right and b.stop + e > s + 2000
                            and math.isfinite(b.depth)):
                        age = s + 2000 - (b.start + e)
                        slot = sum(age >= v for v in (15000, 30000, 60000, 120000))
                        cells[day+j, slot, int(b.depth // 200)].append(
                            (a, b, (b.stop + e - s) / 1000))
            left = right
    for (tag, _, _), rows in cells.items():
        if len({a.kind for a, b, lag in rows}) == 2:
            for a, b, lag in rows:
                yield tag, a, b, lag


def timing(data, day, lo, hi, starts, fast, three, reference, paths):
    changes, robust = [], []
    for dx in range(-2000, 2001, 100):
        subset = list(matches(data, day, lo, hi, dx))
        hits = []
        for tag, a, b, lag in subset:
            if dx == 0:
                reference.remove((tag, b.row, a.row, int(a.kind == "BUZZ"), lag, int(lag <= 7)))
            if lag > 7:
                continue
            dist = chord(a, b)
            margin = dist - 2000 - 1600*(lag+2) - .01*(b.stop-b.start+2000)
            if dx == 0:
                travel, slack = paths.pop((b.row, a.row))
                assert abs(travel - dist / 1500) < .000501 and abs(slack - margin) < .051
            if a.kind == "BUZZ":
                # Also let A move for its entire label, independently of B.
                extra = margin - .01*(a.stop-a.start)
                hits.append(extra)
                if dx == 0:
                    robust.append(extra)
                    source = day + ("a" if tag[-1] == "b" else "b")
                    print("recount", tag, b.row, a.row, "lag/distance/extra_m",
                          lag, round(dist), round(extra), "start/three/fast",
                          (source, a.elapsed) in starts, a.row in three, a.row in fast)
        changes.append((len(hits), sum(not (v > 0) for v in hits)))
    print("offsets", day, "hit/compatible", sorted(Counter(changes).items()))
    print("fixed_extra_A_motion", day, "possible at 1/5/10 km error each",
          [sum(not (v > 2*(limit-1000)) for v in robust) for limit in (1000, 5000, 10000)])


def features(seq, i, cut):
    m = seq[i]
    recent = []
    for pos in range(i - 1, -1, -1):
        p = seq[pos]
        if cut - p.stop >= 300000:
            break
        recent.append(p)
    valid = len(recent) > 0
    dur = math.log(1 + (recent[0].stop - recent[0].start) / 1000) if valid else 0
    speed = recent[0].speed if valid else math.nan
    return [math.log((cut - m.start) / 1000), m.depth, m.pitch if m.pitch == m.pitch else 0,
            math.isnan(m.pitch), valid, dur, speed if speed == speed else 0, math.isnan(speed),
            valid and recent[0].kind == "BUZZ", sum(p.kind == "BUZZ" for p in recent)]


class Case(NamedTuple):
    key: tuple
    own: list
    both: list


def cases(data, day, low, high, lag, sessions, offset=0):
    for k, j in ("ab", "ba"):
        shift = 1000 * (offset if k == "a" else -offset)
        callers, recipients = data[day+k], data[day+j]
        at = [r.start for r in callers]
        bt = [r.start for r in recipients]
        for s in range(-(-low // 5000)*5000, high, 5000):
            i = bisect_right(at, s) - 1
            if i < 0:
                continue
            a = callers[i]
            if not (a.kind == "RC" and low <= a.start <= s-5000 and s < a.stop):
                continue
            if a.start + shift < low or max(s, s + shift) + 7000 > high:
                continue
            buzz = 0
            if a.stop <= s+5000:
                if i+1 == len(callers):
                    continue
                q = callers[i+1]
                if q.kind != "BUZZ" or q.start > s+5000 or q.stop-q.start <= 2000:
                    continue
                buzz = q.row
            if lag is None:
                # Retrospective sensitivity. Both positions dated no later than s.
                m = bisect_right(bt, s) - 1
                if m < 0 or s - min(a.start, bt[m]) > 300000:
                    continue
                distance = chord(a, recipients[m])
                if not math.isfinite(distance):
                    continue
                delay = round(distance / 1500)
            else:
                delay = lag
            t = s + shift + 7000 + delay * 1000
            pos = bisect_right(bt, t) - 1
            if t + 5000 > high or pos < 0:
                continue
            b = recipients[pos]
            if (b.kind != "RC" or b.start < low or t - b.start < 5000 or b.stop <= t
                    or not math.isfinite(a.depth + b.depth)):
                continue
            in_run = [sec(start) <= t/1000 < sec(end) for start, end in sessions]
            own = features(recipients, pos, t) + [(t-low)/3600000, in_run[0], any(in_run[1:])]
            joint = own + features(callers, i, s) + [abs(a.depth-b.depth)]
            yield Case((day+j, t, b.row, a.row, buzz, int(b.stop <= t+5000)), own, joint)


def refit(rows, column):
    x = np.asarray([c[column] for c in rows], float)
    target = np.array([c.key[-1] for c in rows])
    center, sd = np.mean(x, axis=0), np.std(x, axis=0)
    scale = np.where(sd < 1e-10, 1, sd)
    x = np.c_[(x-center)/scale, np.ones(len(x))]
    ridge = np.eye(x.shape[1])[:-1] * math.sqrt(10)
    beta = np.zeros(x.shape[1])
    for _ in range(50):
        z = x @ beta
        p = 1 / (1 + np.exp(-z))
        w = np.sqrt(p * (1 - p))
        response = z*w + (target-p)/w
        new = np.linalg.lstsq(np.vstack([x*w[:, None], ridge]),
                              np.r_[response, np.zeros(len(ridge))], rcond=None)[0]
        if np.linalg.norm(new - beta) < 1e-10:
            def predict(test):
                v = np.stack([c[column] for c in test])
                return 1/(1+np.exp(-(((v-center)/scale) @ new[:-1] + new[-1])))
            return predict
        beta = new
    raise ArithmeticError("Least squares fit did not converge")


def calibration(day, label, rows, p):
    b = np.array([c.key[2] for c in rows])
    y = np.array([c.key[-1] for c in rows])
    plus = np.minimum(1, p + .05)
    gains = (p-y)**2 - (plus-y)**2
    print(label, day, "end/N, distinct, mean_p, Brier, plus, gain",
          y.sum(), len(y), len(set(b[y == 1])), f"{p.mean():.7f}",
          *(f"{v:.8f}" for v in (((p-y)**2).mean(), ((plus-y)**2).mean(), gains.mean())))
    if label == "primary":
        changes = [gains[b != k].mean() for k in set(b)]
        print("omit_B", day, len(changes), min(changes), max(changes))
        print("largest miss/benefit", day, rows[gains.argmin()].key, p[gains.argmin()],
              rows[gains.argmax()].key, p[gains.argmax()])
        print("control_delta", day, "signed mean residual", (y-p).mean(),
              "cap/ties", sum(plus == 1), sum(gains == 0))


def support(data, day, train, test, both):
    events = {e.row: e for seq in data.values() for e in seq}
    depth = np.array([[events[c.key[i]].depth for i in (2, 3)] for c in train])
    low, high = depth.min(0), depth.max(0)
    print("training_depth", day, "B then A min/max", low.round(1), high.round(1))
    include, late, unknown = [], [], 0
    for i, c in enumerate(test):
        _, t, b, a, cue, end = c.key
        if not cue:
            continue
        if all(low[k] <= events[row].depth <= high[k] for k, row in enumerate((b, a))):
            include.append(i)
        seconds = chord(events[cue], events[b]) / 1500
        if not math.isfinite(seconds):
            unknown += 1
        elif seconds > (t - events[cue].start) / 1000:
            late.append((end, seconds > (events[b].stop - events[cue].start) / 1000))
    print("nominal", day, "unknown/late/late_hits/late_at_end", unknown, len(late),
          sum(hit for hit, _ in late), sum(hit and early for hit, early in late))
    if include:
        calibration(day, "in_range", [test[i] for i in include], both[include])
    for label, cue in product("ab", (False, True)):
        ix = [i for i, c in enumerate(test) if c.key[0][-1] == label and bool(c.key[4]) == cue]
        print("calibration", day+label, "buzz" if cue else "continued", "end/N, mean_p",
              sum(test[i].key[-1] for i in ix), len(ix), round(both[ix].mean(), 7))


def detections(path, data):
    """Only numeric elapsed times from four S243C arrays, no MAT code."""
    from scipy.io import loadmat

    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4")
    counts = {}
    with zipfile.ZipFile(path) as z:
        for tag, seq in data.items():
            buf = io.BytesIO(z.read(f"C_table_sw17_{tag}.mat"))
            times = loadmat(buf, variable_names=["sfromtot"], squeeze_me=True)["sfromtot"]
            assert times.ndim == 1 and np.all(np.diff(times) > 0)
            for a in seq:
                if a.kind == "BUZZ" and a.stop - a.start > 2000:
                    edges = (a.elapsed + np.arange(5) * 500) / 1000
                    counts[a.row] = np.diff(np.searchsorted(times, edges))
    return counts


def cells_for(rows, events, delay, offset=0):
    def band(e, now):
        age = sum(now - e.start >= t for t in (15000, 30000, 60000, 120000))
        return age, int(e.depth // 200)

    cells = defaultdict(list)
    for c in rows:
        tag, t, b, a, cue, y = c.key
        shift = offset if tag.endswith("b") else -offset
        s = t - (7 + delay + shift) * 1000
        key = tag, band(events[a], s), band(events[b], t), *c.own[-2:]
        cells[key].append((t // 3600000, b, bool(cue), y))
    return [cell for cell in cells.values() if len({v[2] for v in cell}) == 2]


def contrast(cells, day=None, skip=None, hour=None):
    """Compare like cells with each label receiving the same total weight."""
    totals = np.zeros(2)
    n = np.zeros((2, 2), int)
    mass = 0
    for cell in cells:
        ys = [[y for h, b, cue, y in cell if b != skip and h != hour and cue == flag]
              for flag in (False, True)]
        m, k = map(len, ys)
        if not m or not k:
            continue
        w = m * k / (m + k)
        mass += w
        for j, outcomes in enumerate(ys):
            n[j] += (sum(outcomes), len(outcomes))
            totals[j] += w * sum(outcomes) / len(outcomes)
    rates = totals / mass if mass else np.full(2, np.nan)
    if day:
        print("matched", day, "cells/B", len(cells), len({v[1] for c in cells for v in c}),
              "controls then warnings", n.tolist(), "rates", rates, "delta", rates[1] - rates[0])
    hits, warned = n[1]
    supported = hits >= 3 and warned - hits >= 30 and n[0, 1] >= 30
    return rates[1] - rates[0], supported


def within_pair(data, day, delay, rows, both, early_hits, lo, hi, sessions):
    """Post hoc comparisons. Never modify the training rows or predictions."""
    events = {m.row: m for seq in data.values() for m in seq}
    to_buzz = {m.row for seq in data.values() for m, n in zip(seq, seq[1:])
               if n.kind == "BUZZ" and 0 <= n.start - m.stop <= 1000}
    ended = [(b, a) for _, _, b, a, cue, y in (c.key for c in rows) if cue and y]
    for label, links in (("short", early_hits), ("delayed", ended)):
        print("end_type", day, label, "ends/to_B_buzz/pass_RC", len(links),
              sum(b in to_buzz for b, a in links),
              sum(events[b].regular_screen and (a is None or events[a].regular_screen)
                  for b, a in links))

    same, arrived = set(), set()
    for i, c in enumerate(rows):
        tag, t, b, a, cue, y = c.key
        s = t - (7 + delay) * 1000
        if cue and events[b].start <= s - 5000:
            same.add(i)
        if cue and chord(events[cue], events[b]) / 1500 <= (t - events[cue].start) / 1000:
            arrived.add(i)
    for label, ix in (("already", same), ("arrived", arrived), ("both", same & arrived)):
        loc = sorted(ix)
        if loc:
            calibration(day, label, [rows[i] for i in loc], both[loc])
    for tag in "ab":
        kept = sorted(i for i in same & arrived if rows[i].key[0] == day + tag)
        if kept:
            calibration(day+tag, "both_tag", [rows[i] for i in kept], both[kept])

    cells = cells_for(rows, events, delay)
    actual, _ = contrast(cells, day)
    ids = {v[1] for cell in cells for v in cell}
    hours = {v[0] for cell in cells for v in cell}
    for label, drops in (("B", [contrast(cells, skip=k)[0] for k in ids]),
                         ("hour", [contrast(cells, hour=k)[0] for k in hours])):
        print("matched_omit_" + label, day, len(drops), min(drops), max(drops))
    before = cases(data, day, lo, hi, -12, sessions)
    contrast(cells_for(before, events, -12), day + "_before")
    null = []
    for dx in range(-300, 301, 5):
        if dx:
            shifted = cases(data, day, lo, hi, delay, sessions, dx)
            null.append(contrast(cells_for(shifted, events, delay, dx)))
    assert all(math.isfinite(z) for z, ok in null)
    print("matched_shifts", day, "at_least/N/support/median",
          sum(z >= actual - 1e-12 for z, ok in null), len(null),
          sum(ok for z, ok in null), np.median([z for z, ok in null]))


def main(path, sheet, detail, clicks):
    data, starts, fast, three = inputs(path, sheet)
    counted = detections(clicks, data)
    matches_seen, paths, forecasts = set(), {}, {}
    for line in detail.read_text(encoding="ascii").splitlines():
        bits = line.split()
        if bits[0] == "early":
            matches_seen.add((bits[1], *map(int, bits[2:5]), float(bits[5]), int(bits[6])))
        if bits[0] == "hit":
            paths[int(bits[2]), int(bits[3])] = tuple(map(float, bits[-2:]))
        if bits[0] == "forecast":
            forecasts[bits[1], *map(int, bits[2:7])] = list(map(float, bits[7:]))
    assert len(matches_seen) == 333 and len(paths) == 26 and len(forecasts) == 6874
    for day in ("182", "186"):
        early = [a for tag, _, a, buzz, _, hit in matches_seen if tag[:3] == day and buzz and hit]
        delayed = [a for tag, _, _, _, a, _ in forecasts if tag[:3] == day and a]
        for label, keys in (("short", early), ("delayed", delayed)):
            classes = Counter()
            for k in sorted(keys):
                group = "fast" if k in fast else "slower" if k in three else "unavailable"
                raw = counted[k]
                status = "rapid" if max(raw) > 5 else "some" if sum(raw) else "none"
                classes[group, status] += 1
                if label == "short":
                    print("opening", k, group, status)
            print("detections", day, label, sum(counted[k].sum() for k in keys), dict(classes))

    events = {e.row: e for seq in data.values() for e in seq}
    missing = {k for k, e in events.items() if not math.isfinite(e.lat + e.lon)}
    print("missing_positions", sorted(missing),
          "early", sum(bool({b, a} & missing) for _, b, a, *_ in matches_seen),
          "delayed", sum(bool({b, a, cue} & missing) for _, _, b, a, cue, _ in forecasts))

    records, varied, early_ends, settings = {}, {}, {}, {}
    for day, low, high, delay, sessions in [
        ("182", "17:17:16", "30:00:52", 30, [("22:18:00", "22:58:01"),
          ("24:54:00", "25:34:01"), ("27:28:00", "28:08:19"), ("29:39:00", "30:19:01")]),
        ("186", "23:08:53", "35:46:32", 38, [("28:12:00", "28:52:01"),
          ("32:32:00", "33:12:01"), ("34:33:00", "35:13:19"), ("36:37:00", "37:17:01")])
    ]:
        lo, hi = 1000*sec(low), 1000*sec(high)
        settings[day] = delay, lo, hi, sessions
        # A run at either tag does not establish exposure at the wearer.
        def active(row):
            s = events[row].start
            return any(s < sec(end)*1000 and sec(start)*1000 < s+2000
                       for start, end in sessions[1:])

        print("active_run", day, "short_hits/warnings/delayed_hits",
              sum(active(a) for tag, _, a, cue, _, y in matches_seen if tag[:3] == day and cue and y),
              sum(active(a) for tag, _, _, _, a, _ in forecasts if tag[:3] == day and a),
              sum(active(a) for tag, _, _, _, a, y in forecasts if tag[:3] == day and a and y))
        early_ends[day] = [(b, None) for tag, b, _, buzz, _, hit in matches_seen
                           if tag[:3] == day and buzz and hit]
        timing(data, day, lo, hi, starts, fast, three, matches_seen, paths)
        records[day] = list(cases(data, day, lo, hi, delay, sessions))
        varied[day] = [c for c in cases(data, day, lo, hi, None, sessions) if c.key[4]]
    assert not paths and not matches_seen

    for day, train in (("182", records["186"]), ("186", records["182"])):
        test = records[day]
        own = refit(train, 1)(test)
        fit = refit(train, 2)
        both = fit(test)
        cue = np.array([c.key[4] != 0 for c in test])
        pred = np.c_[own, both, np.minimum(1, both + .05*cue)]
        difference = np.max(np.abs(pred - np.array([forecasts.pop(c.key) for c in test])))
        print("verified", day, len(test), "max_diff", difference)
        assert difference < 1e-9
        warned = [c for c in test if c.key[4]]
        calibration(day, "primary", warned, both[cue])
        rate = np.mean([c.key[-1] for c in train])
        calibration(day, "train_rate", warned, np.full(len(warned), rate))
        y = np.array([c.key[-1] for c in test])
        print("all_grid", day, "base_rate/context", ((rate-y)**2).mean(), ((both-y)**2).mean())
        how_many = [c for c in warned if c.key[4] in fast]
        by_id = {a.row: (tag, a.elapsed) for tag, seq in data.items() for a in seq}
        print("linked", day, "starts/three/none",
              sum(by_id[c.key[4]] in starts for c in warned),
              sum(c.key[4] in three for c in warned),
              sum(c.key[4] not in three for c in warned))
        if how_many:
            calibration(day, "rapid", how_many, fit(how_many))
        calibration(day, "local_delay", varied[day], fit(varied[day]))
        support(data, day, train, test, both)
        delay, lo, hi, sessions = settings[day]
        within_pair(data, day, delay, test, both, early_ends[day], lo, hi, sessions)
    assert not forecasts


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: check.py Supplement_data.csv sheet.zip frozen.log clicks.zip")
    main(*map(Path, sys.argv[1:]))
