"""Frozen S07 stereo spectral-tilt comparison. Inputs stay outside Git."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from statistics import mean, median
import subprocess
import wave

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

RATE = 120_000
WAVS = range(1204, 1423)
CSV_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
WINDOW = np.hanning(240)
D = Decimal


@dataclass
class Crop:
    clip: int
    line: int
    rec: str
    focal: str
    origin: Decimal
    raw: bytes
    times: list
    complete: bool

    @property
    def frames(self):
        return len(self.raw) // 4


@dataclass
class Mark:
    crop: Crop
    ordinal: int
    time: Decimal
    frame: int
    component: int
    coordinate: int

    @property
    def key(self):
        return self.crop.line, self.ordinal


def finite(text):
    value = D((text or "").strip() or "NaN")
    return value if value.is_finite() else None


def read_inputs(audio, table):
    if MANIFEST.is_file():
        manifest_text = MANIFEST.read_text(encoding="ascii")
    else:
        manifest_text = subprocess.check_output(
            ["git", "show", "b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/stereo-caller-label.sha256"],
            cwd=MANIFEST.parents[1], encoding="ascii"
        )
    hashes = dict(line.split()[::-1] for line in manifest_text.splitlines())
    if sha256(table.read_bytes()).hexdigest() != CSV_HASH:
        raise ValueError("S19A hash mismatch")
    for clip in WAVS:
        name = f"{clip}.wav"
        if sha256((audio / name).read_bytes()).hexdigest() != hashes[f"S07/{name}"]:
            raise ValueError(f"S07 hash mismatch: {name}")

    rows = []
    extra = defaultdict(list)
    counts = Counter()
    with table.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            if line <= 219 and (row["Tag"], row["Date"]) != ("sw061b", "02-03-2015"):
                raise ValueError(f"Wrong deployment: line {line}")
            if (row["Tag"], row["Date"]) != ("sw061b", "02-03-2015"):
                continue
            start = finite(row["TsTo"])
            n = int(D(row["nClicks"]))
            times = [start] if start is not None and n > 0 else []
            if times:
                for i in range(1, n):
                    gap = finite(row.get(f"ICI{i}"))
                    if gap is None or gap <= 0:
                        break
                    times.append(times[-1] + gap)
            complete = n > 0 and len(times) == n
            counts["omitted_mark_positions"] += max(0, n - len(times))
            if line <= 219:
                rows.append((line, row, start, times, complete))
                counts["incomplete_codas"] += not complete
            else:
                extra[row["REC"]].extend(times)

    order = list(dict.fromkeys(row["REC"] for _, row, *_ in rows))
    rows.sort(key=lambda info: (order.index(info[1]["REC"]), int(D(info[1]["Whale"])), info[0]))
    crops = []
    for clip, (line, row, start, times, complete) in zip(
        (number for number in WAVS if number != 1390), rows, strict=True
    ):
        with wave.open(str(audio / f"{clip}.wav"), "rb") as source:
            length = source.getnframes()
            if (source.getnchannels(), source.getframerate(), source.getsampwidth()) != (2, RATE, 2):
                raise ValueError(f"Wrong PCM format: {clip}")
            raw = source.readframes(length)
        duration = finite(row["Duration"])
        if (len(raw) != 4 * length or start is None or duration is None
                or abs(length - RATE * (duration + 1)) > 2):
            raise ValueError(f"Bad PCM length or timing: {clip}")
        crops.append(Crop(clip, line, row["REC"], row["Focal"], start - D("0.5"),
                          raw, times, complete))
    return crops, extra, counts


def overlap(crops, independent=False):
    """Apply the pinned #2345 exact-frame rule."""
    links = defaultdict(list)
    uncertain = defaultdict(list)
    stats = Counter(dict(candidates=0, verified=0, cross_rec=0, inconsistent=0, unresolved=0))
    for a, b in combinations(crops, 2):
        nominal = round((b.origin - a.origin) * RATE)
        low = max(nominal - 600, 1200 - b.frames)
        high = min(nominal + 600, a.frames - 1200)
        if low > high:
            continue
        stats["candidates"] += 1
        shifts = []
        raw_a, raw_b = memoryview(a.raw), memoryview(b.raw)
        for shift in range(low, high + 1):
            left, right = max(0, shift), min(a.frames, shift + b.frames)
            x, y = 4 * left, 4 * (left - shift)
            if not independent and raw_a[x:x + 32] != raw_b[y:y + 32]:
                continue
            size = 4 * (right - left)
            if raw_a[x:x + size] == raw_b[y:y + size]:
                shifts.append(shift)
        if len(shifts) == 1:
            shift = shifts[0]
            links[a.clip].append((b.clip, shift))
            links[b.clip].append((a.clip, -shift))
            stats["verified"] += 1
            stats["cross_rec"] += a.rec != b.rec
        else:
            stats["unresolved"] += 1
            uncertain[a.clip].append((nominal - 600, nominal + b.frames + 600))
            uncertain[b.clip].append((-nominal - 600, -nominal + a.frames + 600))

    coordinates = {}
    inconsistent = set()
    for crop in crops:
        root = crop.clip
        if root in coordinates:
            continue
        coordinates[root] = root, 0
        pending = [root]
        for clip in pending:
            for other, shift in links[clip]:
                address = root, coordinates[clip][1] + shift
                if other not in coordinates:
                    coordinates[other] = address
                    pending.append(other)
                elif coordinates[other] != address:
                    inconsistent.add(root)
    stats["components"] = len({root for root, _ in coordinates.values()})
    stats["inconsistent"] = len(inconsistent)
    return coordinates, uncertain, inconsistent, stats


