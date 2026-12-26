"""Compare PCM support for supplied recent and earlier starts on the #794 clock."""

import argparse
from bisect import bisect_right
from collections import Counter
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import wave

FS = 120_000
STEP = 200_000
CUTOFF = 26_800_000_000
BANDS = ((200_000, 800_000), (1_200_000, 1_800_000))
MODES = ("single", "joined", "past_single", "past_joined")
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verified(path, expected):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, f"Digest mismatch: {path.name}")
    return data


def annotation_time(row):
    return round(float(row["TsTo"]) * 1_000_000)


def frames(microseconds):
    return round(Fraction(microseconds * FS, 1_000_000))


@dataclass
class Crop:
    number: int
    onset: int
    nominal: int
    pcm: bytes
    start: int

    @property
    def end(self):
        return self.start + len(self.pcm) // 4


def inputs(table, folder):
    manifest = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    pins = {name: digest for digest, name in map(str.split, verified(manifest, MANIFEST).decode().splitlines())}
    raw = verified(table, pins[TABLE]).decode("utf-8-sig")
    rows = list(enumerate(csv.DictReader(StringIO(raw)), 2))
    mapped = rows[:218]
    require(len(mapped) == 218 and all(r["Tag"] == "sw061b" for _, r in mapped), "Mapped tag mismatch")
    rec_order = list(dict.fromkeys(r["REC"] for _, r in mapped))
    mapped.sort(key=lambda pair: (rec_order.index(pair[1]["REC"]), int(float(pair[1]["Whale"])), pair[0]))
    mapping = dict(zip((n for n in range(1204, 1423) if n != 1390), (r for _, r in mapped), strict=True))
    crops = []
    for number in range(1204, 1423):
        name = f"{number}.wav"
        with wave.open(BytesIO(verified(folder / name, pins[f"S07/{name}"]))) as audio:
            require((audio.getframerate(), audio.getnchannels(), audio.getsampwidth(), audio.getcomptype())
                    == (FS, 2, 2, "NONE"), f"Unexpected PCM format: {name}")
            size = audio.getnframes()
            pcm = audio.readframes(size)
        require(len(pcm) == 4 * size, f"Truncated PCM: {name}")
        if number == 1390:
            continue
        row = mapping[number]
        require(abs(size - FS * (Fraction(row["Duration"]) + 1)) <= Fraction(5, 2), f"Length mismatch: {name}")
        nominal = round(FS * (Fraction(row["TsTo"]) - Fraction(1, 2)))
        crops.append(Crop(number, annotation_time(row), nominal, pcm, nominal))
    marks = [(annotation_time(row), i, row["Focal"]) for i, row in rows if row["Tag"] == "sw061b"]
    return crops, sorted(marks)


def matches(candidate, start, group):
    end = start + len(candidate.pcm) // 4
    found = False
    for crop in group:
        left, right = max(start, crop.start), min(end, crop.end)
        if left >= right:
            continue
        found = True
        if candidate.pcm[4*(left-start):4*(right-start)] != crop.pcm[4*(left-crop.start):4*(right-crop.start)]:
            return False
    return found


def components(crops):
    groups = []
    for crop in sorted(crops, key=lambda c: (c.nominal, c.number)):
        if not groups or crop.nominal >= max(c.end for c in groups[-1]):
            groups.append([crop])
            continue
        group = groups[-1]
        placements = [i for i in range(crop.nominal - 10, crop.nominal + 11) if matches(crop, i, group)]
        require(len(placements) == 1, f"Nonunique placement: {crop.number}")
        crop.start, = placements
        group.append(crop)
    require(len(groups) == 148, "Unexpected component count")
    return groups


def merge(intervals):
    """Merge only intervals sharing at least one PCM frame."""
    runs = []
    for start, end in sorted(intervals):
        if runs and start < runs[-1][1]:
            runs[-1] = (runs[-1][0], max(runs[-1][1], end))
        else:
            runs.append((start, end))
    return runs


def contains(intervals, start, end):
    return any(left <= start and end <= right for left, right in intervals)


