import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from functools import lru_cache
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

FLAGS = {
    "sw106a": 30655,
    "sw114b": 23390,
    "sw119a": 33470,
    "sw061b": 26830,
    "sw078a": 35600,
    "sw085a": 34260,
    "sw090a": None,
}
HASHES = {
    name: digest
    for digest, name in (
        line.split()
        for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    )
}
HASHES["roles.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def verified(root, name):
    path = root / name
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[name]:
            raise ValueError(name)
    return path


def calls(root, name, tag):
    with verified(root, name).open(encoding="utf-8-sig") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            if r["REC"][:6] == tag:
                gaps = [
                    round(float(r[f"ICI{k}"]) * 1e7)
                    for k in range(
                        1,
                        min(4, int(r["nClicks"]))
                        if name == "roles.csv"
                        else int(r["nClicks"]),
                    )
                ]
                start = round(float(r["TsTo"]) * 1e7)
                yield start, row, r.get("Focal", r["Whale"]), gaps


def acoustics(root, tag):
    source = sorted(calls(root, "S01/sperm-whale-dialogues.csv", tag))
    roles = list(calls(root, "roles.csv", tag))
    marks = sorted(
        (m, i) for t, i, _, gaps in source for m in accumulate(gaps, initial=t)
    )
    starts = [
        sorted(t for t, _, role, _ in source if (role == "1") == own)
        for own in (True, False)
    ]
    counts = Counter()
    cues = []
    for t, i, role, gaps in source:
        if role == "1":
            counts["wearer"] += 1
        elif len(gaps) < 3 or sum(gaps[:3]) > 10000000:
            counts["short"] += 1
        elif any(
            m - p <= 20000
            for p, m in zip(accumulate(gaps, initial=0), accumulate(gaps))
            if m <= 10000000
        ):
            counts["collision"] += 1
        elif any(
            j != i
            for _, j in marks[
                bisect_left(marks, (t - 10000000,)) : bisect_right(
                    marks, (t + 10000000, float("inf"))
                )
            ]
        ):
            counts["competing"] += 1
        elif [
            r
            for u, _, r, g in roles
            if abs(u - t) <= 20000
            and len(g) >= 3
            and all(abs(a - b) <= 20000 for a, b in zip(gaps[:3], g))
        ] != ["0.0"]:
            counts["credit"] += 1
        else:
            cues.append((t + 10000000, i))
    print(tag, "calls clicks cues", len(source), len(marks), len(cues), counts)
    return cues, starts, [m for m, _ in marks]


def motion(root, tag):
    name = next(n for n in HASHES if n.startswith("S06/") and n[9:13] == tag[2:])
    data = loadmat(
        verified(root, name), squeeze_me=True, variable_names=["p", "pitch", "fs"]
    )
    stop = min(len(data["p"]), 10 * (FLAGS[tag] or len(data["p"]))) - 300
    depth = data["p"][:stop]
    pitch = np.degrees(data["pitch"][:stop])
    if data["fs"] != 10 or not np.isfinite([depth, pitch]).all():
        raise ValueError(tag)
    total = np.r_[0, np.cumsum(pitch)]
    wave = 4 * (total[40:] - total[30:-10]) - (total[40:] - total[:-40])
    marks = np.flatnonzero((wave[:-1] <= 0) & (wave[1:] > 0)) + 40
    ranges = np.array(
        [
            np.ptp(pitch[a : b + 1] - np.linspace(pitch[a], pitch[b], b - a + 1))
            for a, b in pairwise(marks)
        ]
    )
    return depth, pitch, marks, ranges


def run(tag, audio, sensors, offset):
    cues, starts, clicks = audio
    depth, pitch, marks, ranges = sensors
    counts = Counter()

    @lru_cache(None)
    def history(t):
        i = t // 1000000 + (0 if offset == -300 else offset)
        if i < 400 or i + 200 >= len(depth):
            return "coverage"
        if depth[i] < 20:
            return "shallow"
        k = bisect_right(marks, i)
        if k < 4:
            return "few"
        lengths = np.diff(marks[k - 4 : k])
        period = np.median(lengths)
        if (
            min(lengths) < 30
            or max(lengths) > 100
            or max(lengths) > 1.5 * min(lengths)
            or i - marks[k - 1] > period
        ):
            return "rhythm"
        swings = ranges[k - 4 : k - 1]
        if np.median(swings) < 1:
            return "small"
        activity = [
            bisect_left(s, t - 20000000) - bisect_left(s, t - 300000000) for s in starts
        ]
        return np.array(
            [
                depth[i],
                (depth[i] - depth[i - 100]) / 10,
                pitch[i],
                period / 10,
                (i - marks[k - 1]) / period,
                *swings,
                *activity,
                t / 1e7,
            ]
        )

    def target(t):
        i = t // 1000000 + (0 if offset == -300 else offset)
        k = bisect_right(marks, i)
        if (
            k + 1 < len(marks)
            and marks[k + 1] <= i + 200
            and 30 <= marks[k + 1] - marks[k] <= 100
        ):
            return ranges[k]
        return np.nan

    def direction(rate):
        return int(rate > 0.3) - int(rate < -0.3)

    last = -(10**12)
    used = []
    errors = []
    for time, row in cues:
        t = time - (300000000 if offset == -300 else 0)
        x = history(t)
        if isinstance(x, str):
            counts[x] += 1
            continue
        if t - last < 200000000:
            counts["spacing"] += 1
            continue
        last = t
        options = []
        for u in range(
            ((t - 9000000000 + 19999999) // 20000000) * 20000000,
            t - 300000000 + 1,
            20000000,
        ):
            if bisect_right(clicks, u) != bisect_left(clicks, u - 20000000):
                continue
            y = history(u)
            if (
                isinstance(y, str)
                or abs(x[0] - y[0]) > 100
                or direction(x[1]) != direction(y[1])
            ):
                continue
            if any(abs(u - v) < 200000000 for v in used):
                continue
            diff = abs(x - y)
            diff[4] = min(diff[4], 1 - diff[4])
            options.append((sum(diff / [50, 0.3, 10, 1, 0.2, 1, 1, 1, 2, 2, 300]), u))
        if not options:
            counts["unmatched"] += 1
            continue
        _, u = min(options)
        used.append(u)
        actual, control = target(t), target(u)
        base = np.median(x[5:8]) * control / np.median(history(u)[5:8])
        gain = abs(actual - base) - abs(actual - 0.8 * base)
        if offset == 0:
            print(
                "pair",
                tag,
                row,
                t // 1000000,
                u // 1000000,
                direction(x[1]),
                *(
                    round(float(v), 6)
                    for v in (actual, control, base, 0.8 * base, gain)
                ),
            )
        if np.isnan(gain):
            counts[("missing", bool(np.isnan(actual)), bool(np.isnan(control)))] += 1
        else:
            errors.append(
                [abs(actual - base), abs(actual - 0.8 * base), gain, direction(x[1])]
            )
    print(
        tag, offset, counts, len(errors), np.mean(errors, axis=0)[:3] if errors else "-"
    )
    return errors


def main(root):
    results = {k: [] for k in [0, -5, 5, -300]}
    for tag in FLAGS:
        audio = acoustics(root, tag)
        sensors = motion(root, tag)
        for k, groups in results.items():
            errors = run(tag, audio, sensors, k)
            if errors:
                groups.append(np.array(errors))
    for k, groups in results.items():
        if not groups:
            continue
        means = np.array([g.mean(axis=0) for g in groups])
        gains = means[:, 2]
        all_rows = np.vstack(groups)
        print(
            "summary",
            k,
            len(all_rows),
            len(groups),
            means.mean(axis=0)[:3],
            "wins",
            sum(gains > 0),
            sum(all_rows[:, 2] > 0),
        )
        print(
            "bootstrap",
            np.quantile(
                np.random.default_rng(572)
                .choice(gains, (20000, len(groups)))
                .mean(axis=1),
                [0.025, 0.975],
            ),
        )
        if len(groups) > 1:
            print("delete", (sum(gains) - gains) / (len(groups) - 1))
        rising = all_rows[all_rows[:, 3] < 0]
        print("rising", len(rising), rising[:, 2].mean() if len(rising) else "-")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
