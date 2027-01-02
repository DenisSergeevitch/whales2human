"""Predict the fourth hydrophone of a superposition from the first three."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf

SOURCE = Path(__file__).resolve().parents[1] / "ble-missing-middle"
CONDITIONS = ("equal", "native", "A", "B", "A+copy", "B+copy", "swap")


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong version of {path.name}")


def panel(folder):
    table = SOURCE / "echo-pairs.csv"
    manifest = SOURCE / "echo.sha256"
    verify(table, "7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d")
    verify(manifest, "5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db")
    hashes = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}
    pairs = defaultdict(dict)
    with table.open() as f:
        for row in csv.DictReader(f):
            if all(v for k, v in row.items() if k.startswith("raw_")):
                times = [int(row[f"raw_{x}_{i}"]) for x in "ab" for i in range(3)]
                pairs[row["file384"], int(row["pair"])][row["reference"]] = times
    counts = Counter(file for (file, i), rows in pairs.items() if len(rows) == 2)
    print("complete comparisons", sum(counts.values()))
    for day in sorted({s[:8] for s in counts}):
        file = min((s for s in counts if s.startswith(day)), key=lambda s: (-counts[s], s))
        if counts[file] < 6:
            continue
        name = f"AMAR384.{file}.flac"
        verify(folder / name, hashes[name])
        used = []
        with sf.SoundFile(folder / name) as audio:
            if audio.samplerate != 16000 or audio.channels != 4:
                raise ValueError(name)
            for (s, i), rows in sorted(pairs.items()):
                if s != file or len(rows) != 2:
                    continue
                times = rows["D"] + rows["E"]
                fresh = min(np.diff(sorted(used + times))) >= 128
                if fresh:
                    used.extend(times)
                for label in "DE":
                    yield day, i, fresh, label, measure(audio, rows[label])


def spectrum(cut):
    return np.fft.rfft(cut * np.hanning(128)[:, None], axis=0)[16:61]


def response(left, right):
    flanks = np.stack((left, right), axis=-1)
    norm = np.linalg.norm(flanks, axis=1, keepdims=True)
    flanks /= np.where(norm > 0, norm, 1)
    value, vector = np.linalg.eigh(flanks @ flanks.conj().transpose(0, 2, 1))
    return vector[:, :, -1], value[:, -1] - value[:, -2] > 1e-10


def forecast(matrix, three):
    return np.array([m[3] @ np.linalg.lstsq(m[:3], y, rcond=None)[0]
                     for m, y in zip(matrix, three)])


def score(a, b, valid, signal):
    matrix = np.stack((a, b), axis=-1)
    hi, lo = np.linalg.svd(matrix[:, :3], compute_uv=False).T
    use = valid & (hi > 0) & (lo >= .25 * hi)
    count = int(use.sum())
    if count < 12:
        return "-", count, ()
    design = matrix[use]
    predictions = [forecast(m, signal[use, :3])
                   for m in (design[:, :, :1], design[:, :, 1:], design)]
    target = signal[use, 3]
    power = np.vdot(target, target).real
    if not power:
        return "-", count, ()
    errors = tuple(np.sum(abs(p - target)**2) / power for p in predictions)
    ea, eb, both = errors
    hit = "".join(x for x, e in (("A", eb), ("B", ea)) if both <= .25 and both < .8 * e)
    return hit or ".", count, errors


def measure(audio, times):
    cuts = []
    for t in times:
        if t < 64 or t + 64 > len(audio):
            return None
        audio.seek(t - 64)
        cuts.append(audio.read(128))
    if min(np.diff(sorted(times))) < 128 or np.max(np.abs(cuts)) >= .999:
        return None
    signals = [spectrum(c) for c in cuts]
    norms = [np.linalg.norm(s[:, :3]) for s in signals]
    if min(norms) == 0:
        return None
    a, ok_a = response(signals[0], signals[2])
    b, ok_b = response(signals[3], signals[5])
    x, y = signals[1], signals[4]
    mix = x / norms[1] + y / norms[4]

    def delayed(c):
        return spectrum(c + .5 * np.pad(c[:-48], ((48, 0), (0, 0))))

    tests = [mix, x + y, x, y, delayed(cuts[1]), delayed(cuts[4])]
    results = [score(a, b, ok_a & ok_b, s) for s in tests]
    return results + [score(a, b[:, [3, 1, 2, 0]], ok_a & ok_b, mix)]


def report(rows):
    by_day = defaultdict(dict)
    for day, i, fresh, label, results in rows:
        by_day[day][i, label] = [r[0] for r in results] if results else ["-"] * 7
    rates = []
    for day, group in by_day.items():
        d, e = ([v for (i, k), v in group.items() if k == label] for label in "DE")
        print(day, "pairs", len(d), "D-only/E-only",
              sum(x[0] == "AB" and y[0] != "AB" for x, y in zip(d, e)),
              sum(y[0] == "AB" and x[0] != "AB" for x, y in zip(d, e)))
        for label, cases in zip("DE", (d, e)):
            print(label, "A/B/both/abstain", *(
                "/".join(str(n) for n in (sum("A" in x for x in v), sum("B" in x for x in v),
                                          v.count("AB"), v.count("-"))) for v in zip(*cases)))
        rates.append([mean(x[j] == "AB" for x in cases)
                      for cases in (d, e) for j in range(len(CONDITIONS))])
    rates = np.array(rates)
    for label, r in zip("DE", rates.mean(axis=0).reshape(2, -1)):
        print(label, "equal-date rates", *(f"{v:.4f}" for v in r))
    diff = rates[:, 0] - rates[:, len(CONDITIONS)]
    if len(diff) > 1:
        print("D-E omitting each date", *(f"{v:.4f}" for v in (sum(diff)-diff)/(len(diff)-1)))


if __name__ == "__main__":
    data = list(panel(Path(sys.argv[1])))
    print("day pair disjoint label bins swap-bins", *CONDITIONS, "EA/P EB/P EAB/P (equal)")
    for day, i, fresh, label, tests in data:
        if tests is None:
            print(day, i, int(fresh), label, "invalid cuts")
            continue
        print(day, i, int(fresh), label, tests[0][1], tests[-1][1],
              *(t[0] for t in tests), *(f"{e:.5f}" for e in tests[0][2]))
    report(data)
    print("disjoint cuts")
    report([r for r in data if r[2]])
