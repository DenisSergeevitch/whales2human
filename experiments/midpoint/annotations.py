"""External species-mark audit on a non-scored section of the December 19 recording."""

import csv
from collections import Counter

import numpy as np
import predict
import soundfile as sf
import tetra
from scipy import signal
from signals import verify

RAW = "2023-12-19--21-55-13--01-42-19_1310_B.f32"
OFF = 1514030
LABELS = {
    "no": "67000bc738d9f5aaca9af4c4c416e5f6c5871a6a575a1d943eec88d063b0d4c6",
    "with": "921593256cc92ba54c6a671fea96d8eaab8b28bbabf9d8ce120eb64730bba02d",
}


def alignment(raw, wav):
    y = np.memmap(raw, mode="r", dtype="<f4").reshape(4, -1)[0]
    verify(wav, "735139313be8d5ed7e4fd31f14d2f33a83c62b9cbf47cd2d37e122021444ea2e")
    band = signal.firwin(65, [3500, 19000], pass_zero=False, fs=tetra.RATE)
    with sf.SoundFile(wav) as f:
        if (f.samplerate, f.channels, f.frames) != (100000, 4, 27090629):
            raise ValueError("Different annotated clip")
        for t in (1, 10, 53, 81, 150, 210, 263):
            i = t * tetra.RATE
            f.seek(i)
            x = np.convolve(f.read(tetra.RATE)[:, 1], band, mode="valid")
            v = np.convolve(y[i : i + 3000000].astype(float), band, mode="valid")
            corr = signal.correlate(v, x, method="fft", mode="valid")
            u = np.r_[0.0, np.cumsum(v * v)]
            corr /= np.sqrt((u[len(x) :] - u[: -len(x)]) * (x @ x))
            k = abs(corr).argmax()
            print("alignment", t, k, f"{corr[k]:.6f}")
            if k != OFF or corr[k] < 0.8:
                raise ValueError("Unconfirmed clock")


def compare(times, areas, boxes, pad):
    """Count each detector time once per species, and each box once per event class."""
    counts = np.zeros(100, dtype=int)
    touched = crowded = total = used = 0
    common = np.zeros(len(times), dtype=bool)
    for a, b in areas:
        idx = np.flatnonzero((times >= a) & (times <= b))
        t = times[idx]
        total += len(t)
        spans = [(left - pad, r + pad) for left, r in boxes if a <= (left + r) / 2 <= b]
        used += len(spans)
        if not spans:
            continue
        lo, hi = np.array(spans).T
        starts, ends = np.sort(lo), np.sort(hi)
        n = np.searchsorted(t, hi, "right") - np.searchsorted(t, lo)
        touched += np.count_nonzero(n)
        crowded += np.sum(n > 1)
        for k in range(100):
            u = a + (t - a + (b - a) * k / 100) % (b - a) if k else t
            cover = np.searchsorted(starts, u, "right") - np.searchsorted(ends, u)
            counts[k] += np.count_nonzero(cover)
            if k == 0:
                common[idx] = cover > 0
    return common, (total, counts[0], touched, used, crowded, round(counts[1:].mean(), 3))


def run(root):
    folder = root / "labels"
    raw = root / "S09" / RAW
    verify(raw, "00ce7afbeb429733bd4890ae86c933df6662eea06bcdac93d15c0e61c02756a5")
    alignment(raw, folder / "check.wav")
    for side in (0.5, 0.4):
        rec = tetra.read(raw, "2023-12-19", "validation", side)
        stable = predict.histories(rec, predict.BUOY, Counter(), 1e-10)
        groups = {
            "local": rec.marks,
            "supported": [m for m in rec.marks if m.corroboration is not None],
            "stable": [h.end for h in stable],
        }
        for task, sha in LABELS.items():
            path = folder / f"annotated_{task}_orca_clicks.csv"
            verify(path, sha)
            with path.open() as f:
                rows = [(r["species"], float(r["onset"]), float(r["offset"])) for r in csv.DictReader(f)]
            areas = [(a, b) for s, a, b in rows if s == "Annotated Area"]
            if task == "no":
                areas = [max(areas, key=lambda x: x[1] - x[0])]
            print("scale task type pad_ms species marks hits boxes_hit boxes multi_peak_boxes shifted_hits")
            for label, marks in groups.items():
                times = np.array([(m.locator - OFF) / tetra.RATE for m in marks])
                for ms in (0, 2, 5):
                    flags = []
                    for species in ("sperm whale", "orca click"):
                        boxes = [(a, b) for s, a, b in rows if s == species]
                        if boxes:
                            mask, out = compare(times, areas, boxes, ms / 1000)
                            flags.append(mask)
                            print(side, task, label, ms, species, *out)
                    if len(flags) == 2:
                        print("  both labels", np.sum(flags[0] & flags[1]))
