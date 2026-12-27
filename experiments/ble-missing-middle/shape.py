"""T-3326. Can a short waveform match distinguish a candidate echo from a second train?"""

import csv
import sys
from functools import lru_cache
from hashlib import file_digest
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from return_wave import pick

METHODS = ("inverted", "upright", "absolute")
TIE = 1e-9


@lru_cache(maxsize=3)
def recording(root, name, station, channel=2):
    fname = f"AMAR{station}.{name}.flac"
    path = root / fname
    pins = {
        f: sha
        for p in ("audio.sha256", "echo.sha256")
        for sha, f in map(str.split, (HERE / p).read_text().splitlines())
    }
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != pins[fname]:
            raise ValueError(f"{fname} changed")
    x, fs = sf.read(path, dtype="float32", always_2d=True)
    if fs != 16000 or x.shape[1] != 4:
        raise ValueError("unexpected recording")
    return x[:, channel].copy()


def pulse(audio, t):
    x = audio
    if t < 57 or t + 56 >= len(x) or np.max(np.abs(x[t - 32 : t + 33])) >= 0.999:
        return None
    # Computing the local first differences gives the same +/-32 search as return_wave.
    dx = np.diff(x[t - 57 : t + 57].astype(np.float64))
    peak = t - 56 + pick(np.convolve(dx * dx, np.ones(8), mode="same"), 56)
    w = np.diff(x[peak - 25 : peak + 25].astype(np.float64))
    w -= np.mean(w)
    scale = np.linalg.norm(w)
    return (peak, w / scale) if scale else None


def similarity(a, b):
    # The zero-padded dot products at 17 lags for length-49 vectors.
    cc = np.correlate(a, b, "full")[40:57]
    return np.array([-min(cc), max(cc), max(abs(cc))])


def measure(audio, times, btime):
    triplet = [pulse(audio, t) for t in times]
    b = pulse(audio, btime)
    if b is None or triplet[1] is None or abs(triplet[1][0] - b[0]) < 49:
        return None
    a = triplet[1][1]
    result = {"score": similarity(a, b[1]), "reverse": similarity(a, b[1][::-1])}
    if all(p is not None and abs(p[0] - b[0]) >= 49 for p in triplet):
        early, late = (similarity(triplet[j][1], b[1]) for j in (0, 2))
        result.update(sub=(early + late) / 2, best=np.maximum(early, late), positions=[p[0] for p in triplet] + [b[0]])
    return result


def trials(rows, root, station):
    track, other = ("a", "b") if station == 384 else ("c", "d")
    for e, d in zip(rows[::2], rows[1::2], strict=True):
        assert (e["reference"], d["reference"]) == ("E", "D") and e["pair"] == d["pair"] and e["day"] == d["day"]
        details = []
        for row in (e, d):
            audio = recording(root, row[f"file{station}"], station)
            times = [int(row[f"table_{track}_{i}"]) for i in range(3)]
            b = int(row[f"table_{other}_1"])
            z = measure(audio, times, b)
            if z is None:
                break
            details.append(z)
        if len(details) == 2:
            yield e["day"], *details, float(e["dB1"]) - float(d["dB1"]), float(e["dB2"]) - float(d["dB2"])


def compare(values):
    w = sum(int(x > TIE) for x in values)
    losses = sum(int(x < -TIE) for x in values)
    return f"{w}/{len(values) - w - losses}/{losses}"


def report(rows, root, station):
    pairs = list(trials(rows, root, station))
    valid = [p for p in pairs if all("sub" in z for z in p[1:3])]
    print(station, "matched, usable, substitutes", len(rows) // 2, len(pairs), len(valid))
    for j, key in enumerate(METHODS):
        direct = [compare([e[k][j] - d[k][j] for day, e, d, *_ in pairs]) for k in ("score", "reverse")]
        within = [
            compare([p[i]["score"][j] - p[i][k][j] for p in valid]) for k in ("sub", "best", "reverse") for i in (1, 2)
        ]
        print(key, *direct, *within)
    return pairs


def read(file, pilot):
    with file.open() as f:
        return [
            r for r in csv.DictReader(f) if r["set"] == "centres" and (r["day"] in ("20191030", "20191031")) == pilot
        ]


def breakdown(pairs, station):
    def diffs(p):
        _, e, d, *_ = p
        return (
            e["score"][0] - d["score"][0],
            e["reverse"][0] - d["reverse"][0],
            e["score"][0] - e["sub"][0] if "sub" in e else None,
        )

    def ranks(group):
        return [[v for v in column if v is not None] for column in zip(*(diffs(p) for p in group))]

    def win(x):
        return 1.0 if x > TIE else 0.0 if x < -TIE else 0.5

    def line(name, g):
        print(name, len(g), *(compare(s) for s in ranks(g)))

    daily = []
    for day in sorted({p[0] for p in pairs}):
        rows = [p for p in pairs if p[0] == day]
        line(day, rows)
        daily.append([mean(win(x) for x in z) if z else None for z in ranks(rows)])
    for k, scores in zip(("inverted", "reversed", "within E"), zip(*daily)):
        scores = [x for x in scores if x is not None]
        if len(scores) < 2:
            print(k, "too few dates")
            continue
        delete = [mean(scores[:i] + scores[i + 1 :]) for i in range(len(scores))]
        print(
            f"{k} equal date % {100 * mean(scores):.2f} delete one {100 * min(delete):.2f} to {100 * max(delete):.2f}"
        )
    usable = [p for p in pairs if all("sub" in z for z in p[1:3])]
    clean = []
    for p in usable:
        times = sorted(p[1]["positions"] + p[2]["positions"])
        if min(np.diff(times)) >= 49:
            clean.append(p)
    line("no overlap", clean)
    if station == 384:
        line("within 3 dB attenuation", [p for p in usable if round(abs(p[3] - p[4]), 3) <= 3])
        line("within 3 dB level", [p for p in usable if round(abs(p[4]), 3) <= 3])


def controls(rows, root, station, other):
    stats = {"E": [], "D": []}
    k = "a" if station == 384 else "c"
    j = "a" if other == 384 else "c"
    for r in rows:
        first = recording(root, r[f"file{station}"], station)
        second = recording(root, r[f"file{other}"], other, 0 if station == other else 2)
        a = pulse(first, int(r[f"table_{k}_1"]))
        b = [pulse(second, int(r[f"table_{j}_{i}"])) for i in range(3)]
        if a is None or None in b or min(np.diff(sorted(z[0] for z in b))) < 49:
            continue
        x, y, z = [similarity(a[1], t[1])[2] for t in b]
        stats[r["reference"]].append(y - max(x, z))
    print("control", station, other, *[compare(s) for s in stats.values()])


def main(csv_path, flac):
    print("Wins/ties/losses. E vs D original then reversed, A vs average E D, A vs best E D, actual vs reversed E D.")
    print("Date/subset lines: n, inverted E vs D, reversed E vs D, original A vs average in E.")
    for pilot, n in ((True, 92), (False, 111)):
        rows = read(csv_path, pilot)
        if len(rows) != 2 * n:
            raise ValueError("need centre rows from the field replay")
        print("development" if pilot else "check")
        for station in (384, 705):
            result = report(rows, flac, station)
            if not pilot:
                breakdown(result, station)
    print("Check controls. Same station 3 to 1, between stations 3 to 3, E then D vs better neighbour.")
    for a, b in [(384, 384), (705, 705), (384, 705)]:
        controls(rows, flac, a, b)


if __name__ == "__main__":
    main(*(Path(x) for x in sys.argv[1:]))
