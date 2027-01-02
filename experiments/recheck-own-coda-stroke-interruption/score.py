"""Frozen matched comparison of a wearer's coda and its subsequent stroke motion."""

import argparse
import csv
import hashlib

import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

TAGS = """
sw14_106a sw14_106b sw14_114a sw14_114b sw14_119a sw14_119b
sw15_061b sw15_078a sw15_078b sw15_078c sw15_085a sw15_090a sw15_090b
sw15_091a sw15_091b sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw16_133a sw16_134a
""".split()
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CUTS = {"sw15_091a": 6432, "sw15_078c": 16346}
FREQUENCIES = np.arange(4, 13) * 0.025
CALIPERS = np.array([25, .30, .25, math.log(1.5), math.log(1.5), .05, .25, 90, 1, 1])
MODES = ("forward", "reverse", "outside", "reinstated", "linked")
MATCH_LOG_FIELDS = (
    "mode", "date", "tag", "line", "name", "first", "last", "control_last",
    "cue_offset", "control_offset", "cue_energy", "control_energy", "cue_strokes",
    "control_strokes", "status",
)


def sample_file(tag):
    return tag + ("prh13.mat" if tag == "sw16_134a" else "prh10.mat")


def verified(path, expected):
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")


def dates():
    result = {}
    with (ROOT / "tools/encounters.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            for tag in TAGS:
                if "S06:" + tag.split("_")[1] in " ".join(row.values()).split():
                    result[tag] = next(x for x in row.values() if len(x) == 10 and x[4] == "-")
    assert set(result) == set(TAGS)
    return result


def number(value):
    try:
        parsed = float(value)
    except (ValueError, TypeError):
        return math.nan
    return parsed if math.isfinite(parsed) else math.nan


@dataclass(frozen=True)
class Mark:
    line: int
    first: float
    end: float
    focal: float
    rec: str
    name: str
    valid: bool
    gaps: tuple


def read_marks(path):
    verified(path, RETAG_SHA)
    marks = {}
    tag_marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        for row in reader:
            line = reader.line_num
            first, focal, count = map(number, (row["TsTo"], row["Focal"], row["nClicks"]))
            gaps = tuple(number(row[f"ICI{k}"]) for k in range(1, int(count))) if (
                math.isfinite(count) and count.is_integer() and 3 <= count <= 41
            ) else ()
            span = sum(gaps)
            valid = bool(gaps) and all(g >= .015 for g in gaps) and span <= 4
            mark = Mark(line, first, first + span if valid else first, focal, row["REC"],
                        row["Name"], valid and focal in (0, 1) and math.isfinite(first), gaps)
            marks[line] = mark
            tag_marks[row["Tag"]].append(mark)

    flagged, doubly_linked, outside_linked = set(), set(), set()
    with (ROOT / "tools/shared-clicks.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["table"] == "S19A":
                flagged.update((int(row["line"]), int(row["other_line"])))
    with (ROOT / "tools/coda-pairs.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["table"] != "S19A":
                continue
            a, b = (marks[int(row[key])] for key in ("line", "other_line"))
            if row["part"] not in ("", "0") or a.focal == b.focal == 1:
                flagged.update((a.line, b.line))
            if {a.focal, b.focal} == {0, 1} and row["part"] in ("", "0"):
                own, outside = (a, b) if a.focal == 1 else (b, a)
                doubly_linked.add(own.line)
                outside_linked.add(outside.line)
    return tag_marks, flagged, doubly_linked, outside_linked


@lru_cache(maxsize=None)
def design(n, fs):
    time = np.arange(n) / fs
    trend = np.column_stack([np.ones(n), time])
    trend_basis = np.linalg.qr(trend)[0]
    periodic = []
    for f in FREQUENCIES:
        waves = np.column_stack([np.cos(2 * np.pi * f * time), np.sin(2 * np.pi * f * time)])
        remainder = waves - trend_basis @ (trend_basis.T @ waves)
        periodic.append(np.linalg.qr(remainder)[0].T)
    return trend_basis, np.array(periodic)


def measure(acc, fs):
    trend, wave = design(len(acc), fs)
    residual = acc - trend @ (trend.T @ acc)
    energy = float(np.sum(residual * residual))
    if energy == 0:
        return 0., 0., float(FREQUENCIES[0])
    explained = np.sum((wave @ residual) ** 2, axis=(1, 2)) / energy
    best = int(np.argmax(explained))
    return math.sqrt(energy / len(acc)), float(explained[best]), float(FREQUENCIES[best])


@dataclass(frozen=True)
class History:
    depth_sign: int
    excursion: int
    values: tuple
    energy: float


class Trace:
    def __init__(self, tag, fs, pressure, acc, direction):
        self.fs = fs
        count = min(len(pressure), len(acc))
        time = np.arange(count) / fs
        self.time = time if direction == 1 else -time[::-1]
        self.p = pressure[:count][::direction]
        self.acc = acc[:count][::direction]
        invalid = (time < 600) | ~np.isfinite(pressure[:count]) | ~np.isfinite(acc[:count]).all(axis=1)
        if tag in CUTS:
            invalid |= time >= CUTS[tag]
        if tag in s06.END:
            invalid |= time >= s06.END[tag]
        for start, stop in s06.FAULTS.get(tag, ()):
            invalid |= (time >= start - 1) & (time <= stop + 1)
        self.invalid = np.r_[0, np.cumsum(invalid[::direction])]
        seconds = np.arange(math.ceil(self.time[0]) + 1, math.floor(self.time[-1]) + 1)
        sample = np.searchsorted(self.time, seconds - 1)[:, None] + np.arange(math.floor(fs))
        depth = np.median(self.p[sample], axis=1)
        good = self.invalid[sample[:, -1] + 1] == self.invalid[sample[:, 0]]
        # Use all native samples for the only borderline phase medians at fractional rates.
        if fs != int(fs):
            for i, sec in enumerate(seconds):
                span = self.span(sec - 1, sec)
                good[i] = span is not None
                if good[i]:
                    depth[i] = np.median(self.p[span])
        self.shallow = seconds[good & (depth < 20)]

    def span(self, start, stop):
        left, right = np.searchsorted(self.time, (start, stop), side="left")
        if right - left + 1e-8 < (stop - start) * self.fs - 1:
            return None
        if left == right or self.invalid[left] != self.invalid[right]:
            return None
        return slice(left, right)

    def pressure_stats(self, start, stop):
        whole, left, right = (self.span(a, b) for a, b in
                              ((start, stop), (start, start + 1), (stop - 1, stop)))
        if whole is None or left is None or right is None or np.min(self.p[whole]) < 20:
            return None
        first, last = (float(np.median(self.p[x])) for x in (left, right))
        return whole, first, last

    def motion(self, first, seed):
        previous = self.pressure_stats(first - 42, first - 22)
        latest = self.pressure_stats(first - 22, first - 2)
        if previous is None or latest is None:
            return None, "history_sensor_or_depth"
        old_slope, slope = ((v[2] - v[1]) / 19 for v in (previous, latest))
        if min(abs(slope), abs(old_slope)) < .20 or slope * old_slope <= 0:
            return None, "history_travel"
        idx = int(np.searchsorted(self.shallow, first - 2, side="right")) - 1
        if idx < 0:
            return None, "history_excursion"
        excursion = int(self.shallow[idx])
        if self.span(excursion - 1, first - 2) is None:
            return None, "history_excursion"
        old_e, old_f, old_hz = measure(self.acc[previous[0]], self.fs)
        energy, fraction, frequency = measure(self.acc[latest[0]], self.fs)
        if min(energy, old_e) < .03 or min(old_f, fraction) < .30 or abs(frequency - old_hz) > .05 + 1e-12:
            return None, "history_stroke"
        values = (latest[2], slope, slope - old_slope, math.log(energy), math.log(energy / old_e),
                  frequency, fraction, first - 2 - excursion, *seed)
        return History(1 if slope > 0 else -1, excursion, values, energy), "eligible"

    def outcome(self, last, history, first):
        results = []
        for offset in range(5, 16):
            a, b = last + offset, last + offset + 10
            stats = self.pressure_stats(a, b)
            span = self.span(a, b)
            energy = measure(self.acc[span], self.fs)[0]
            hit = (stats is not None and (stats[2] - stats[1]) * history.depth_sign >= 2
                   and energy <= .45 * history.energy)
            results.append((offset if hit else None, energy))
            if hit:
                break
        offset, energy = results[-1] if results[-1][0] is not None else results[0]
        strokes = stroke_check(self, first, last + (offset or 5), history.energy)
        return offset, energy, strokes


def stroke_check(trace, first, start, energy):
    from scipy.signal import find_peaks

    reference = trace.acc[trace.span(first - 22, first - 2)]
    trend = design(len(reference), trace.fs)[0]
    residual = reference - trend @ (trend.T @ reference)
    principal = np.linalg.svd(residual, full_matrices=False)[2][0]
    if principal[np.argmax(abs(principal))] < 0:
        principal = -principal
    width = max(1, round(.5 * trace.fs))
    width += (width % 2 == 0)
    counts = []
    for begin in (first - 12, start):
        motion = trace.acc[trace.span(begin, begin + 10)] @ principal
        smoothed = np.convolve(motion, np.ones(width) / width, mode="valid")
        peaks = find_peaks(smoothed)[0]
        count = 0
        for left, right in zip(peaks[:-1], peaks[1:]):
            gap = (right - left) / trace.fs
            if 3.33 <= gap <= 10 and min(smoothed[left], smoothed[right]) - min(smoothed[left:right + 1]) >= energy:
                count += 1
        counts.append(count)
    return "/".join(map(str, counts))


class Annotation:
    def __init__(self, marks, direction):
        by_record = defaultdict(list)
        credits = defaultdict(set)
        views = {}
        self.reason = {}
        for mark in sorted(marks, key=lambda v: v.line):
            if not math.isfinite(mark.first):
                self.reason[mark.line] = "invalid_time"
                continue
            start, end = (mark.first, mark.end) if direction == 1 else (-mark.end, -mark.first)
            exact = (mark.first, repr(mark.focal), repr(mark.gaps))
            if exact in views:
                self.reason[mark.line] = "duplicate"
                continue
            views[exact] = mark, start, end
            credits[mark.first].add(mark.focal)
            if mark.rec:
                by_record[mark.rec].append(start)
        self.rows = sorted(views.values(), key=lambda v: (v[2], v[0].line))
        self.times = {}
        for focal in (0, 1):
            self.times[focal] = sorted(a for mark, a, _ in self.rows if mark.focal == focal)
        self.blocks = []
        for key, starts in by_record.items():
            starts.sort()
            left = 0
            for right in range(1, len(starts) + 1):
                if right == len(starts) or starts[right] - starts[right - 1] > 120:
                    self.blocks.append((starts[left], starts[right - 1], key))
                    left = right
        self.blocks.sort()
        self.start_rows = sorted((start, end) for _, start, end in self.rows)
        self.starts = [a for a, _ in self.start_rows]
        self.ambiguous = {mark.line for mark, _, _ in self.rows if (
            0 in credits[mark.first] and 1 in credits[mark.first]
        )}

    def inside(self, first, last, rec=None):
        blocks = [(a, b, key) for a, b, key in self.blocks if a <= first - 42 and last + 25 <= b]
        return len(blocks) == 1 and (rec is None or blocks[0][2] == rec)

    def count(self, focal, start, stop):
        times = self.times[focal]
        return bisect_left(times, stop) - bisect_left(times, start)

    def blocked(self, first, last):
        a, b = first - 2, last + 2
        return any(end >= a and start <= b for start, end in self.start_rows[
            bisect_left(self.starts, a - 4):bisect_left(self.starts, np.nextafter(b, math.inf))
        ])

    def grid(self):
        return sorted({float(value) for a, b, _ in self.blocks
                       for value in range(2 * math.ceil((a + 42) / 2), math.floor(b - 25) + 1, 2)})


def inspect(trace, annotation, first, last, rec=None, grid=False):
    if annotation.count(1, first - 30, first):
        return None, "recent_own"
    if grid and annotation.blocked(first, last):
        return None, "control_mark"
    if not annotation.inside(first, last, rec):
        return None, "listing_envelope"
    if trace.span(last + 5, last + 25) is None:
        return None, "outcome_coverage"
    counts = tuple(min(3, annotation.count(focal, first - 42, first - 2)) for focal in (1, 0))
    return trace.motion(first, counts)


def candidates(mode, trace, annotation, flags, links, outside_links):
    expected = 0 if mode == "outside" else 1
    for mark, first, last in annotation.rows:
        if mark.focal != expected:
            continue
        if not mark.valid or mark.line in annotation.ambiguous:
            yield mark, first, last, None, "invalid_mark"
        elif (mode != "reinstated" and mark.line in flags) or (mode == "outside" and mark.line in outside_links):
            yield mark, first, last, None, "disputed_or_repeated"
        elif mode == "linked" and mark.line not in links:
            yield mark, first, last, None, "unlinked"
        else:
            history, reason = inspect(trace, annotation, first, last, mark.rec)
            yield mark, first, last, history, reason


def options(cached_inspect, grid, last, duration, cue, used, cue_times):
    target = np.array(cue.values)
    for control in grid:
        if abs(control - last) < 70 or any(abs(control - x) < 70 for x in used + cue_times):
            continue
        history, reason = cached_inspect(control - duration, control)
        if history is None or history.depth_sign != cue.depth_sign:
            continue
        terms = np.abs(np.array(history.values) - target) / CALIPERS
        if np.max(terms) <= 1 + 1e-10:
            yield float(sum(terms)), control, history


def select(entries, grid, inspect_control, choose=min):
    done_excursions, used, cue_times = set(), [], []
    for mark, first, last, history, reason in entries:
        control = None
        if history is not None:
            if history.excursion in done_excursions:
                reason = "excursion_already_matched"
            elif any(abs(last - x) < 70 for x in used):
                reason = "cue_near_previous_control"
            else:
                control = choose(options(inspect_control, grid, last, last - first, history,
                                         used, cue_times), default=None)
                if control is None:
                    reason = "no_control"
                else:
                    _, pseudo, _ = control
                    done_excursions.add(history.excursion)
                    cue_times.append(last)
                    used.append(pseudo)
                    reason = "matched"
        yield mark, first, last, history, reason, control


def prepare(tag, fs, p, acc, tag_marks, mode):
    direction = -1 if mode == "reverse" else 1
    trace = Trace(tag, fs, p, acc, direction)
    annotation = Annotation(tag_marks, direction)
    grid = annotation.grid()
    def inspect_control(first, last):
        return inspect(trace, annotation, first, last, grid=True)
    return trace, annotation, grid, lru_cache(maxsize=100000)(inspect_control)


def file_manifest():
    path = ROOT / "experiments/behaviour-labels/inputs.sha256"
    if not path.exists():
        import subprocess
        text = subprocess.check_output(
            ["git", "show", "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:"
             "experiments/behaviour-labels/inputs.sha256"], cwd=ROOT, encoding="utf-8")
    else:
        text = path.read_text(encoding="utf-8")
    return {name: digest for digest, name in map(str.split, text.splitlines())}


def load_tag(directory, manifest, tag):
    name = sample_file(tag)
    path = directory / name
    verified(path, manifest[name])
    content = s06.loadmat(path, repair=("faults", "end"), variable_names=["A", "p", "fs"])
    return float(content["fs"].item()), np.asarray(content["p"], float).ravel(), np.asarray(content["A"], float).reshape(-1, 3)


def run_inputs(retag, directory, output, check=False):
    marks, flags, links, outside_links = read_marks(retag)
    manifest, date_by_tag = file_manifest(), dates()
    if check:
        return marks, flags, links, outside_links, manifest, date_by_tag
    all_rows, outcomes, reasons, controls = [], defaultdict(lambda: defaultdict(list)), Counter(), Counter()
    for tag in TAGS:
        fs, pressure, acc = load_tag(directory, manifest, tag)
        date = date_by_tag[tag]
        for mode in MODES:
            trace, annotation, grid, cached = prepare(tag, fs, pressure, acc, marks["sw" + tag[5:]], mode)
            for line, reason in annotation.reason.items():
                if mode == "forward":
                    all_rows.append(dict(zip(("mode", "date", "tag", "line", "status"),
                                             (mode, date, tag, line, reason))))
            chosen = select(candidates(mode, trace, annotation, flags, links, outside_links), grid, cached)
            # Materialize every match before reading future motion values.
            matches = list(chosen)
            controls[mode, "grid"] += len(grid)
            if mode in ("forward", "reverse"):
                controls[mode, "grid_uncovered"] += sum(not annotation.inside(t, t) for t in grid)
            for mark, first, last, history, reason, control in matches:
                reasons[mode, reason] += 1
                record = dict(mode=mode, date=date, tag=tag, line=mark.line, first=first, last=last,
                              status=reason, name=mark.name)
                if control is not None:
                    _, pseudo, matched_history = control
                    a, ae, ac = trace.outcome(last, history, first)
                    b, be, bc = trace.outcome(pseudo, matched_history, pseudo - (last - first))
                    record.update(control_last=pseudo, cue_offset=a, control_offset=b, cue_energy=ae,
                                  control_energy=be, cue_strokes=ac, control_strokes=bc)
                    outcomes[mode][date].append((a is not None, b is not None, mark.name))
                all_rows.append(record)
            cached.cache_clear()
    with output.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, MATCH_LOG_FIELDS)
        writer.writeheader()
        writer.writerows(all_rows)
    accepted = {mode: {(row["tag"], row["line"]) for row in all_rows
                       if row["mode"] == mode and row["status"] == "matched"}
                for mode in ("forward", "reverse")}
    print(f"Matched coda overlap in both directions: {len(accepted['forward'] & accepted['reverse'])}")
    report(outcomes, reasons, controls)


def interval(values, seed=26123180, repeats=5000):
    values = np.array(values, dtype=float)
    means = np.mean(np.random.default_rng(seed).choice(values, (repeats, len(values))), axis=1)
    return np.quantile(means, [.025, .975])


def report(outcomes, reasons, controls):
    per_mode = {}
    for mode in MODES:
        days = outcomes[mode]
        total = sum(map(len, days.values()))
        a = sum(x for rows in days.values() for x, _, _ in rows)
        b = sum(y for rows in days.values() for _, y, _ in rows)
        print(f"{mode}: {a}/{total} cue vs {b}/{total} control, {len(days)} dates")
        available = {}
        for date, rows in sorted(days.items()):
            cue, control = np.mean([(x, y) for x, y, _ in rows], axis=0)
            print(f"  {date}: {sum(x for x, _, _ in rows)}/{len(rows)} vs {sum(y for _, y, _ in rows)}/{len(rows)}"
                  f"; discordant {sum(x and not y for x, y, _ in rows)}/{sum(y and not x for x, y, _ in rows)}")
            if len(rows) >= 3:
                available[date] = cue, control
        if available:
            rates = np.array(list(available.values()))
            gains = rates[:, 0] - rates[:, 1]
            for label, vector in (("cue", rates[:, 0]), ("control", rates[:, 1]), ("difference", gains)):
                lo, hi = interval(vector)
                print(f"  >=3 pairs/date {label}: {np.mean(vector):+.6f} [{lo:+.6f}, {hi:+.6f}]")
            if len(gains) > 1:
                print("  date omissions:", " ".join(f"{(sum(gains) - v)/(len(gains)-1):+.6f}" for v in gains))
            name_dates = defaultdict(set)
            for date in available:
                for _, _, name in days[date]:
                    if name:
                        name_dates[name].add(date)
            print("  recurring wearer omissions:", end="")
            for ordinal, name in enumerate((key for key, ds in sorted(name_dates.items()) if len(ds) > 1), 1):
                gradients = [np.mean([int(x) - int(y) for x, y, who in days[date] if who != name])
                             for date in available if sum(who != name for _, _, who in days[date]) >= 3]
                print(f" {ordinal}:{np.mean(gradients):+.6f}" if gradients else f" {ordinal}:unresolved", end="")
            print()
        elif total:
            print("  No date has three pairs.")
        print("  exclusions:", ", ".join(f"{reason}={n}" for (m, reason), n in sorted(reasons.items()) if m == mode))
        print("  grid:", controls[mode, "grid"], "history/outcome envelopes not uniquely covered:",
              controls[mode, "grid_uncovered"] if mode in ("forward", "reverse") else "see same direction")
        per_mode[mode] = available
    forward, reverse = per_mode["forward"], per_mode["reverse"]
    shared = sorted(forward.keys() & reverse.keys())
    n_main = sum(len(outcomes["forward"][date]) for date in forward)
    n_reverse = sum(len(outcomes["reverse"][date]) for date in shared)
    print(f"Primary support: {n_main} pairs on {len(forward)} dates (need 40 across 6)")
    print(f"Reverse support: {n_reverse} pairs on {len(shared)} shared dates (need 20 across 4)")
    directional_ok = False
    if shared:
        d = [forward[date][0] - forward[date][1] - reverse[date][0] + reverse[date][1] for date in shared]
        lo, hi = interval(d)
        directional_ok = lo > 0
        print(f"Shared-date forward minus reverse: {np.mean(d):+.6f} [{lo:+.6f}, {hi:+.6f}]")
    if n_main < 40 or len(forward) < 6:
        verdict = "unresolved primary coverage"
    else:
        v = np.array([a - b for a, b in forward.values()])
        observed = float(np.mean(v))
        lo, hi = interval(v)
        sensitivity = detectability(v)
        print(f"Detectability: false positive {sensitivity[0]:.3f}, +.10 recovery {sensitivity[1]:.3f}")
        if observed >= .10 and lo > 0 and (np.sum(v) - np.max(v)) > 0 and n_reverse >= 20 and len(shared) >= 4 and directional_ok:
            verdict = "exploratory directional support"
        elif hi < .10 and sensitivity[0] <= .05 and sensitivity[1] >= .80:
            verdict = "gain of .10 unsupported within sensitivity model"
        else:
            verdict = "unresolved directional or effect-size evidence"
    print("Verdict:", verdict)


def detectability(v):
    rng = np.random.default_rng(26123181)
    outputs = []
    for shift in (0., .10):
        passed = 0
        for trial in range(500):
            sim = np.clip(rng.choice([-1, 1], size=len(v)) * v + shift, -1, 1)
            lo, _ = interval(sim, seed=int(rng.integers(2**32 - 1)))
            passed += lo > 0 and np.sum(sim) - np.max(sim) > 0
        outputs.append(passed / 500)
    return outputs


def self_test():
    fs = 10.
    time = np.arange(1000 * round(fs)) / fs
    sine = .12 * np.sin(2 * np.pi * .20 * time)
    regular = np.column_stack([sine, 0 * sine, 1 + 0 * sine])
    quiet = regular.copy()
    quiet[np.abs(time - 760) < 70, 0] = 0
    drive = regular.copy()
    drive[(time > 700) & (time < 725), 0] = 0
    pressure = 40 + .5 * time
    history = []
    for seq in (regular, drive):
        trace = Trace("", fs, pressure, seq, 1)
        # Supply a known pre-record pressure crossing to isolate the synthetic motion test.
        trace.shallow = np.array([610])
        causal, _ = trace.motion(700, (0, 0))
        assert causal is not None
        history.append(causal)
        score = trace.outcome(700, causal, 700)
        assert (score[0] is not None) == (seq is drive)
    assert history[0] == history[1]
    backward = Trace("", fs, pressure, quiet, -1)
    backward.shallow = np.array([-860])
    causal, reason = backward.motion(-700, (0, 0))
    assert causal is None and reason == "history_stroke"
    backwards_regular = Trace("", fs, pressure, regular, -1)
    backwards_regular.shallow = np.array([-860])
    causal, _ = backwards_regular.motion(-700, (0, 0))
    assert causal is not None and backwards_regular.outcome(-700, causal, -700)[0] is None
    print("Synthetic checks passed: interruption, continued stroking, reversed eligibility, unchanged prefix.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("retag", type=Path, nargs="?")
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        if not all((args.retag, args.directory, args.cases)):
            parser.error("retag, S06 directory and --cases are required")
        run_inputs(args.retag, args.directory, args.cases)


if __name__ == "__main__":
    main()