def located(crops, coordinates):
    for crop in crops:
        root, origin = coordinates[crop.clip]
        for ordinal, t in enumerate(crop.times, 1):
            center = round((t - crop.origin) * RATE)
            yield Mark(crop, ordinal, t, center, root, origin + center)


def spectral(samples):
    freq = np.fft.rfft((samples - samples.mean(axis=0)) * WINDOW[:, None], axis=0)
    power = np.abs(freq) ** 2
    return np.stack((power[8:25].sum(axis=0), power[32:61].sum(axis=0)))


def feature(signal):
    low, high = signal
    return float(10 * np.log10(high[1] * low[0] / (low[1] * high[0]))), float(
        10 * np.log10(signal.sum())
    )


def synthetic():
    j = np.arange(240)
    low = np.cos(2 * np.pi * 16 * j / 240)
    high = np.cos(2 * np.pi * 46 * j / 240)
    channels = np.column_stack((low + high, low + 2 * high))
    observed, _ = feature(spectral(channels))
    scaled, _ = feature(spectral(channels * [7, 3]))
    if abs(observed - 10 * np.log10(4)) > 1e-4 or abs(observed - scaled) > 1e-12:
        raise AssertionError((observed, scaled))
    return observed


def measure(mark, rec_marks, extra, uncertain, bad, cutoff=None):
    crop, t, frame = mark.crop, mark.time, mark.frame
    if not crop.complete:
        return "incomplete"
    if mark.component in bad or any(frame - 1320 < hi and frame + 360 >= lo
                                    for lo, hi in uncertain[crop.clip]):
        return "overlap"
    if frame - 1320 < 0 or frame + 120 > crop.frames:
        return "edge"
    centers = (t, t - D(".010"))

    def near(time):
        return (cutoff is None or time <= cutoff) and any(
            abs(time - center) <= D(".003") for center in centers
        )

    if any(near(m.time) and (m.component, m.coordinate) != (mark.component, mark.coordinate)
           for m in rec_marks[crop.rec]) or any(near(t) for t in extra[crop.rec]):
        return "other_mark"

    windows = []
    for center in (frame, frame - 1200):
        samples = np.frombuffer(crop.raw, dtype="<i2", count=480, offset=4 * (center - 120))
        if np.any(samples >= 32735) or np.any(samples <= -32735):
            return "rail"
        windows.append(spectral(samples.reshape(240, 2).astype(float)))
    signal, background = windows
    if np.any(background <= 0) or np.any(signal < 4 * background):
        return "noise"
    return feature(signal)


def canonical(marks):
    grouped = defaultdict(list)
    for mark in marks:
        grouped[mark.component].append(mark)
    duplicates = set()
    for sequence in grouped.values():
        run = []
        for mark in sorted(sequence, key=lambda m: m.coordinate):
            if run and mark.coordinate - run[-1].coordinate > 240:
                winner = min(m.key for m in run)
                duplicates.update(m.key for m in run if m.key != winner)
                run = []
            run.append(mark)
        if run:
            winner = min(m.key for m in run)
            duplicates.update(m.key for m in run if m.key != winner)
    return duplicates


def choose(previous, peers, features, same_role=False):
    previous_level = features[previous.key][1]
    return next((donor for donor in peers if D(0) < previous.time - donor.time <= D(30)
                 and donor.crop.line != previous.crop.line
                 and donor.component != previous.component
                 and abs(features[donor.key][1] - previous_level) <= 3
                 and (not same_role or donor.crop.focal == previous.crop.focal)), None)


def reduce(records):
    cells = defaultdict(lambda: defaultdict(list))
    for rec, line, values in records:
        cells[rec][line].append(values)
    by_rec = {}
    for rec, codas in sorted(cells.items()):
        averages = [tuple(map(mean, zip(*values))) for values in codas.values()]
        by_rec[rec] = {"targets": sum(map(len, codas.values())), "codas": len(codas),
                       "errors": tuple(map(mean, zip(*averages)))}
    errors = tuple(map(mean, zip(*(cell["errors"] for cell in by_rec.values())))) if by_rec else ()
    return errors, by_rec


