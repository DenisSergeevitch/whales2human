"""T02. Recount from sheets, cross-check with FFmpeg, probe unassigned peaks."""

import argparse
from collections import Counter
from dataclasses import replace
from decimal import Decimal
import itertools
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_snr import EARLIER, F, align, calc, read, same  # noqa: E402


def recount(paths, pairs):
    """Match successive changes in B minus A time from a second sheet parse."""
    rows = {}
    for flac in paths.values():
        path = flac.with_suffix(".xls")
        key = path.name[5] + path.stem.split("_")[-1]
        sheet = xlrd.open_workbook(path).sheet_by_index(0)
        for k in range(1, sheet.nrows):
            rr = sheet.row_values(k)
            ts = [round(Decimal(str(x)) * 60000) for x in rr[4:] if isinstance(x, float)]
            assert len(ts) == rr[0]
            rows[key + "." + str(k + 1)] = (rr[1], ts)
    assert len(rows) == 675
    edges = []
    for a, b in itertools.product(
        [k for k in rows if k.startswith("a")], [k for k in rows if k.startswith("b")]
    ):
        x, y = rows[a][1], rows[b][1]
        if len(x) != len(y) or len(x) < 4:
            continue
        d = [k - j for j, k in zip(x, y)]
        if max(abs(i - j) for i, j in itertools.pairwise(d)) <= 120:
            edges.append((a, b, d[0]))
    degrees = Counter(key for a, b, d in edges for key in [a, b])
    one = [e for e in edges if degrees[e[0]] == degrees[e[1]] == 1]
    result = set()
    for a, b, d in one:
        others = [
            dd
            for aa, bb, dd in one
            if aa != a
            and aa.split(".")[0] == a.split(".")[0]
            and bb.split(".")[0] == b.split(".")[0]
        ]
        if others and abs(d - median(others)) <= 900:
            result.add((a, b))
    assert result == {(x.key, y.key) for x, y in pairs}
    targets = [(a, b) for a, b in sorted(result) if rows[a][0] == rows[b][0] == 0]
    assert targets == [("a15.2", "b19.2"), ("a15.6", "b19.6")]
    for a, b in targets:
        for i in [a, b]:
            end = rows[i][1][-1]
            following = [
                (k, min(t))
                for k, (_, t) in rows.items()
                if k.split(".")[0] == i.split(".")[0] and 18000 <= min(t) - end <= 180000
            ]
            assert not following
    print(
        "Recount: edges, unique, aligned, no marked start in either window",
        len(edges),
        len(one),
        len(result),
        targets,
    )
    return targets


def pcm(path):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            str(path),
            "-c:a",
            "pcm_s16le",
            "-f",
            "s16le",
            "-",
        ]
    )
    return np.frombuffer(data, dtype="<i2").astype(float) / 32768.0


def spectrum(x, band):
    window = np.hanning(300)
    f = np.fft.rfftfreq(300, 1 / F)
    keep = (f >= band[0]) & (f <= band[1])
    ft = np.fft.rfft(window * x, axis=-1)
    return 2 * (np.abs(ft[..., keep]) ** 2).sum(axis=-1) / np.sum(window**2) / 300


def get_levels(x, marks, band):
    start = marks[0]
    floor = np.median(spectrum(x[start - 61200 : start - 1200].reshape(-1, 300), band))
    level = {}
    for ms in [0, -60, -30, 30, 60]:
        ix = np.array(marks)[:, None] + ms * 60 + np.arange(-150, 150)
        power = spectrum(x[ix], band)
        level[ms] = 10 * np.log10(power / floor)
    return level


def energy(y):
    sos = butter(3, [2500, 20000], btype="bandpass", fs=F, output="sos")
    return uniform_filter1d(sosfiltfilt(sos, y) ** 2, 12)


def detect(e, ref):
    return find_peaks(e, height=64 * ref, distance=720)[0]


def extract(x, m):
    left = m.start - 2 * F
    y = x[left : m.end + 4 * F]
    e = energy(y)
    p = detect(e, np.median(e[2 * F - 61200 : 2 * F - 1200])) + left
    nearest = [min(abs(p - t)) / 60 for t in m.clicks]
    later = p[(p - m.end >= 0.3 * F) & (p - m.end <= 3 * F)] - m.end
    print(
        m.key,
        "recovered at ±2ms",
        sum(d <= 2 for d in nearest),
        "of",
        len(nearest),
        "worst ms",
        round(max(nearest), 4),
        "later peaks",
        len(later),
    )
    return p[p < m.start - 600] - m.end, later


def mutual(a, b):
    if not len(a) or not len(b):
        return []
    dist = abs(a[:, None] - b[None, :])
    result = []
    for i, j in enumerate(np.argmin(dist, axis=1)):
        if dist[i, j] <= 600 and np.argmin(dist[:, j]) == i:
            result.append((round(float(a[i] / F), 5), round(float(b[j] / F), 5)))
    return result


def local_snr(raw, m):
    """Alternative 80 ms background before each mark."""
    start = m.start - 2 * F
    y = raw[start : m.end + 4 * F]
    x = sosfiltfilt(butter(4, [2800, 5700], btype="bandpass", fs=F, output="sos"), y)
    local = []
    for t in m.clicks:
        k = t - start
        # 80 ms split into 16 x 5 ms, ending 10 ms before the marked click.
        floor = np.median(np.mean(x[k - 5400 : k - 600].reshape(16, 300) ** 2, axis=1))
        p = np.mean(x[k - 150 : k + 150] ** 2)
        snr = 10 * np.log10(p / floor - 1)
        local.append(snr)
    return np.median(local)


