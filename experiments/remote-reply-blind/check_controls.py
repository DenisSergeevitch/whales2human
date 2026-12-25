"""Replay the fixed control roster with python -I experiments/remote-reply-blind/check_controls.py DATA.

The table fixes the sample of 48 controls. All judgments are recomputed from the
original audio and first worksheet. Row numbers start at 1. An interior is correct
only if the predecessor is recovered to within 5 ms. No measurement cache needed.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

# Target ID and first sample, in the order used by the paired timing replay.
TARGETS = {"CETI23-222": (5, 26670553), "CETI23-223": (7, 1242489)}
FS = 96000
MS = FS // 1000
CENTER = 3100 * MS
WINDOW = 3200 * MS
PRE, POST = 144, 624
TOL = 38
SOS = signal.butter(4, (3000, 18000), btype="band", fs=FS, output="sos")


def peak(x, offset=0):
    at = CENTER + offset
    lo = at - 3 * MS
    return int(lo + np.argmax(np.abs(x[lo : at + 3 * MS + 1])))


def packets(f, clicks):
    # Each click is placed independently at sample CENTER. No absolute origin in output.
    assert len(clicks) == 5 and clicks[0] >= CENTER and clicks[-1] + WINDOW - CENTER <= len(f)
    parts = []
    for t in clicks:
        f.seek(t - CENTER)
        parts.append(signal.sosfiltfilt(SOS, f.read(WINDOW)))
    return np.stack(parts)


def evidence(x, p):
    # Align the energy measurement delimited by -0.25 and +0.25 ms.
    near = np.mean(x[p - 24 : p + 24] ** 2)
    bg = np.concatenate((x[p - 30 * MS : p - 10 * MS], x[p + 10 * MS : p + 30 * MS])).reshape(-1, 48)
    return float(10 * np.log10((near + 1e-24) / (np.median(np.mean(bg * bg, axis=1)) + 1e-24)))


def match(x, template):
    centered = template - np.mean(template)
    n = len(template)

    def sums(y):
        c = np.cumsum(np.r_[0.0, y])
        return c[n:] - c[:-n]

    power = np.maximum(0.0, sums(x * x) - sums(x) ** 2 / n)
    corr = signal.correlate(x, centered, mode="valid", method="fft")
    return np.abs(corr) / np.sqrt(np.maximum(1e-26, power * (centered @ centered)))


def similarity(x, waveform):
    # Offsets 0..3000 ms before the recentered peak, up to ±0.4 ms.
    lo = x[1] - 3 * FS - PRE - TOL
    hi = x[1] + POST + TOL
    a = match(x[0][lo:hi], waveform)
    return ndimage.maximum_filter1d(a, 2 * TOL + 1)[TOL:-TOL][::-1]


def classify(y):
    pp = [peak(x) for x in y]
    snr = [evidence(x, p) for x, p in zip(y, pp)]
    valid = np.array(snr) >= 10
    templates = [x[p - PRE : p + POST] for x, p in zip(y, pp)]
    pair = np.array(
        [[match(x[p - PRE - TOL : p + POST + TOL], t).max() for x, p in zip(y, pp)] for t in templates]
    )
    graph = (pair >= 0.50) & valid[None, :] & valid[:, None]
    support = max((int(row.sum()) for row in graph if row[0]), default=0)
    # The same preceding peak must resemble at least three separate templates.
    start = 15 * MS
    before = np.stack([similarity((y[0], pp[0]), t)[start : 450 * MS + 1] for t in templates])
    early = np.stack([similarity((x, p), t)[start:] for x, p, t in zip(y, pp, templates)])
    prior = ((before >= 0.50) & valid[:, None]).sum(axis=0)
    # Only this level condition differs between the two rules.
    median = np.median([abs(x[p]) for x, p in zip(y, pp)])
    peaks = ndimage.maximum_filter1d(abs(y[0]), 2 * MS + 1)
    amp = peaks[pp[0] - np.arange(start, 450 * MS + 1)]
    ratio = 10 ** (6 / 20)
    guarded = prior * ((amp >= median / ratio) & (amp <= median * ratio))
    replica = ((early >= 0.50) & valid[:, None]).sum(axis=0) * (early[0] >= 0.50) * int(valid[0])

    def decision(votes):
        if support < 4:
            return "unresolved", None
        if replica.max() >= 4:
            return "echo", None
        if votes.max() < 3:
            return "separate", None
        return "continuation", (start + int(np.argmax(votes))) / MS

    shifted = [sum(evidence(x, peak(x, d * MS)) >= 10 for x in y) for d in (-25, 25)]
    calls = {"original": decision(prior), "level_checked": decision(guarded)}
    return calls, support, shifted


def grade(decision, hidden):
    label, lag = decision
    if hidden is not None and label == "continuation" and abs(lag - hidden) > 5:
        return "wrong position"
    return label


def samples(coda):
    return [round(t * FS) for t in coda["times"]]


def main(data):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import remote_shortage_posthoc as ph

    with Path(__file__).with_name("controls.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({(r["recording"], int(r["worksheet_row"])) for r in rows}) == 48
    pins = ph.rs.manifest("paired-opening.sha256")
    totals = Counter()
    targets = {}
    calibrated = True
    for name, (target, first) in TARGETS.items():
        # recording checks both digests and preserves one-based first-sheet row IDs.
        codas = ph.rs.recording(data, name, pins, 1)
        marked = {c["row"]: samples(c) for c in codas}
        candidates = ph.listener_like(data, {name: codas}, [name])
        (picks,) = [samples(c) for _, c, _, _ in candidates if samples(c)[0] == first]
        assert picks not in marked.values()
        scores = Counter()
        counts = Counter()
        offsets = Counter()
        with sf.SoundFile(data / "Remote" / (name + ".WAV")) as f:
            assert (f.channels, f.samplerate, f.subtype) == (1, FS, "PCM_16")
            targets[target] = classify(packets(f, picks))
            for row in rows:
                if row["recording"] != name:
                    continue
                ix = int(row["worksheet_row"])
                times = marked[ix]
                assert len(times) >= 5 and min(np.diff(times)) > 0
                hidden = (times[1] - times[0]) / MS if len(times) > 5 else None
                role = "separate" if hidden is None else "continuation"
                assert row["class"] == role, (name, ix, role)
                if hidden is not None:
                    assert 15 <= hidden <= 450
                    times = times[1:6]
                calls, _, shifted = classify(packets(f, times))
                counts[role] += 1
                for i, hits in enumerate(shifted):
                    offsets[i] += hits >= 4
                for field, decision in calls.items():
                    found = grade(decision, hidden)
                    assert found == row[field], (name, ix, field, found, row[field])
                    scores[role, field] += int(found == role)
                    totals[field] += int(found == role)
        assert counts == {"separate": 12, "continuation": 12}
        for role in ("separate", "continuation"):
            print(name, role, *(f"{field} {scores[role,field]}/12" for field in totals))
            calibrated &= scores[role, "level_checked"] >= 9
        print(name, "shifted controls with at least four peaks (-25, +25 ms)", offsets[0], offsets[1])
    calibrated &= totals["level_checked"] > totals["original"]
    print("Verified all 48 controls and 96 outcomes", dict(totals), "calibrated", calibrated)
    for target, (calls, support, shifted) in targets.items():
        label, lag = calls["level_checked"]
        ok = calibrated and max(shifted) < 4 and label in ("separate", "continuation")
        print(
            "ID",
            target,
            "coherent",
            support,
            "shifted",
            shifted,
            "raw calls (label, lag ms)",
            calls,
            "decision",
            label if ok else "unresolved",
        )


if __name__ == "__main__":
    if not __debug__ or not sys.flags.isolated:
        raise SystemExit("Use Python -I without -O")
    main(Path(sys.argv[1]))
