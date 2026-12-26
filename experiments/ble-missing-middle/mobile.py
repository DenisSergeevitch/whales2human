"""T-3326. Stress the path bound on two encounters with moving recorders. No pooled accuracy."""

import csv
import hashlib
import itertools
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
LIMIT = (1415 / 1385) ** 2


def check(path, sha):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"input changed: {path.name}")
    return path


def reject(a, b, ms=1):
    err = 2 * ms / 1000
    for i, j in itertools.combinations(range(len(a)), 2):
        u, v = a[j] - a[i], b[j] - b[i]
        if max(u, v) - err > (min(u, v) + err) * LIMIT:
            return True
    return False


def counts(rows):
    return f"{len(rows)} : " + "/".join(str(sum(reject(a, b, e) for a, b in rows)) for e in (1, 2, 4))


def point(f, t, channel=0, onset=False):
    """Guided peak within 1.5 ms, otherwise abstain. Optional first threshold crossing."""
    hz = 256000
    origin = round(t * hz)
    if origin < 1857 or origin + 1856 >= len(f):
        return None
    f.seek(origin - 1857)
    y = f.read(3713, always_2d=True)[:, channel]
    energy = np.convolve(np.diff(y) ** 2, np.ones(128), mode="same")
    peak = 1472 + np.argmax(energy[1472:2241])
    noise = np.median(np.r_[energy[64:1088], energy[2624:3648]])
    if np.max(abs(y[1473:2242])) >= 0.999 or noise <= 0 or energy[peak] < 16 * noise:
        return None
    if onset:
        peak = 1472 + np.flatnonzero(energy[1472:2241] >= 16 * noise)[0]
    return (origin + int(peak) - 1856) / hz


def heights(rows):
    return " ".join(
        str(sum(abs(x - y) > 2 * h / (c - 15) + 2 * err for x, y in rows))
        for h, c, err in [(5, 1541, 0.001), (6, 1400, 0.002)]
    )


def mauritius(root):
    pins = {}
    for file in ("sparring-raw.sha256", "optical-times/inputs.sha256"):
        for line in (EXP / file).read_text().splitlines():
            sha, name = line.split()
            pins[Path(name).name] = sha

    def path(name):
        return check(root / name, pins[name])

    def csv_rows(name):
        with path(name).open() as f:
            yield from csv.DictReader(f)

    optical = defaultdict(list)
    for r in csv_rows("localization_optical_dataset.csv"):
        if r["T_H0_clust"]:
            optical[int(r["session_id"]), Fraction(r["T_H0_clust"])].append(r)

    for session, scene in [(81356, 3), (85452, 8)]:
        scene_report(session, scene, optical, csv_rows, path)


def scene_report(session, scene, optical, csv_rows, path):
    filename = f"20230504_{session:06d}"
    validated = list(csv_rows(filename + "_validated_clicks.csv"))
    rows = [(Fraction(r["T_H0"]), i) for i, r in enumerate(validated, 2)]
    tracks = [
        [
            x
            for x in sorted(rows)
            if int(validated[x[1] - 2]["session_id"]) == session
            and validated[x[1] - 2]["scene_id"] == f"scene{scene}"
            and Fraction(validated[x[1] - 2]["track"] or "-1") == k
        ]
        for k in (scene, scene + 1)
    ]
    times = [[t for t, i in series] for series in tracks]

    def linked(k, i):
        t, line = tracks[k][i]
        choices = optical[session, t]
        if len(choices) != 1 or any(abs(u - t) <= Fraction(3, 1000) and m != line for u, m in rows):
            return False
        r = choices[0]
        return (
            r["scene_id"] == f"scene{scene}"
            and Fraction(r["track"] or "-1") == scene + k
            and r["final_ID"] == ("Ali", "Daren")[k]
            and r["optical_subset"] == "1"
            and abs(Fraction(r["T_H0_loc"]) - t) <= Fraction(1, 1000)
        )

    def near(t, other):
        return min(range(len(other)), key=lambda i: abs(other[i] - t))

    a, b = times
    cross = [(i, j) for i, t in enumerate(a) if abs(t - b[j := near(t, b)]) <= Fraction(1, 10) and near(b[j], a) == i]
    centres = [(i, j) for i, j in cross if linked(0, i) and linked(1, j)]
    full = [(i, j) for i, j in cross if 0 < i < len(a) - 1 and 0 < j < len(b) - 1]
    disjoint = []
    for i, j in full:
        if not disjoint or (i > disjoint[-1][0] + 2 and j > disjoint[-1][1] + 2):
            disjoint.append((i, j))
    strict = [(i, j) for i, j in full if all(linked(k, r + l) for k, r in enumerate((i, j)) for l in (-1, 0, 1))]
    print("scene", scene, "validated", len(rows), "Ali Daren", len(a), len(b), "other", len(rows) - len(a) - len(b))

    with sf.SoundFile(path(filename + "UTC_V12.wav")) as audio:
        if audio.samplerate != 256000 or audio.channels != 5:
            raise ValueError("unexpected WAV")

        @lru_cache(None)
        def read(t):
            return point(audio, t)

        for name, pairs in (("all", cross), ("two linked", centres)):
            table = [(a[i], b[j]) for i, j in pairs]
            raw = [(read(x), read(y)) for x, y in table if None not in (read(x), read(y))]
            print(name, "centres n, exceed 5m/6m", len(table), heights(table), "raw", len(raw), heights(raw))
            if raw:
                x, y = min(raw, key=lambda z: abs(z[0] - z[1]))
                print(f"closest raw {x:.9f} {y:.9f} gap {abs(x - y) * 1000:.5f} ms")

        if scene == 3:
            # Post hoc on the single ambiguous shallow-array case. Use the same search gates.
            i, j = min(
                ((i, j) for i, j in centres if read(a[i]) is not None and read(b[j]) is not None),
                key=lambda p: abs(read(a[p[0]]) - read(b[p[1]])),
            )
            print("closest pair T_H0", float(a[i]), float(b[j]))
            for k, r in enumerate((i, j)):
                print(
                    ("Ali", "Daren")[k], "optical earlier/middle/later", *(int(linked(k, r + l)) for l in (-1, 0, 1))
                )
            for channel in (0, 1, 4):
                for onset in (False, True):
                    deltas = []
                    for step in (-1, 0, 1):
                        x, y = point(audio, a[i + step], channel, onset), point(audio, b[j + step], channel, onset)
                        deltas.append("-" if x is None or y is None else f"{1000 * (y - x):+.4f}")
                    print(channel, "crossing" if onset else "peak", "Daren minus Ali ms", *deltas)

        for name, pairs in (("full", full), ("disjoint", disjoint), ("six linked", strict)):
            labelled = [(a[i - 1 : i + 2], b[j - 1 : j + 2]) for i, j in pairs]
            aligned = [(list(map(read, x)), list(map(read, y))) for x, y in labelled]
            common = [(s, t) for s, t in zip(labelled, aligned) if None not in t[0] + t[1]]
            print(
                name,
                "prior",
                counts([(x[:2], y[:2]) for x, y in labelled]),
                "all",
                counts(labelled),
                "common table",
                counts([s for s, t in common]),
                "raw",
                counts([t for s, t in common]),
                "raw prior",
                counts([(x[:2], y[:2]) for _, (x, y) in common]),
            )
            if name == "six linked" and common:
                (x, y), (u, v) = min(common, key=lambda row: abs(row[1][0][1] - row[1][1][1]))
                print(
                    "closest T_H0",
                    float(x[1]),
                    float(y[1]),
                    "raw samples",
                    *[round(t * 256000) for t in u + v],
                    "reject",
                    reject(u, v),
                )


