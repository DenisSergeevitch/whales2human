"""Independent S04 check. Read worksheets and PCM, enumerate feasible sets up to size four."""

import argparse
import hashlib
import itertools
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import xlrd


def originals(root):
    stamps, paths = {}, {}
    for row in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        digest, name = row.split()
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if path.suffix == ".flac":
            paths[path.stem] = path
            continue
        sheet = xlrd.open_workbook(str(path)).sheets()[0]
        for i in range(1, sheet.nrows):
            count, role, _, _, *cols = sheet.row_values(i)
            t = np.array([round(x * 60000) for x in cols if x != ""], dtype=np.int64)
            if role in (0, 1) and len(t) == count and np.all(np.diff(t) > 0):
                stamps[path.stem, i + 1, int(role)] = t
    return stamps, paths


def links(stamps):
    by_clip = defaultdict(list)
    degree = Counter()
    for a, b in itertools.combinations(sorted(stamps), 2):
        if a[0][:6] == b[0][:6] or len(stamps[a]) != len(stamps[b]) or len(stamps[a]) < 4:
            continue
        diff = stamps[b] - stamps[a]
        if np.max(abs(np.diff(diff))) <= 120:
            by_clip[a[0], b[0]].append((a, b, int(diff[0])))
            degree.update([a, b])
    for files, rows in by_clip.items():
        rows = [r for r in rows if degree[r[0]] == degree[r[1]] == 1]
        starts = np.array([r[2] for r in rows])
        if len(rows) >= 4:
            yield (
                files,
                [
                    (a, b)
                    for i, (a, b, s) in enumerate(rows)
                    if abs(np.median(np.delete(starts, i) - s)) <= 900
                ],
            )


def amplitudes(files, paths, stamps, pairs):
    db, clean = {}, {}
    for tag, file in enumerate(files):
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(paths[file]),
                "-f",
                "s32le",
                "-acodec",
                "pcm_s32le",
                "-",
            ]
        )
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64)
        for pair in pairs:
            key = pair[tag]
            t = stamps[key][:3]
            if any(
                min(abs(seq - x)) <= 300
                for x in t
                for k, seq in stamps.items()
                if k[0] == file and k != key and len(seq)
            ):
                raise ValueError("competing mark")
            pulse = data[t[:, None] + np.arange(-120, 121)]
            background = data[t[:, None] + np.arange(-1200, -300)]
            peak = np.max(abs(pulse - pulse.mean(axis=1, keepdims=True)), axis=1)
            if np.any(peak < 3 * background.std(axis=1)):
                raise ValueError("weak signal")
            db[key] = 20 * np.log10(peak)
            center = t + np.argmax(abs(pulse - pulse.mean(axis=1, keepdims=True)), axis=1) - 120
            values = data[center[:, None] + np.arange(-105, 105)]
            clean[key] = np.max(abs(values), axis=1) < 0.999 * 2**31
    return db, clean


def audit(stamps, paths, files, pairs, expected):
    db, clean = amplitudes(files, paths, stamps, pairs)
    counts = Counter()
    limits = []
    for i, j in itertools.combinations(range(len(pairs)), 2):
        (a, b), (c, d) = pairs[i], pairs[j]
        level = float(np.median((db[c] - db[d]) - (db[a] - db[b])))
        ax = stamps[c][:3] - stamps[a][:3]
        bx = stamps[d][:3] - stamps[b][:3]
        delay = float(np.median(bx - ax)) / 60
        span = max(np.max(abs(ax)), np.max(abs(bx))) / 60000
        timing = abs(delay) > 1 + span / 5
        counts.update(
            n=1, level=abs(level) > 3, time=bool(timing), both=bool(timing and abs(level) > 3)
        )
        if abs(level) > 3 and abs(delay) > 1:
            limits.append(((1 << i) | (1 << j), float((abs(delay) - 1) * 500 / span)))
        mask = clean[a] & clean[b] & clean[c] & clean[d]
        if mask.sum() >= 2:
            uncut = np.median((db[c] - db[d] - db[a] + db[b])[mask])
            gap = np.median((bx - ax)[mask]) / 60
            t = max(max(abs(ax[mask])), max(abs(bx[mask]))) / 60000
            counts["no_clip supported"] += 1
            if abs(uncut) > 3 and abs(gap) > 1 + t / 5:
                err = max(max(abs(np.diff(stamps[v] - stamps[u]))) for u, v in ((a, b), (c, d)))
                print(
                    "no_clip vote",
                    *files,
                    a[1],
                    b[1],
                    c[1],
                    d[1],
                    "positions",
                    np.flatnonzero(mask) + 1,
                    "level",
                    uncut,
                    "delay",
                    gap,
                    "excess",
                    abs(gap) - 1 - t / 5,
                    "max gap error ms",
                    err / 60,
                )
                counts["no_clip eligible"] += 1
        for x, y, sign in [((a, b), (c, d), 1), ((c, d), (a, b), -1)]:
            loc = (*files, x[0][1], x[1][1], y[0][1], y[1][1])
            for mode in ("primary", "no_clip"):
                if (mode, loc) not in expected:
                    continue
                target = expected.pop((mode, loc))
                if mode == "no_clip" and mask.sum() < 2:
                    if target is not None:
                        raise ValueError(loc)
                    continue
                obs = (uncut, gap, t) if mode == "no_clip" else (level, delay, span)
                if target is None or not np.allclose(
                    [sign * obs[0], sign * obs[1], 1 + obs[2] / 5], target, rtol=0, atol=0.000051
                ):
                    raise ValueError(loc)
                counts[mode + " comparisons checked"] += 1
    # Enumerate edge subsets. Popcount detects reuse without a graph search.
    best = []
    for k in range(1, 5):
        maximum = 0.0
        for subset in itertools.combinations(limits, k):
            mask = 0
            for edge, _ in subset:
                mask |= edge
            if mask.bit_count() == 2 * k:
                maximum = max(maximum, min(rate for edge, rate in subset))
        best.append(maximum)
    print(*files, len(pairs), dict(counts), best)
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    expected = {}
    labels = set()
    for line in args.details.read_text().splitlines():
        if line.startswith(("pair primary ", "pair no_clip ")):
            v = line.split()
            key = v[1], (v[3], v[4], *map(int, v[5:9]))
            values = None if v[9] == "no" else list(map(float, v[11:14]))
            if key in expected and values != expected[key]:
                raise ValueError("Panel disagreement")
            expected[key] = values
            labels.add((v[2], key))
    stamps, paths = originals(args.root)
    a, b = [audit(stamps, paths, files, pairs, expected) for files, pairs in links(stamps)]
    if expected or Counter(k[0] for k in labels) != {"blind": 20, "credit": 8}:
        raise ValueError("Missing comparisons")
    print("five-pair limit", max(min(a[i - 1], b[4 - i]) for i in range(1, 5)))


if __name__ == "__main__":
    main()
