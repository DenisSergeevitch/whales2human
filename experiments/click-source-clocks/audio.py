"""Cross-fit the two May mono recordings per tag. No caller inference."""

import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy import signal

PINS = Path(__file__).resolve().parents[1] / "sensor-shape.sha256"


def read(base, clip):
    stem = f"sw140{clip[0]}_Coda_{clip[1:]}"
    for ext in (".flac", ".xls"):
        path = base / (stem + ext)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if f"{digest}  {path.name}" not in PINS.read_text().splitlines():
            raise ValueError(f"{path.name} hash")
    info = sf.info(str(base / (stem + ".flac")))
    if (info.channels, info.samplerate, info.subtype) != (1, 60000, "PCM_16"):
        raise ValueError(clip)
    sheet = xlrd.open_workbook(str(base / (stem + ".xls"))).sheet_by_index(0)
    rows = {}
    for i in range(1, sheet.nrows):
        size, *fields = sheet.row_values(i)
        if size == "":
            continue
        t = np.array([float(v) for v in fields[3:] if v != ""])
        if (
            len(t) != size
            or not np.all(np.diff(t) > 0)
            or not np.all((0 <= t) & (t < info.duration))
        ):
            raise ValueError((clip, i + 1, size, t))
        rows[i + 1] = t
    x, fs = sf.read(str(base / (stem + ".flac")))
    band = signal.butter(4, (2000, 24000), btype="bandpass", fs=fs, output="sos")
    y = signal.sosfiltfilt(band, x)
    power = np.mean(np.square(y[: len(y) // 60 * 60].reshape(-1, 60)), axis=1)
    level = np.sqrt(power)
    noise = [np.median(level[i : i + 1000]) for i in range(0, len(level), 1000)]
    peaks = signal.find_peaks(level, height=5 * np.repeat(noise, 1000)[: len(level)], distance=10)[
        0
    ]
    distance = np.min(
        abs((peaks[:, None] + 0.5) - np.concatenate(list(rows.values())) * 1000), axis=1
    )
    selected = {ms: peaks[distance > ms + 1e-6] for ms in (100, 500)}
    print(
        clip,
        len(x),
        len(rows),
        sum(map(len, rows.values())),
        len(peaks),
        *(len(v) for v in selected.values()),
    )
    return rows, len(level), len(x) / 120.0, selected


def references(a, b, mid):
    candidates = []
    for i, x in a.items():
        for j, y in b.items():
            if (
                len(x) == len(y) >= 4
                and np.max(abs(np.diff(y - x))) <= 0.005 + 1e-9
                and np.ptp(y - x) <= 0.010 + 1e-9
            ):
                candidates.append((i, j, int(x[0] * 1000 >= mid), np.median(y - x) * 1000))
    left, right = Counter(t[0] for t in candidates), Counter(t[1] for t in candidates)
    return [t for t in candidates if left[t[0]] == right[t[1]] == 1]


def lag(a, b, n, m):
    bins = signal.correlate(
        np.bincount(b, minlength=m).astype(float),
        np.bincount(a, minlength=n).astype(float),
        method="fft",
    )
    bins = np.rint(bins).astype(int)
    scores = np.convolve(bins, np.ones(9, dtype=int), mode="same")
    peak = int(scores.argmax())
    other = np.percentile(scores[abs(np.arange(len(scores)) - peak) > 5000], 99.9)
    at = peak - n + 1
    near = sorted(
        int(v - u)
        for u in a
        for v in b[np.searchsorted(b, u + at - 4) : np.searchsorted(b, u + at + 5)]
    )
    if len(near) != scores[peak]:
        raise ArithmeticError("coincidence counts disagree")
    fit = float(np.median(near)) if len(near) >= max(20, 3 * other) else None
    return fit, f"{at}/{len(near)}/{other:.2f}"


def assess(a, b, mask, reverse):
    ar, n, mid, pa = a
    br, m, _, pb = b
    p, q = pa[mask], pb[mask]
    if reverse:
        q = m - 1 - q[::-1]
    fits = []
    for half in (p[p + 0.5 < mid - 1000], p[p + 0.5 > mid + 1000]):
        estimate, detail = lag(half, q, n, m)
        print(detail, estimate, end=" | ")
        fits.append(estimate)
    both = None not in fits
    print("consistent", int(both and abs(fits[0] - fits[1]) <= 10 + 1e-6))
    if reverse:
        return
    targets = references(ar, br, mid)
    for h in (0, 1):
        chosen = [v for v in targets if v[2] == h]
        t = fits[1 - h]
        err = [] if t is None else [(abs(d - t), i, j) for i, j, _, d in chosen]
        print(
            "  target",
            h,
            "n",
            len(chosen),
            "abstain",
            len(chosen) - len(err),
            "within 5/10ms",
            *(sum(v[0] <= cut + 1e-6 for v in err) for cut in (5, 10)),
            end="",
        )
        if err:
            z, i, j = max(err)
            print(f" median/max_ms {np.median([v[0] for v in err]):.3f}/{z:.3f} worst_rows {i}/{j}")
        else:
            print()
    if both and mask == 100:
        print(
            "  outside",
            sum(d < min(fits) - 10 - 1e-6 or d > max(fits) + 10 + 1e-6 for _, _, _, d in targets),
            "/",
            len(targets),
        )


def main(root):
    print("clip samples rows positions peaks remaining100 remaining500")
    data = {c: read(root, c) for c in ("a15", "a16", "b19", "b21")}
    print("A B mask reverse | peak_ms/count/far99.9 lag_ms (first half then second)")
    for i, j in (("a15", "b19"), ("a16", "b21"), ("a15", "b21"), ("a16", "b19")):
        for mask, rev in ((100, False), (500, False), (100, True)):
            print(i, j, mask, int(rev), end=" | ")
            assess(data[i], data[j], mask, rev)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
