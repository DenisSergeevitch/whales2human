"""Measure independently verified timing and stereo spatial cues in March 2 DSWP clips."""

import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, sosfiltfilt

PAIRS = ((69, 70), (71, 72), (74, 73), (76, 75), (78, 77), (80, 79), (82, 81))


def load_rows(path):
    with path.open() as handle:
        return dict(enumerate(csv.DictReader(handle), start=2))


def expected_offsets(row):
    return np.cumsum(
        [0] + [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
    )


def filter_audio(data, fs, band):
    poles = butter(3, band, fs=fs, btype="bandpass", output="sos")
    return sosfiltfilt(poles, data.astype(float), axis=0)


def exact_overlap(first, second):
    raw = second.tobytes()
    for begin in range(0, len(first) - 512, 4096):
        match = raw.find(first[begin : begin + 512].tobytes())
        if match < 0 or match % 4:
            continue
        shift = match // 4 - begin
        a = max(0, -shift)
        b = max(0, shift)
        length = min(len(first) - a, len(second) - b)
        if length > 24000 and np.array_equal(
            first[a : a + length], second[b : b + length]
        ):
            return shift, length
    raise ValueError("No unique byte-exact overlap spanning at least 200 ms")


def mark_peaks(data, fs, offsets, search_ms=1):
    predicted = np.rint((0.5 + offsets) * fs).astype(int)
    radius = round(fs * search_ms / 1000)
    return np.array(
        [
            [
                start
                - radius
                + np.argmax(np.abs(data[start - radius : start + radius + 1, c]))
                for c in range(data.shape[1])
            ]
            for start in predicted
        ]
    )


def pulse_correlation(data, frame, fs, span_ms=1.1, maximum_lag_ms=0.6):
    half = round(fs * span_ms / 2000)
    lag = round(fs * maximum_lag_ms / 1000)
    first = data[frame - half : frame + half + 1, 0].copy()
    second = data[frame - half - lag : frame + half + lag + 1, 1]
    first -= first.mean()
    shifted = np.lib.stride_tricks.sliding_window_view(second, len(first))
    shifted = shifted - shifted.mean(axis=1, keepdims=True)
    corr = (shifted @ first) / (np.linalg.norm(shifted, axis=1) * np.linalg.norm(first))
    best = int(np.nanargmax(np.abs(corr)))
    return (best - lag) * 1000 / fs, float(corr[best])


def waveform_similarity(first, second):
    # Remove the level and polarity information and compare shape after a small slide.
    trim = 18
    core = first[trim:-trim] - np.mean(first[trim:-trim])
    shifted = np.lib.stride_tricks.sliding_window_view(second, len(core))
    shifted = shifted - shifted.mean(axis=1, keepdims=True)
    scores = (shifted @ core) / (np.linalg.norm(shifted, axis=1) * np.linalg.norm(core))
    return np.max(np.abs(scores))


def compare_shapes(pulses, band):
    print(
        f"Normalized waveform shape classification, {band}, hold out both codas of each pair"
    )
    for pair in range(7):
        choices = {}
        for role in ("weak", "focal"):
            choices[role] = np.asarray([[0, 0] for _ in range(2)])
        for test_pair, task_role, channel, slice_ in pulses:
            if pair != test_pair:
                continue
            score = {}
            for label in ("weak", "focal"):
                likeness = [
                    waveform_similarity(slice_, control)
                    for other, role, ch, control in pulses
                    if other != pair and role == label and ch == channel
                ]
                score[label] = float(np.median(likeness))
            choices[task_role][channel, 0] += (
                score[task_role] > score["focal" if task_role == "weak" else "weak"]
            )
            choices[task_role][channel, 1] += 1
        print(" ", PAIRS[pair], choices["weak"].tolist(), choices["focal"].tolist())


def candidate_peaks(data, fs, first, end, threshold=200):
    """List substantial impulses separately for each channel."""
    output = []
    for i, track in enumerate(np.abs(data).T):
        observed, _ = find_peaks(track, height=threshold, distance=round(fs * 0.004))
        extras = []
        for frame in observed:
            if not first < frame < end:
                continue
            extras.append((int(frame), round(track[frame])))
        output.append(extras)
    return output


def summarize(args):
    legacy = load_rows(args.source)
    pulses = {(3000, 8000): [], (7000, 18000): []}
    unmarked_69 = {band: [] for band in pulses}
    previous_end = None
    for k, (weak, strong) in enumerate(PAIRS):
        weak_name, strong_name = f"{1278 + k}.wav", f"{1266 + k}.wav"
        fs, weak_wav = wavfile.read(args.audio / weak_name)
        fs_strong, strong_wav = wavfile.read(args.audio / strong_name)
        assert fs == fs_strong == 120000
        assert weak_wav.shape[1] == strong_wav.shape[1] == 2
        shift, overlap = exact_overlap(weak_wav, strong_wav)
        row_w, row_s = legacy[weak], legacy[strong]
        csv_delta = (float(row_s["TsTo"]) - float(row_w["TsTo"])) * 1000
        assert abs(csv_delta * fs / 1000 + shift) < 1.01
        filtered = [filter_audio(d, fs, (2500, 18000)) for d in (weak_wav, strong_wav)]
        marks = [
            mark_peaks(f, fs, expected_offsets(row))
            for f, row in zip(filtered, (row_w, row_s))
        ]
        weak_start = float(row_w["TsTo"]) - 0.5
        window_start = weak_start + min(0, -shift / fs)
        window_end = weak_start + max(len(weak_wav), len(strong_wav) - shift) / fs
        delta = (marks[1][0] - shift - marks[0][0]) * 1000 / fs
        print(
            f"{weak}/{strong} {weak_name}/{strong_name} offset {shift} exact overlap {overlap / fs:.6f} s"
        )
        print(
            f"  crop union {window_start:.6f}–{window_end:.6f} s; "
            f"unobserved before window {window_start - previous_end:.6f} s"
            if previous_end is not None
            else f"  crop union {window_start:.6f}–{window_end:.6f} s"
        )
        previous_end = window_end
        print(
            f"  tag strong start minus weak: csv {csv_delta:+.3f} ms; crop centers {-shift * 1000 / fs:+.3f}; "
            f"argmax ch1/ch2 {delta[0]:+.3f}/{delta[1]:+.3f} ms"
        )
        earliest = 0 if csv_delta > 0 else 1
        prior_candidates = candidate_peaks(filtered[earliest], fs, 0, round(0.499 * fs))
        print(
            "  >200 peaks before earliest coda by channel (ms, amplitude):",
            [
                [(round(frame * 1000 / fs, 3), v) for frame, v in c]
                for c in prior_candidates
            ],
        )
        for row_number, wav, raw_filtered, marks_in_crop in zip(
            (weak, strong), (weak_wav, strong_wav), filtered, marks
        ):
            mask_filter = filter_audio(wav, fs, (7000, 18000))
            times_ms = marks_in_crop * 1000 / fs
            expected = (500 + expected_offsets(legacy[row_number]) * 1000)[:, None]
            print(
                f"  row {row_number}: marked offsets vs audio peaks, ms\n",
                (times_ms - expected).round(3),
            )
            for i, centers in enumerate(marks_in_crop):
                lag, rho = pulse_correlation(mask_filter, centers[0], fs)
                amplitudes = np.abs(raw_filtered[centers, np.arange(2)])
                print(
                    f"    click {i + 1} stereo lag {lag:+.3f} ms r {rho:+.3f} "
                    f"absolute peaks {amplitudes[0]:.1f}/{amplitudes[1]:.1f}"
                )
            for band, records in pulses.items():
                shaped = filter_audio(wav, fs, band)
                for click, centers in enumerate(marks_in_crop, start=1):
                    if row_number == 69 and click in (4, 6):
                        for channel, peak in enumerate(centers):
                            unmarked_69[band].append(
                                (click, channel, shaped[peak - 66 : peak + 67, channel])
                            )
                        continue
                    role = "weak" if row_number == weak else "focal"
                    for channel, peak in enumerate(centers):
                        records.append(
                            (k, role, channel, shaped[peak - 66 : peak + 67, channel])
                        )

        # Same-clock alternate descriptions of the 69/70 train are easiest to see separately.
        if k == 0:
            print(
                "  Row 69/70 shared direct pulses and unmarked candidates, all on weak crop clock:"
            )
            for i, (w, s) in enumerate(zip(marks[0].T, marks[1].T), 1):
                shifted = s - shift
                shared = [
                    (a + 1, b + 1)
                    for (a, x) in enumerate(w)
                    for (b, y) in enumerate(shifted)
                    if x == y
                ]
                assert shared == [(4, 2), (6, 5)]
                keep = np.delete(w, [a - 1 for a, _ in shared])
                combined = np.concatenate([keep, shifted])
                print(
                    "    ch",
                    i,
                    "shared click numbers",
                    shared,
                    "remaining 69 ICIs",
                    (np.diff(keep) * 1000 / fs).round(3).tolist(),
                )
                candidates = candidate_peaks(filtered[0], fs, 0, len(weak_wav))[i - 1]
                outside = [
                    (n, amplitude)
                    for n, amplitude in candidates
                    if min(abs(combined - n)) > round(0.001 * fs)
                ]
                print(
                    "    >200 outside marks (ms, relative amplitude):",
                    [
                        (
                            round(n * 1000 / fs, 3),
                            v,
                            round(min(abs(combined - n)) * 1000 / fs, 3),
                        )
                        for n, v in outside
                    ],
                )

    for band, values in pulses.items():
        compare_shapes(values, band)
        for click, channel, shape in unmarked_69[band]:
            medians = {
                role: float(
                    np.median(
                        [
                            waveform_similarity(shape, peer)
                            for pair, other_role, other_channel, peer in values
                            if pair != 0
                            and other_role == role
                            and other_channel == channel
                        ]
                    )
                )
                for role in ("weak", "focal")
            }
            print("  Test disputed row 69 click", click, "ch", channel + 1, medians)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    summarize(parser.parse_args())


if __name__ == "__main__":
    main()