def finish(primary):
    errors, by_rec = reduce(primary)
    omissions = {}
    if len(by_rec) > 1:
        for rec in by_rec:
            omissions[rec] = mean(cell["errors"][1] - cell["errors"][0]
                                  for other, cell in by_rec.items() if other != rec)
    n_codas = sum(cell["codas"] for cell in by_rec.values())
    gain = errors[1] - errors[0] if errors else None
    status = "insufficient"
    if len(primary) >= 60 and n_codas >= 20 and len(by_rec) >= 4:
        status = "lead" if gain >= 0.5 and min(omissions.values()) > 0 else "failed"
    return {"targets": len(primary), "codas": n_codas, "by_rec": by_rec, "errors": errors,
            "gain": gain, "omissions": omissions, "status": status}


def run(audio, table):
    standard = synthetic()
    crops, extra, counts = read_inputs(audio, table)
    coordinates, uncertain, bad, overlap_counts = overlap(crops)
    marks = list(located(crops, coordinates))
    rec_marks = defaultdict(list)
    for mark in marks:
        rec_marks[mark.crop.rec].append(mark)
    duplicates = canonical(marks)
    features, reason = {}, {}
    for mark in marks:
        data = measure(mark, rec_marks, extra, uncertain, bad)
        if isinstance(data, str):
            reason[mark.key] = data
        elif mark.key in duplicates:
            reason[mark.key] = "duplicate"
        else:
            features[mark.key] = data
    recoverable = [mark for mark in marks if mark.key in features]
    peers = {rec: sorted((m for m in candidates if m.key in features),
                         key=lambda m: (-m.time, m.key)) for rec, candidates in rec_marks.items()}
    component_recs = defaultdict(set)
    for crop in crops:
        component_recs[coordinates[crop.clip][0]].add(crop.rec)
    calibration = {}
    for rec, group in peers.items():
        if group:
            first = group[-1].time
            earlier = [m for m in recoverable if m.time < first and rec not in component_recs[m.component]]
            if len(earlier) >= 20 and len({m.crop.rec for m in earlier}) >= 2:
                calibration[rec] = median(features[m.key][0] for m in earlier)

    primary, role, diagnostic, cases = [], [], [], []
    by_coda = defaultdict(list)
    for mark in marks:
        by_coda[mark.crop.line].append(mark)
    opportunities = Counter()
    prefix_rechecks = 0
    for line, sequence in by_coda.items():
        rec = sequence[0].crop.rec
        for previous, target in zip(sequence, sequence[1:]):
            entry = {"previous": previous.key, "target": target.key, "clip": target.crop.clip,
                     "target_frame": target.frame, "rec": rec}
            cases.append(entry)
            gap = target.time - previous.time
            if not D(".006") < gap <= D(1):
                entry["status"] = "gap"
            elif previous.key not in features:
                entry["status"] = "previous_" + reason[previous.key]
            elif (donor := choose(previous, peers[rec], features)) is None:
                entry["status"] = "no_donor"
            else:
                opportunities["issued"] += 1
                entry["donor"] = donor.key
                for m in (previous, donor):
                    cutoff = previous.time + D(".003")
                    if measure(m, rec_marks, extra, uncertain, bad, cutoff) != features[m.key]:
                        raise AssertionError(f"Prefix mismatch {m.key}")
                    prefix_rechecks += 1
                if target.key not in features:
                    entry["status"] = "target_" + reason[target.key]
                else:
                    entry["status"] = "scored"
                    outcome = features[target.key][0]
                    errors = tuple(abs(features[m.key][0] - outcome) for m in (previous, donor))
                    entry["errors"] = errors
                    primary.append((rec, line, errors))
                    if (alternate := choose(previous, peers[rec], features, same_role=True)) is not None:
                        alt_error = abs(features[alternate.key][0] - outcome)
                        entry["role_donor"] = alternate.key
                        entry["role_error"] = alt_error
                        role.append((rec, line, (errors[0], alt_error)))
                    if rec in calibration:
                        diag_error = abs(calibration[rec] - outcome)
                        entry["fixed_error"] = diag_error
                        diagnostic.append((rec, line, (*errors, diag_error)))
            opportunities[entry["status"]] += 1
    result = finish(primary)
    result.update(complete=len(crops) - counts["incomplete_codas"], marks=len(marks),
                  usable=len(features), overlap=dict(overlap_counts), input_counts=dict(counts),
                  excluded=dict(Counter(reason.values())), opportunities=dict(opportunities),
                  role_targets=len(role), role_errors=reduce(role)[0],
                  fixed_targets=len(diagnostic), fixed_errors=reduce(diagnostic)[0],
                  prefix_rechecks=prefix_rechecks, synthetic_tilt=standard,
                  differences=dict(Counter("gain" if v[0] < v[1] else
                                           "tie" if v[0] == v[1] else "loss" for _, _, v in primary)))
    return result, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    result, cases = run(args.audio, args.s19a)
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.audit:
        args.audit.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