def compare(paths, sizes, u, v):
    x, y = pcm(paths[u.rec]), pcm(paths[v.rec])
    assert len(x) == sizes[u.rec] and len(y) == sizes[v.rec]
    main, points = calc(u, v, paths)
    assert len(points) == 7 and all(a is not None and b is not None and a < b for a, b in points)
    assert all(m.start >= 2 * F and m.end + 4 * F <= sizes[m.rec] for m in (u, v))
    print(
        u.key,
        v.key,
        "B minus A (dB), primary and per-click background",
        round(main["B_minus_A"], 5),
        round(float(local_snr(y, v) - local_snr(x, u)), 4),
    )
    for band in [(2800, 5700), (2000, 12000)]:
        p = get_levels(x, u.clicks, band)
        q = get_levels(y, v.clicks, band)
        differences = {ms: round(float(np.median(q[ms]) - np.median(p[ms])), 4) for ms in p}
        print("Hann total-to-floor B minus A by shift (ms)", band, differences)
        if band[0] == 2800:
            assert abs(main["B_minus_A"] - differences[0]) < 0.2
    for where, (a, b) in zip(("before", "after"), zip(extract(x, u), extract(y, v))):
        both = mutual(a, b)
        print(
            where,
            "reciprocal peaks within 10 ms",
            len(both),
            both,
        )


def missing_marks(rows, paths, sizes, pairs):
    """Diagnostic only. A matching peak train cannot supply a missing role."""
    A, B = ([k for k in paths if k[0] == side] for side in "ab")
    old = align([r for r in rows if r.rec in EARLIER])[0]
    print(
        "Earlier file subset",
        len(old),
        "jointly nonfocal",
        [(x.key, y.key) for x, y in old if x.focal == y.focal == "0"],
    )
    for x, y in old:
        if (x, y) not in pairs:
            print(
                "Lost",
                x.key,
                y.key,
                "other B candidates",
                [z.key for z in rows if z.rec[0] == "b" and z != y and same(x, z)],
            )
    byfile = {k: [r for r in rows if r.rec == k] for k in paths}
    print("Number of file pair comparisons", len(A) * len(B))
    skipped_mark_pairs = []
    for a, b in itertools.product(A, B):
        local = byfile[a] + byfile[b]
        h, _, _ = align(local)
        if not h:
            continue
        print(
            "Within file pair",
            a,
            b,
            len(h),
            "external",
            [(x.key, y.key) for x, y in h if x.focal == y.focal == "0"],
        )
        offset = round(median(y.start - x.start for x, y in h))
        for x, y in itertools.product(*[byfile[k] for k in [a, b]]):
            if (
                x.focal + y.focal != "00"
                or abs(y.start - x.start - offset) > 0.015 * F
                or abs(len(x.clicks) - len(y.clicks)) != 1
            ):
                continue
            u, v = sorted([x, y], key=lambda s: len(s.clicks))
            if len(u.clicks) < 4:
                continue
            choices = [
                i + 1
                for i in range(1, len(v.clicks))
                if same(u, replace(v, clicks=v.clicks[:i] + v.clicks[i + 1 :]))
            ]
            if (
                choices
                and not any(same(x, z) for z in byfile[b])
                and not any(same(y, z) for z in byfile[a])
            ):
                skipped_mark_pairs.append((x.key, y.key, choices))
        for src, dst, dt in [(a, b, offset), (b, a, -offset)]:
            candidates = [
                m
                for m in byfile[src]
                if m.focal == "0"
                and len(m.clicks) >= 5
                and not any(m in p for p in h)
                and m.start + dt >= 0
                and m.end + dt < sizes[dst]
            ]
            print("Unmatched external series in overlap", src, [m.key for m in candidates])
            if not candidates:
                continue
            for m in candidates:
                t = m.start + dt
                end = m.end + dt
                left = max(0, t - int(1.5 * F))
                right = end + int(1.5 * F)
                audio, rate = sf.read(paths[dst], start=left, stop=right)
                assert rate == F and t - left > 1200
                e = energy(audio)
                ref = np.median(e[max(0, t - left - 61200) : t - left - 1200])
                peaks = detect(e, ref) + left
                for shift, reverse in [(0, False), (0, True), (-1, False), (1, False)]:
                    rel = np.cumsum([0] + list(m.gaps[::-1] if reverse else m.gaps))
                    hits = [
                        p
                        for p in peaks
                        if abs(p - t - shift * F) <= 900
                        and np.max(np.min(abs(peaks[:, None] - p - rel), axis=0)) <= 120
                    ]
                    if hits:
                        print(
                            "Template",
                            m.key,
                            "on",
                            dst,
                            "shift",
                            shift,
                            "reversed",
                            reverse,
                            "times",
                            [round(float(p / F), 5) for p in hits],
                        )

    print("New pairs from one missing mark", skipped_mark_pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    rows, paths, sizes = read(args.folder)
    pairs = align(rows)[0]
    targets = recount(paths, pairs)
    for u, v in pairs:
        if (u.key, v.key) in targets:
            compare(paths, sizes, u, v)
    missing_marks(rows, paths, sizes, pairs)


if __name__ == "__main__":
    main()