def azores(root):
    plan = (EXP / "recheck-echo-direction-native-traces/plan.md").read_text()
    arrays = []
    for suffix, field in (("data", "whale"), ("dive", "diving"), ("echo", "echo")):
        name = f"sw17_196a_{suffix}.mat"
        (sha,) = re.findall(rf"{name} \| ([a-f0-9]{{64}}) \|", plan)
        arrays.append(
            loadmat(check(root / name, sha), squeeze_me=True, struct_as_record=False, variable_names=[field])[field]
        )
    if any(len(x) != 27 for x in arrays):
        raise ValueError("dive count")
    for label in ("surface", "bottom"):
        flow = Counter()
        groups = defaultdict(list)
        for n, (w, d, e) in enumerate(zip(*arrays, strict=True), 1):
            if w.dive_no != n or e.dive_no != n or d.name != "sw17_196a" or not np.array_equal(w.CLclean, e.CLclean):
                raise ValueError("tag or click clock")
            clean = np.atleast_1d(e.CLclean)
            for cell in np.atleast_1d(getattr(e, label)):
                if not isinstance(cell, np.ndarray) or cell.ndim != 2 or cell.shape[1] != 3:
                    flow["empty" if isinstance(cell, np.ndarray) and not cell.size else "other shape"] += 1
                    continue
                if not np.isfinite(cell[:, :2]).all() or (cell[:, 1] < 0).any():
                    raise ValueError("invalid time or delay")
                flow["cells"] += 1
                index = [np.flatnonzero(clean == t) for t in cell[:, 0]]
                for k in (2, 3):
                    for i in range(len(cell) - k + 1):
                        flow[f"{k} windows"] += 1
                        t, lag = cell[i : i + k, :2].T
                        ix = index[i : i + k]
                        if np.any(np.diff(t) <= 0):
                            flow[f"{k} non-increasing"] += 1
                            continue
                        if any(len(j) != 1 for j in ix):
                            flow[f"{k} unmatched CLclean"] += 1
                            continue
                        j = np.array([v[0] for v in ix])
                        control = None if j.max() + 1 >= len(clean) else clean[j + 1]
                        groups[k].append((n, t, t + lag, np.all(np.diff(j) == 1), control))
        print(label, dict(flow))
        for k in (2, 3):
            g = groups[k]
            print(
                k,
                "all",
                counts([(a, b) for n, a, b, c, x in g]),
                "consecutive",
                counts([(a, b) for n, a, b, c, x in g if c]),
                "common",
                counts([(a, b) for n, a, b, c, x in g if x is not None]),
                "advanced",
                counts([(x, b) for n, a, b, c, x in g if x is not None]),
            )
            print(
                "dive n/reject/advanced",
                *(
                    f"{j}={len(s)}/{sum(reject(a, b) for n, a, b, c, x in s)}/{sum(reject(x, b) for n, a, b, c, x in s if x is not None)}"
                    for j, rows in itertools.groupby(g, key=lambda z: z[0])
                    for s in [list(rows)]
                ),
            )


if __name__ == "__main__":
    print("Pace: n then rejections for 1/2/4 ms per pick")
    mauritius(Path(sys.argv[1]))
    azores(Path(sys.argv[1]))