def audit(marks, groups, pad=0):
    wearers = [(at, row) for at, row, role in marks if role == "1.0"]
    others = [(at, row) for at, row, role in marks if role == "0.0"]
    wearer_times = [at for at, _ in wearers]
    other_times = [at for at, _ in others]
    intervals = [[(c.start, c.end) for c in group] for group in groups]
    bounds = [merge(interval) for interval in intervals]
    starts = [run[0][0] for run in bounds]
    records = []
    full_risk = 0
    for t in range(0, CUTOFF, STEP):
        next_wearer = bisect_right(wearer_times, t)
        if not next_wearer or not 1_000_000 <= t-wearer_times[next_wearer-1] <= 8_000_000:
            continue
        full_risk += 1
        frame = frames(t)
        i = bisect_right(starts, frame) - 1
        if i < 0 or not contains(bounds[i], frame, frame+1):
            continue
        target = next_wearer < len(wearers) and wearers[next_wearer][0] <= t+STEP
        target_row = wearers[next_wearer][1] if target else None
        past = [(c.start, c.end) for c in groups[i] if c.onset <= t]
        panels = (intervals[i], bounds[i], past, merge(past))
        bands = []
        for young, old in BANDS:
            left, right = bisect_right(other_times, t-old), bisect_right(other_times, t-young)
            cues = others[left:right]
            rows = [[row for at, row in cues if contains(panel, frames(at)-240-pad, frame+pad)] for panel in panels]
            context = [contains(panel, frames(t-old)-pad, frames(t+STEP)+pad) for panel in panels]
            bands.append((list(row for _, row in cues), rows, context))
        records.append((i, t, target_row, bands))
    return full_risk, records


def summarize(records, band):
    positives = [item[3][band] for item in records if item[3][band][0]]
    row_sets = [set().union(*(set(item[1][mode]) for item in positives)) for mode in range(len(MODES))]
    gains = [(item[0], item[3][band][1][1]) for item in records
             if item[3][band][1][1] and not item[3][band][1][0]]
    return {
        "positive": len(positives),
        "cue_rows": len(set().union(*(set(item[0]) for item in positives))),
        "support": [sum(bool(item[1][mode]) for item in positives) for mode in range(len(MODES))],
        "supported_rows": list(map(len, row_sets)),
        "join_gains": len(gains),
        "gain_rows": len(set().union(*(set(rows) for _, rows in gains))),
        "gain_components": len({i for i, _ in gains}),
        "later_crop_only": sum(bool(rows[1]) and not rows[3] for _, rows, _ in positives),
        "context": [sum(item[3][band][2][mode] for item in records) for mode in range(len(MODES))],
    }


def contrast(values):
    if any(not v["positive"] for v in values):
        return None
    recent, earlier = [Fraction(v["support"][1]-v["support"][0], v["positive"]) for v in values]
    return earlier - recent


def report(full_risk, records, padded, groups):
    bands = [summarize(records, band) for band in range(2)]
    targets = [item for item in records if item[2] is not None]
    both = [item for item in records if all(band[0] for band in item[3])]
    component_ids = range(len(groups))
    roster = Counter(item[0] for item in records)
    largest = max(component_ids, key=lambda i: (roster[i], -i))
    omissions = [contrast([summarize([r for r in records if r[0] != i], band) for band in range(2)])
                 for i in component_ids]
    finite = [value for value in omissions if value is not None]
    support_floor = bands[1]["gain_rows"] >= 5 and bands[1]["gain_components"] >= 3
    advantage = all(v["positive"] for v in bands) and Fraction(bands[0]["support"][0], bands[0]["positive"]) > Fraction(bands[1]["support"][0], bands[1]["positive"])
    decision = "inconclusive" if not support_floor else "supported" if advantage and len(finite) == len(groups) and min(finite) > 0 else "failed"
    return {
        "modes": MODES,
        "components": len(groups),
        "component_sizes": dict(Counter(map(len, groups))),
        "full_risk": full_risk,
        "clocks": len(records),
        "targets": len(targets),
        "target_rows": len({item[2] for item in targets}),
        "both_clocks": len(both),
        "bands": bands,
        "targets_bands": [summarize(targets, band) for band in range(2)],
        "both_bands": [summarize(both, band) for band in range(2)],
        "expanded_bands": [summarize(padded, band) for band in range(2)],
        "contrast": str(contrast(bands)),
        "omission_range": [str(min(finite)), str(max(finite))] if finite else [],
        "largest_omitted": [largest+1, roster[largest], str(omissions[largest])],
        "decision": decision,
        "active_components": [[i+1, roster[i], *[[v["positive"], v["support"], v["gain_rows"]] for v in
                              (summarize([r for r in records if r[0] == i], band) for band in range(2))]]
                              for i in component_ids if roster[i]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--exceptions", type=Path, help="Private output path for every unsupported or gained cue clock")
    args = parser.parse_args()
    crops, marks = inputs(args.table, args.audio)
    groups = components(crops)
    risk, records = audit(marks, groups)
    _, padded = audit(marks, groups, pad=10)
    print(json.dumps(report(risk, records, padded, groups), indent=2))
    if args.exceptions is not None:
        details = [(i+1, t, target, band, cue_rows, support) for i, t, target, panels in records
                   for band, (cue_rows, support, _) in enumerate(panels) if cue_rows and not all(support)]
        args.exceptions.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
