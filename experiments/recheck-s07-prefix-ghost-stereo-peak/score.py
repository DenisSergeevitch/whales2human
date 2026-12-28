"""Replay the registered S07 stereo detector chronology audit."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
from itertools import combinations
import json
import os
import subprocess
from pathlib import Path
from statistics import mean
import wave

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt


RATE = 120000
WIDTH = 2400
SOS = butter(4, [2000, 45000], btype="bandpass", fs=RATE, output="sos")


@dataclass
class Crop:
    clip: int
    line: int
    rec: str
    start: Decimal
    pcm: bytes
    offsets: tuple
    complete: bool

    @property
    def length(self):
        return len(self.pcm) // 4

    def read(self, left, right):
        return np.frombuffer(self.pcm, dtype="<i2", offset=4 * left,
                             count=2 * (right - left)).reshape(-1, 2).astype(float)


@dataclass
class Mark:
    crop: Crop
    ordinal: int
    frame: int
    clock: Decimal
    root: int
    position: int
    cluster: int = 0


def decimal(text):
    value = Decimal(text.strip() or "NaN")
    return value if value.is_finite() else None


def load(directory, table):
    manifest = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    manifest_text = manifest.read_text(encoding="utf-8") if manifest.is_file() else subprocess.check_output(
        ["git", "-C", str(manifest.parent.parent), "show",
         "b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/stereo-caller-label.sha256"],
        text=True, encoding="utf-8",
    )
    digests = {name: digest for digest, name in
               (line.split() for line in manifest_text.splitlines())}
    csv_key = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    if hashlib.sha256(table.read_bytes()).hexdigest() != digests[csv_key]:
        raise ValueError("Unexpected S19A digest")
    ids = list(range(1204, 1423))
    for number in ids:
        name = f"{number}.wav"
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != digests[f"S07/{name}"]:
            raise ValueError(f"Unexpected WAV digest: {number}")
    with table.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(zip(range(2, 220), csv.DictReader(handle), strict=False))
    if len(rows) != 218 or any((row["Tag"], row["Date"]) != ("sw061b", "02-03-2015")
                               for _, row in rows):
        raise ValueError("Unexpected mapped annotation roster")
    rec_order = {rec: rank for rank, rec in enumerate(dict.fromkeys(row["REC"] for _, row in rows))}
    rows.sort(key=lambda item: (rec_order[item[1]["REC"]], int(item[1]["Whale"]), item[0]))
    row_iterator = iter(rows)
    crops = []
    for number in ids:
        with wave.open(str(directory / f"{number}.wav"), "rb") as handle:
            if (handle.getnchannels(), handle.getsampwidth(), handle.getframerate()) != (2, 2, RATE):
                raise ValueError(f"Unexpected WAV format: {number}")
            length = handle.getnframes()
            pcm = handle.readframes(length)
        if len(pcm) != 4 * length:
            raise ValueError(f"Truncated WAV: {number}")
        if number == 1390:
            continue
        line, row = next(row_iterator)
        start, duration = decimal(row["TsTo"]), decimal(row["Duration"])
        if start is None or duration is None or abs(length - RATE * (duration + 1)) > 2:
            raise ValueError(f"Invalid duration join: {number}")
        count = int(row["nClicks"])
        offsets = [Decimal(0)] if count > 0 else []
        for ordinal in range(1, count):
            gap = decimal(row.get(f"ICI{ordinal}", ""))
            if gap is None or gap <= 0:
                break
            offsets.append(offsets[-1] + gap)
        crops.append(Crop(number, line, row["REC"], start, pcm, tuple(offsets),
                          bool(offsets) and len(offsets) == count))
    return crops


def align(crops):
    neighbors, uncertain = defaultdict(list), defaultdict(list)
    links = []
    for a, b in combinations(crops, 2):
        nominal = round((b.start - a.start) * RATE)
        low = max(nominal - 600, 1200 - b.length)
        high = min(nominal + 600, a.length - 1200)
        if low > high:
            continue
        a_bytes, b_bytes = memoryview(a.pcm), memoryview(b.pcm)
        shifts = []
        for delta in range(low, high + 1):
            start = max(0, delta)
            stop = min(a.length, delta + b.length)
            x, y = 4 * start, 4 * (start - delta)
            if a_bytes[x:x + 32] == b_bytes[y:y + 32]:
                size = 4 * (stop - start)
                if a_bytes[x:x + size] == b_bytes[y:y + size]:
                    shifts.append(delta)
        if len(shifts) == 1:
            delta = shifts[0]
            links.append((a.clip, b.clip, delta))
            neighbors[a.clip].append((b.clip, delta))
            neighbors[b.clip].append((a.clip, -delta))
        else:
            uncertain[a.clip].append((nominal - 600, nominal + b.length + 600))
            uncertain[b.clip].append((-nominal - 600, -nominal + a.length + 600))
    position, bad = {}, set()
    for crop in crops:
        root = crop.clip
        if root in position:
            continue
        position[root] = (root, 0)
        queue = [root]
        for clip in queue:
            for other, delta in neighbors[clip]:
                proposed = (root, position[clip][1] + delta)
                if other not in position:
                    position[other] = proposed
                    queue.append(other)
                elif proposed != position[other]:
                    bad.add(root)
    return position, uncertain, bad, links


def marks_for(crops, positions):
    groups = defaultdict(list)
    for crop in crops:
        root, origin = positions[crop.clip]
        for ordinal, gap in enumerate(crop.offsets, 1):
            frame = 60000 + round(RATE * gap)
            groups[root].append(Mark(crop, ordinal, frame, crop.start + gap, root, origin + frame))
    clusters = []
    for marks in groups.values():
        previous = -float("inf")
        for mark in sorted(marks, key=lambda item: item.position):
            if mark.position - previous > 240:
                clusters.append([])
            mark.cluster = len(clusters) - 1
            clusters[-1].append(mark)
            previous = mark.position
    for cluster in clusters:
        cluster.sort(key=lambda mark: (mark.crop.line, mark.ordinal))
    return clusters


def near(mark, relative, radius, groups, records):
    for other in groups[mark.root]:
        if other.cluster != mark.cluster and abs(other.position - mark.position - relative) <= radius:
            return True
    center = mark.clock * RATE + relative
    return any(other.root != mark.root and abs(other.clock * RATE - center) <= radius
               for other in records[mark.crop.rec])


def read_window(mark, relative, lo, hi, uncertain, bad):
    crop = mark.crop
    left, right = mark.frame + relative + lo, mark.frame + relative + hi
    if mark.root in bad or any(left < end and right > start for start, end in uncertain[crop.clip]):
        return None, "unverified_overlap"
    if left < 0 or right > crop.length:
        return None, "edge"
    data = crop.read(left, right)
    if np.abs(data).max() >= 32735:
        return None, "rail"
    return data, None


def filtered(data, mode):
    if mode == "zero":
        return sosfiltfilt(SOS, data, axis=0)
    return sosfilt(SOS, sosfilt(SOS, data, axis=0), axis=0)


def rms(data):
    return float(np.sqrt(np.mean(data ** 2)))


def floors(data):
    return {mode: 8 * rms(filtered(data[:1800], mode)[720:1440])
            for mode in ("zero", "forward")}


def crossings(data, threshold):
    power = np.mean(data ** 2, axis=1)
    above = np.zeros(len(data), dtype=bool)
    above[7:] = np.convolve(power, np.ones(8) / 8, mode="valid") >= threshold ** 2
    return np.flatnonzero(above[1:] & ~above[:-1]) + 1 - WIDTH


def gate(values, low, high):
    return [int(value) for value in values if low <= value <= high]


def injection(mark, context, lead=90):
    groups, records, uncertain, bad = context
    background, reason = read_window(mark, -3600, -WIDTH, WIDTH, uncertain, bad)
    if reason:
        return None, "background_" + reason
    if near(mark, -3600, 2400, groups, records):
        return None, "background_other_mark"
    donor, reason = read_window(mark, 0, -1680, 240, uncertain, bad)
    if reason:
        return None, "donor_" + reason
    if near(mark, 0, 1440, groups, records):
        return None, "donor_other_mark"
    donor -= np.median(donor[:720], axis=0)
    peak = 1560 + int(np.argmax(np.mean(donor[1560:1801] ** 2, axis=1)))
    base = rms(donor[:720])
    if base <= 0 or rms(donor[peak]) < 10 * base:
        return None, "donor_level"
    waveform = donor[peak - lead:peak + 90].copy()
    rise = (1 - np.cos(np.pi * np.arange(12) / 11)) / 2
    rise_length = min(12, lead + 1)
    fade_in = (1 - np.cos(np.pi * np.arange(rise_length) / (rise_length - 1))) / 2
    waveform[:rise_length] *= fade_in[:, None]
    waveform[-12:] *= rise[::-1, None]
    echo = np.zeros((len(waveform) + 96, 2))
    for delay, gain in ((0, 1), (36, 0.5), (96, 0.25)):
        echo[delay:delay + len(waveform)] += waveform * gain
    raw_base = background[720:1440]
    gain_reference = rms(raw_base - np.mean(raw_base, axis=0))
    thresholds = floors(background)
    if gain_reference <= 0 or min(thresholds.values()) <= 0:
        return None, "baseline_zero"
    signals = {"untouched": background}
    for name, pulse in (("direct", waveform), ("echo", echo)):
        peak_rms = rms(pulse[np.argmax(np.mean(pulse ** 2, axis=1))])
        if peak_rms <= 0:
            return None, "signal_zero"
        for db in (20, 30):
            target = gain_reference * 10 ** (db / 20)
            added = pulse * (target / peak_rms)
            if abs(np.sqrt(np.max(np.mean(added ** 2, axis=1))) / target - 1) > 1e-9:
                raise RuntimeError("Gain matching failed")
            mixed = background.copy()
            mixed[WIDTH:WIDTH + len(added)] += added
            if np.abs(mixed).max() >= 32735:
                return None, "mixed_rail"
            if mixed[:WIDTH].tobytes() != background[:WIDTH].tobytes():
                raise RuntimeError("An addition changed the input prefix")
            signals[f"{name}{db}"] = mixed
    return (signals, thresholds), None


def measure_injection(signals, thresholds):
    result = {}
    for mode, threshold in thresholds.items():
        output = {arm: filtered(signal, mode) for arm, signal in signals.items()}
        if mode == "forward" and any(
                np.max(np.abs(data[:WIDTH] - output["untouched"][:WIDTH])) > 1e-10
                for data in output.values()):
            raise RuntimeError("Forward injected prefix was not invariant")
        result[mode] = {}
        for arm, data in output.items():
            values = crossings(data, threshold)
            result[mode][arm] = [gate(values, -60, -6), gate(values, 0, 240)]
        if mode == "forward" and any(early != result[mode]["untouched"][0]
                                      for early, _ in result[mode].values()):
            raise RuntimeError("Forward injected decision was not invariant")
    return result


def natural(mark, shift, context):
    groups, records, uncertain, bad = context
    data, reason = read_window(mark, shift, -WIDTH, WIDTH, uncertain, bad)
    if reason:
        return None, reason
    if near(mark, shift, 240, groups, records):
        return None, "other_mark"
    thresholds = floors(data)
    if min(thresholds.values()) <= 0:
        return None, "baseline_zero"
    limited = data.copy()
    limited[WIDTH - 29:] = data[WIDTH - 30]
    result = {}
    for mode, threshold in thresholds.items():
        full, cut = filtered(data, mode), filtered(limited, mode)
        if mode == "forward" and np.max(np.abs(full[:WIDTH - 29] - cut[:WIDTH - 29])) > 1e-10:
            raise RuntimeError("Forward native prefix was not invariant")
        full_events, cut_events = crossings(full, threshold), crossings(cut, threshold)
        result[mode] = [gate(full_events, -90, -36), gate(cut_events, -90, -36),
                        gate(full_events, -30, 240)]
        if mode == "forward" and result[mode][0] != result[mode][1]:
            raise RuntimeError("Forward native decision was not invariant")
    return result, None


def locator(mark):
    return [mark.crop.clip, mark.crop.line, mark.ordinal, mark.root, mark.crop.rec]


def summarize(rows, kind):
    modes = ("zero", "forward")
    if kind == "injected":
        return {mode: {arm: {
            "early": sum(bool(case[mode][arm][0]) for case in rows),
            "recovered": sum(bool(case[mode][arm][1]) for case in rows),
            "created": sum(bool(case[mode][arm][0]) and not case[mode]["untouched"][0] for case in rows),
            "suppressed": sum(not case[mode][arm][0] and bool(case[mode]["untouched"][0]) for case in rows),
        } for arm in ("untouched", "direct20", "direct30", "echo20", "echo30")} for mode in modes}
    return {mode: {
        "created": sum(bool(case[mode][0]) and not case[mode][1] for case in rows),
        "lost": sum(not case[mode][0] and bool(case[mode][1]) for case in rows),
        "recovered": sum(bool(case[mode][2]) for case in rows),
        "full": sum(bool(case[mode][0]) for case in rows),
        "cut": sum(bool(case[mode][1]) for case in rows),
    } for mode in modes}


def run(crops, review_gate=False):
    positions, uncertain, bad, links = align(crops)
    clusters = marks_for(crops, positions)
    groups, records, root_recs = defaultdict(list), defaultdict(list), defaultdict(set)
    for crop in crops:
        root_recs[positions[crop.clip][0]].add(crop.rec)
    for cluster in clusters:
        for mark in cluster:
            groups[mark.root].append(mark)
            records[mark.crop.rec].append(mark)
    context = groups, records, uncertain, bad

    injected, native = [], {str(shift): [] for shift in (0, -30, 30)}
    excluded = []
    for cluster in clusters:
        for mark in cluster:
            eligible, reason = injection(mark, context) if mark.crop.complete else (None, "partial")
            if eligible is None:
                excluded.append(["injected", locator(mark), reason])
                continue
            injected.append([locator(mark), eligible, mark])
            break
        for shift in native:
            for mark in cluster:
                result, reason = natural(mark, int(shift), context) if mark.crop.complete else (None, "partial")
                if result is None:
                    excluded.append([shift, locator(mark), reason])
                    continue
                native[shift].append([locator(mark), result])
                break

    # Select the first eligible site by annotation order in each exact-overlap component.
    chosen_roots = set()
    selected = []
    review_rows, review_excluded = [], []
    for loc, eligible, mark in sorted(injected, key=lambda case: case[0][1:3]):
        if loc[3] in chosen_roots:
            excluded.append(["injected", loc, "component_already_selected"])
            continue
        chosen_roots.add(loc[3])
        selected.append([loc, measure_injection(*eligible)])
        if review_gate:
            near_peak, reason = injection(mark, context, lead=2)
            if reason is None:
                review_rows.append([loc, measure_injection(*near_peak)])
            else:
                review_excluded.append([loc, reason])
    rec_cases = defaultdict(list)
    for loc, case in selected:
        rec_cases[loc[-1]].append((loc, case))
    supported = {rec: cases for rec, cases in rec_cases.items() if len(cases) >= 5}
    primary = [case for cases in supported.values() for _, case in cases]
    totals = summarize(primary, "injected")
    rec_rates = {rec: mean(bool(case["zero"]["echo30"][0]) and not case["zero"]["untouched"][0]
                           for _, case in cases)
                 for rec, cases in supported.items()}
    omissions = {}
    for removed in supported:
        for drop_linked in (False, True):
            rates = []
            for rec, cases in supported.items():
                kept = [case for loc, case in cases if not drop_linked or removed not in root_recs[loc[3]]]
                if rec != removed and kept:
                    rates.append(mean(bool(case["zero"]["echo30"][0]) and not case["zero"]["untouched"][0]
                                      for case in kept))
            omissions[f"{removed}:{'linked' if drop_linked else 'rec'}"] = mean(rates) if rates else None
    rate = mean(rec_rates.values()) if rec_rates else None
    leads = [min(case["zero"]["echo30"][0]) for case in primary
             if case["zero"]["echo30"][0] and not case["zero"]["untouched"][0]]
    ready = (len(primary) >= 80 and len(supported) >= 5
             and all(5 * totals[mode][arm]["recovered"] >= 4 * len(primary)
                     for mode in totals for arm in ("direct30", "echo30")))
    verdict = "unresolved"
    if ready:
        verdict = ("material" if rate >= 0.05 and all(value is not None and value > 0
                   for value in omissions.values()) else "below_registered_rule")
    aggregate = {
        "sources": {"crops": len(crops), "marks": sum(len(c) for c in clusters),
                    "components": len(groups), "joins": len(links), "unique_marks": len(clusters),
                    "inconsistent_components": len(bad),
                    "uncertain_pairs": sum(map(len, uncertain.values())) // 2},
        "recs": {rec: len(rows) for rec, rows in rec_cases.items()},
        "injected_sites_all": len(selected), "injected_sites_supported": len(primary),
        "injected": totals, "rec_rates": rec_rates, "omissions": omissions,
        "equal_rec_created": rate, "worst_created_lead_frames": min(leads, default=None),
        "native": {shift: {"n": len(rows), "counts": summarize([c for _, c in rows], "native")}
                   for shift, rows in native.items()},
        "excluded": {panel: dict(Counter(reason for p, _, reason in excluded if p == panel))
                     for panel in ["injected", *native]},
        "verdict": verdict,
    }
    if review_gate:
        kept = [case for loc, case in review_rows if loc[-1] in supported]
        aggregate["post_hoc_gate"] = {
            "lead_to_donor_peak_frames": 2,
            "original_sites": len(primary),
            "retained_sites": len(kept),
            "excluded": dict(Counter(reason for loc, reason in review_excluded if loc[-1] in supported)),
            "by_filter": summarize(kept, "injected"),
        }
    return dict(aggregate=aggregate, links=links, injected=selected, native=native, excluded=excluded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s07", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--review-gate", action="store_true",
                        help="rerun known-support additions with a shorter imposed onset-to-peak lead")
    args = parser.parse_args()
    if args.ledger is not None and args.cases is not None:
        parser.error("Specify the private case ledger once")
    ledger_path = args.cases or args.ledger
    result = run(load(args.s07, args.s19a), args.review_gate)
    if ledger_path is not None:
        ledger_path.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False) + "\n",
                               encoding="utf-8")
    print(json.dumps(result["aggregate"], indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
