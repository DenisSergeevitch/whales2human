"""Independent time-domain checks on the first fully covered issue per file, all channels."""

from pathlib import Path
import csv
from collections import Counter
import sys
import numpy as np
import soundfile as sf


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def verify(pcm, k, row):
    x, y, z = [int(row[t]) for t in "xyz"]
    offsets = np.arange(-k // 2, k // 2)

    def energy_many(centres):
        i = centres[:, None] + offsets
        assert np.min(i) > 0 and np.max(i) < len(pcm)
        return ((pcm[i] - pcm[i - 1]) ** 2).sum(axis=1)

    assert int(row["issue"]) == z + 9 * k // 2
    assert min(y - x, z - y) >= 25 * k and max(y - x, z - y) <= 500 * k
    if row["phone"] == "1":
        for t in (x, y, z):
            local = energy_many(t + np.arange(-4, 5) * k)
            assert local.argmax() == 4 and t % k == k // 2
            n = max(1.0, np.median(energy_many(t + np.arange(-120, -20) * k)))
            assert local[4] >= 16 * n
    noise = max(1.0, np.median(energy_many(x + np.arange(-120, -20) * k)))
    weakest = energy_many(np.array([x, y, z])).min()
    assert noise == float(row["noise"]) and weakest == int(row["weakest"])
    count = 0
    for direction, t, sign in (("f", z, 1), ("b", x, -1)):
        if sign == -1 and row["status"] == "early":
            continue

        def burst(d):
            centres = t + sign * (d * k + np.arange(-12 * k, 12 * k + 1))
            if sign == 1:
                assert centres.min() - k // 2 - 1 >= int(row["issue"])
            return int(energy_many(centres).max() >= max(10 * noise, weakest / 16))

        for m in "OUMCLR":
            hits = [burst(int(row[m + "d"]) + shift) for shift in (0, -30, 30)]
            assert hits == [int(row[m + direction + c]) for c in ("hit", "left", "right")]
            assert hits[0] - 0.5 * sum(hits[1:]) == float(row[m + direction])
            count += 3
    return count


def run(dest, may, remote, wham, mauritius):
    count = Counter()
    folders = dict(
        May=(may, ".flac"),
        Remote=(remote, ".WAV"),
        WhAM=(wham, ".wav"),
        Mauritius=(mauritius, ".wav"),
    )
    data = {}
    for row in read(dest / "private-online.tsv"):
        key = row["file"], int(row["phone"])
        if key not in data or (row["status"] == "full" and data[key]["status"] == "early"):
            data[key] = row
    for (name, channel), row in sorted(data.items()):
        root, suffix = folders[row["panel"]]
        k = int(row["k"])
        with sf.SoundFile(root / (name + suffix)) as f:
            n = int(row["z"]) + 510 * k
            assert f.samplerate == 1000 * k and n <= len(f)
            pcm = f.read(n, dtype="int16", always_2d=True)[:, channel - 1].astype(np.int64)
        count["bits"] += verify(pcm, k, row)
        count["channels"] += 1
        count[row["panel"]] += 1
    print(dict(sorted(count.items())))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
