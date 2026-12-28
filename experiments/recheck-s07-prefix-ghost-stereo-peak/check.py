"""Independent S07 audit reconstruction using rational clocks and explicit filter padding."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import hashlib
from itertools import combinations, groupby
import json
import os
import subprocess
from pathlib import Path
from statistics import mean
import wave

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi


FS = 120000
MIDDLE = 2400
FILTER = butter(4, (2000, 45000), fs=FS, btype="bandpass", output="sos")


def read_inputs(directory, table):
    manifest = Path(__file__).resolve().parent.parent / "stereo-caller-label.sha256"
    manifest_text = manifest.read_text(encoding="utf-8") if manifest.is_file() else subprocess.check_output(
        ["git", "-C", str(manifest.parent.parent), "show",
         "b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/stereo-caller-label.sha256"],
        text=True, encoding="utf-8",
    )
    entries = [line.split() for line in manifest_text.splitlines()]
    waveforms = {}
    for digest, label in entries:
        path = directory / Path(label).name if label.startswith("S07/") else table
        with path.open("rb") as handle:
            actual = hashlib.file_digest(handle, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"Hash mismatch for {label}")
        if label.startswith("S07/"):
            with wave.open(str(path), "rb") as reader:
                if reader.getparams()[:3] != (2, 2, FS):
                    raise ValueError(f"Format mismatch for {label}")
                frames = reader.getnframes()
                data = np.frombuffer(reader.readframes(frames), "<i2").reshape(-1, 2)
                if len(data) != frames:
                    raise ValueError(f"Incomplete WAV for {label}")
            waveforms[int(path.stem)] = data
    if set(waveforms) != set(range(1204, 1423)):
        raise ValueError("Unexpected manifest inventory")
    del waveforms[1390]
    with table.open(encoding="utf-8-sig", newline="") as handle:
        by_rec = defaultdict(list)
        for line, row in enumerate(csv.DictReader(handle), 2):
            if line > 219:
                break
            if (row["Tag"], row["Date"]) != ("sw061b", "02-03-2015"):
                raise ValueError("Unexpected date or tag")
            by_rec[row["REC"]].append((int(row["Whale"]), line, row))
    rows = [entry for group in by_rec.values() for entry in sorted(group)]
    metadata = {}
    for clip, (_, line, row) in zip(sorted(waveforms), rows, strict=True):
        start = Fraction(row["TsTo"])
        if abs(FS * (1 + Fraction(row["Duration"])) - len(waveforms[clip])) > 2:
            raise ValueError("Duration does not match the WAV")
        count = int(row["nClicks"])
        clocks = [start] if count else []
        for index in range(1, count):
            try:
                gap = Fraction(row.get(f"ICI{index}", ""))
            except ValueError:
                break
            if gap <= 0:
                break
            clocks.append(clocks[-1] + gap)
        metadata[clip] = (row["REC"], line, start, clocks, bool(clocks) and len(clocks) == count)
    return waveforms, metadata


def join(waves, metadata):
    links, unclear = [], defaultdict(list)
    for a, b in combinations(sorted(waves), 2):
        x, y = waves[a], waves[b]
        nominal = round(FS * (metadata[b][2] - metadata[a][2]))
        if min(nominal + 600, len(x) - 1200) < max(nominal - 600, 1200 - len(y)):
            continue
        offsets = []
        for shift in range(nominal - 600, nominal + 601):
            a_start, b_start = max(shift, 0), max(-shift, 0)
            size = min(len(x) - a_start, len(y) - b_start)
            if size >= 1200 and tuple(x[a_start]) == tuple(y[b_start]) and np.array_equal(
                    x[a_start:a_start + size], y[b_start:b_start + size]):
                offsets.append(shift)
        if len(offsets) == 1:
            links.append([a, b, offsets[0]])
        else:
            unclear[a].append((nominal - 600, nominal + len(y) + 600))
            unclear[b].append((-nominal - 600, -nominal + len(x) + 600))
    components = {clip: {clip: 0} for clip in waves}
    owners = {clip: clip for clip in waves}
    conflicts = set()
    for a, b, shift in links:
        left, right = owners[a], owners[b]
        offset = components[left][a] + shift - components[right][b]
        if left == right:
            if offset:
                conflicts.add(a)
            continue
        for clip, coordinate in components.pop(right).items():
            owners[clip] = left
            components[left][clip] = coordinate + offset
    flags = {owners[clip] for clip in conflicts}
    result = {}
    for owner, offsets in components.items():
        root = min(offsets)
        for clip, coordinate in offsets.items():
            result[clip] = (root, coordinate - offsets[root], owner in flags)
    return result, links, unclear


def locate(metadata, positions):
    native = []
    for clip, (rec, line, start, clocks, complete) in metadata.items():
        root, translation, _ = positions[clip]
        for ordinal, clock in enumerate(clocks, 1):
            frame = 60000 + round(FS * (clock - start))
            native.append(([clip, line, ordinal, root, rec], frame, clock * FS,
                           frame + translation, complete))
    groups = []
    for _, tracks in groupby(sorted(native, key=lambda mark: (mark[0][3], mark[3])),
                            key=lambda mark: mark[0][3]):
        previous = -float("inf")
        for mark in tracks:
            if mark[3] > previous + 240:
                groups.append([])
            groups[-1].append(mark)
            previous = mark[3]
    return [sorted(group, key=lambda mark: mark[0][1:3]) for group in groups]


def transform(x, forward):
    if forward:
        return sosfilt(FILTER, sosfilt(FILTER, x, axis=0), axis=0)
    pad = 3 * (2 * len(FILTER) + 1)
    extended = np.vstack((2 * x[0] - x[pad:0:-1], x,
                          2 * x[-1] - x[-2:-pad - 2:-1]))
    steady = sosfilt_zi(FILTER)[:, :, None]
    y, _ = sosfilt(FILTER, extended, axis=0, zi=steady * extended[0])
    z, _ = sosfilt(FILTER, y[::-1], axis=0, zi=steady * y[-1])
    return z[::-1][pad:-pad]


def scale(x):
    return np.linalg.norm(x) / np.sqrt(x.size)


def measure(reference, alternatives, gates):
    row = {}
    for mode, forward in (("zero", False), ("forward", True)):
        threshold = 8 * scale(transform(reference[:1800], forward)[720:1440])
        if threshold == 0:
            return None
        values = {}
        for label, data in alternatives.items():
            y = transform(data, forward)
            flags = (np.sum(np.lib.stride_tricks.sliding_window_view(y ** 2, 8, axis=0),
                            axis=(1, 2)) / 16) >= threshold ** 2
            starts = np.flatnonzero(flags & ~np.r_[False, flags[:-1]]) + 7 - MIDDLE
            values[label] = [[int(t) for t in starts if low <= t <= high] for low, high in gates]
        row[mode] = values
    return row


def native_audio(read, close, shift):
    data = read(shift - 2400, shift + 2400)
    if data is None or close(shift, 240):
        return None
    cut = np.vstack((data[:2371], np.tile(data[2370], (2429, 1))))
    arms = measure(data, {"full": data, "cut": cut}, ((-90, -36), (-30, 240)))
    if arms is not None:
        return {mode: [value["full"][0], value["cut"][0], value["full"][1]]
                for mode, value in arms.items()}
    return None


def injection_audio(read, close):
    background = read(-6000, -1200)
    donor = read(-1680, 240)
    if (background is None or donor is None or close(-3600, 2400) or close(0, 1440)):
        return None
    centered = donor - np.median(donor[:720], axis=0)
    scores = np.sum(centered[1560:1801] ** 2, axis=1)
    index = int(np.argmax(scores)) + 1560
    donor_floor = scale(centered[:720])
    if donor_floor == 0 or np.sqrt(scores.max() / 2) < 10 * donor_floor:
        return None
    taper = np.r_[np.sin(np.pi * np.arange(12) / 22) ** 2, np.ones(156),
                  np.sin(np.pi * np.arange(11, -1, -1) / 22) ** 2]
    click = centered[index - 90:index + 90] * taper[:, None]
    echoes = np.pad(click, ((0, 96), (0, 0))) + np.pad(click / 2, ((36, 60), (0, 0)))
    echoes += np.pad(click / 4, ((96, 0), (0, 0)))
    base = background[720:1440]
    background_level = scale(base - base.mean(axis=0))
    if background_level == 0:
        return None
    arms = {"untouched": background}
    for label, wavelet in (("direct", click), ("echo", echoes)):
        high = np.sqrt(np.max(np.sum(wavelet ** 2, axis=1)) / 2)
        if high == 0:
            return None
        for db in (20, 30):
            mixed = background + np.pad(wavelet / high * background_level * 10 ** (db / 20),
                                       ((2400, 2400 - len(wavelet)), (0, 0)))
            if np.max(np.abs(mixed)) >= 32735:
                return None
            arms[f"{label}{db}"] = mixed
    return measure(background, arms, ((-60, -6), (0, 240)))


def recount(waves, metadata, joined, unclear):
    clusters = locate(metadata, joined)
    marks = [(key, mark) for key, group in enumerate(clusters) for mark in group]
    by_root, by_rec = defaultdict(list), defaultdict(list)
    for key, mark in marks:
        by_root[mark[0][3]].append((key, mark[3]))
        by_rec[mark[0][4]].append((mark[0][3], mark[2]))
    injected, natural = {}, {str(shift): [] for shift in (0, -30, 30)}
    for key, group in enumerate(clusters):
        found = set()
        for locator, frame, clock, coordinate, complete in group:
            if not complete:
                continue
            clip, line, ordinal, root, rec = locator

            def read(low, high):
                left, right = frame + low, frame + high
                if (left < 0 or right > len(waves[clip]) or joined[clip][2]
                        or any(max(left, a) < min(right, b) for a, b in unclear[clip])):
                    return None
                block = waves[clip][left:right].astype(float)
                return block if np.max(np.abs(block)) < 32735 else None

            def close(offset, radius):
                return (any(k != key and abs(x - coordinate - offset) <= radius
                            for k, x in by_root[root])
                        or any(r != root and abs(t - clock - offset) <= radius
                               for r, t in by_rec[rec]))

            for shift in natural:
                if shift not in found:
                    outcome = native_audio(read, close, int(shift))
                    if outcome is not None:
                        natural[shift].append([locator, outcome])
                        found.add(shift)
            earlier = root not in injected or injected[root][0][1:3] > [line, ordinal]
            if "injected" not in found and earlier:
                outcome = injection_audio(read, close)
                if outcome is not None:
                    injected[root] = [locator, outcome]
                    found.add("injected")
    result = sorted(injected.values(), key=lambda row: row[0][1:3])
    return result, natural, len(marks), len(clusters)


def aggregate(injected, native, metadata, joined):
    recs = defaultdict(list)
    for locator, scores in injected:
        recs[locator[-1]].append((locator, scores))
    panel = {rec: rows for rec, rows in recs.items() if len(rows) >= 5}
    root_recs = defaultdict(set)
    for clip, (root, _, _) in joined.items():
        root_recs[root].add(metadata[clip][0])
    def creations(rows):
        return mean(bool(score["zero"]["echo30"][0]) and not score["zero"]["untouched"][0]
                    for _, score in rows)
    rates = {rec: creations(rows) for rec, rows in panel.items()}
    omissions = {}
    for omitted in panel:
        for mode in ("rec", "linked"):
            kept = [[item for item in rows if mode == "rec" or omitted not in root_recs[item[0][3]]]
                    for rec, rows in panel.items() if rec != omitted]
            values = [creations(rows) for rows in kept if rows]
            omissions[f"{omitted}:{mode}"] = mean(values) if values else None
    cases = [score for rows in panel.values() for _, score in rows]
    native_counts = {}
    for shift, rows in native.items():
        native_counts[shift] = {"n": len(rows), "counts": {}}
        for mode in ("zero", "forward"):
            full, cut, near = (np.asarray([bool(case[mode][i]) for _, case in rows]) for i in range(3))
            totals = [np.count_nonzero(values) for values in (full, cut, near, full & ~cut, cut & ~full)]
            native_counts[shift]["counts"][mode] = dict(zip(
                ("full", "cut", "recovered", "created", "lost"), map(int, totals), strict=True))
    injected_counts = {}
    for mode in ("zero", "forward"):
        injected_counts[mode] = {}
        untouched = {i for i, score in enumerate(cases) if score[mode]["untouched"][0]}
        for arm in ("untouched", "direct20", "direct30", "echo20", "echo30"):
            early = {i for i, score in enumerate(cases) if score[mode][arm][0]}
            if mode == "forward" and early != untouched:
                raise RuntimeError("Forward decision changed before the injected waveform")
            injected_counts[mode][arm] = {
                "early": len(early), "created": len(early - untouched),
                "suppressed": len(untouched - early),
                "recovered": sum(bool(score[mode][arm][1]) for score in cases),
            }
    return {"rec_rates": rates, "omissions": omissions, "injected": injected_counts,
            "native": native_counts, "injected_sites_supported": len(cases)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s07", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.ledger is not None and args.cases is not None:
        parser.error("Specify the private case ledger once")
    path = args.cases or args.ledger
    waves, metadata = read_inputs(args.s07, args.s19a)
    joined, links, unclear = join(waves, metadata)
    injected, native, marks, unique = recount(waves, metadata, joined, unclear)
    counts = aggregate(injected, native, metadata, joined)
    if path:
        expected = json.loads(path.read_text(encoding="utf-8"))
        for field, observed in (("links", links), ("injected", injected), ("native", native)):
            if observed != expected[field]:
                raise ValueError(f"Independent {field} disagree with the scorer")
        for field, observed in counts.items():
            if observed != expected["aggregate"][field]:
                raise ValueError(f"Independent {field} totals disagree with the scorer")
        source_counts = expected["aggregate"]["sources"]
        if (marks, unique) != (source_counts["marks"], source_counts["unique_marks"]):
            raise ValueError("Independent mark inventory disagrees with the scorer")
    print(f"Verified {len(links)} joins, {marks} marks ({unique} unique), {len(injected)} injections, "
          f"{len(native['0'])} unshifted native marks")
    print(json.dumps(counts, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
