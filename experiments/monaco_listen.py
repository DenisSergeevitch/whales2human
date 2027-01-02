"""T-2581. Later S70 hits from earlier arrival patterns in one scene."""
import argparse
import hashlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SHIFTS = (-400, -200, -100, 100, 200, 400)
PAD = 2000
SHAPE = (64, 384000, 5)


def time_ms(name):
    _, day, hms, suffix = name.split("_")
    assert day == "20200114" and hms.startswith("15")
    return int(hms[2:4]) * 60000 + int(hms[4:]) * 1000 + int(suffix[:3])


def inventory(root, ranges):
    path = Path(__file__).with_name("monaco-listen.sha256")
    rows = [s.split() for s in path.read_text().splitlines()]
    assert len(rows) == len({h for h, name in rows}) == 11
    if ranges:
        print(rows[0][1], "0-")
        for (_, first), (_, second) in zip(rows[1::2], rows[2::2]):
            for name in (first, second):
                offset = 44 + 3840 * (8000 + time_ms(first) - time_ms(name))
                print(name.removesuffix(".part"), f"{offset}-{offset + 245759999}")
        return
    files = []
    for digest, name in rows:
        file = root / name
        with file.open("rb") as fh:
            if hashlib.file_digest(fh, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong bytes for {name}")
        files.append(file)
    return files


def tracks(path):
    out = defaultdict(list)
    for s in path.read_text().splitlines():
        if s.startswith("Trajectoire_"):
            name = s.split("_")[1]
        elif ";" in s:
            seconds = s.split(";")[4]
            out[name].append((Decimal(seconds) + Decimal("0.58745")) * 1000)
    return out


def detect(file):
    raw = np.memmap(file, dtype="<i2", mode="r", shape=SHAPE)
    sos = butter(3, [6000, 24000], fs=384000, btype="bandpass", output="sos")
    state = np.zeros((len(sos), 2, 5))
    relative = []
    rails = 0
    for second in raw:
        rails += np.count_nonzero((second == 32767) | (second == -32768))
        filtered, state = sosfilt(sos, second, axis=0, zi=state)
        rms = np.sqrt((filtered ** 2).reshape(1000, 384, 5).mean(axis=1))
        relative.append(rms / np.maximum(1, np.median(rms, axis=0)))
    print(file.name, "rail samples", rails)
    windows = np.lib.stride_tricks.sliding_window_view(np.vstack(relative), 11, axis=0)
    hits = (windows.max(axis=-1) >= 4).sum(axis=1) >= 3
    return np.pad(hits, 5)


def delay(t, line):
    a, s = line
    return a + np.rint(s * (t - 13500) / 2000).astype(int)


def fit(t, target):
    # Integer slopes are in half-ms/s. np.argmax takes the first maximum.
    slopes = sorted(range(-8, 9), key=lambda x: (abs(x), x))
    grid = sorted(((a, s) for s in slopes for a in range(-1000, 1001, 2)),
                  key=lambda pair: (abs(pair[1]), abs(pair[0]), pair[1], pair[0]))
    a, s = np.asarray(grid).T[:, :, None]
    indices = PAD + t + delay(t, (a, s))
    assert indices.min() >= 0 and indices.max() < 32000
    scores = target[indices].sum(axis=1)
    return grid[scores.argmax()], scores.max()


def window(data, first, second, details):
    start = time_ms(first.name) + 10000
    train, test = {}, {}
    for name in sorted(data):
        times = [t - start for t in data[name]]
        train[name] = np.array([round(t) for t in times if 0 <= t < 27000], int)
        test[name] = np.array([round(t) for t in times if 33000 <= t < 60000], int)
    print("minute", first.name, "train/test", {k: (len(train[k]), len(test[k])) for k in train})
    names = [k for k in train if len(train[k]) >= 6]
    one, s70 = detect(first), detect(second)
    early = s70[:32000]
    lines = {k: fit(train[k], early) for k in names}
    pooled, hits = fit(np.concatenate([train[k] for k in names]), early)
    print("pooled (ms, half-ms/s)", pooled, int(hits))
    if len(names) < 2 or not any(test[k].size for k in names):
        print("unscored", names)
        return
    totals = defaultdict(int)
    count = 0
    for i, k in enumerate(names):
        t = test[k]
        line, n = lines[k]
        swap = lines[names[(i + 1) % len(names)]][0]
        at = PAD + t
        own = at + delay(t, line)
        indices = dict(own=own, swap=at + delay(t, swap), pool=at + delay(t, pooled),
                       zero=at, early=own - 2, late=own + 2)
        indices.update({f"offset{d}": own + d for d in SHIFTS})
        assert all(((idx >= 32000) & (idx < len(s70))).all() for idx in indices.values())
        tests = {key: s70[idx] for key, idx in indices.items()}
        tests["one"] = one[at]
        tests.update({f"one{d}": one[at + d] for d in SHIFTS})
        for key, values in tests.items():
            totals[key] += int(values.sum())
        count += t.size
        print(k, line, "fit", n, "test", int(tests["own"].sum()), "/", t.size)
        if details:
            for j, ms in enumerate(t):
                print("mark", k, ms, own[j] - PAD, *(int(v[j]) for v in tests.values()))
    print("test", count, dict(totals))
    return count, totals


def main(files, details):
    data = tracks(files[0])
    scores = []
    for first, second in zip(files[1::2], files[2::2]):
        answer = window(data, first, second, details)
        if answer:
            scores.append(answer)
    if not scores:
        print("inconclusive")
        return
    results = {k: np.array([d[k] / n for n, d in scores]) for k in scores[0][1]}
    avg = {k: float(v.mean()) for k, v in results.items()}
    total = sum(n for n, d in scores)
    print("minutes", len(scores), "marks", total, "mean", {k: round(v, 5) for k, v in avg.items()})
    anchor = max(avg[f"one{d}"] for d in SHIFTS)
    if len(scores) < 3 or total < 100 or avg["one"] < max(.5, anchor + .2):
        print("inconclusive")
        return
    rivals = ["swap", "pool", "zero"] + [f"offset{d}" for d in SHIFTS]
    passed = avg["own"] >= max(.3, max(avg[k] for k in rivals) + .1)
    for key in ("swap", "pool"):
        diff = results["own"] - results[key]
        omit = (diff.sum() - diff) / (len(diff) - 1)
        print("omit one vs", key, np.round(omit, 5))
        passed &= min(omit) > 0
    print("passed" if passed else "failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?", default=Path("."))
    parser.add_argument("--ranges", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.ranges:
        inventory(args.directory, True)
    else:
        test = np.array([0, 380, 3300, 6700, 13300, 26999])
        synthetic = np.zeros(32000, bool)
        synthetic[test + PAD - 112] = True
        assert fit(test, synthetic) == ((-112, 0), 6)
        assert fit(test, ~synthetic) == ((0, 0), 6)
        main(inventory(args.directory, False), args.details)
