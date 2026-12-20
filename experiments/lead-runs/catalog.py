"""Check whether the largest connected S07 excerpts resolve to dated S01 codas."""

import csv
import json
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import jobs


def features(wav, fs):
    z = sosfiltfilt(
        butter(3, (2000, 18000), fs=fs, btype="bandpass", output="sos"), wav, axis=0
    )
    m = round(0.5 * fs)
    p = round(0.002 * fs)

    def passes(times):
        candidates = np.ones(z.shape[1], dtype=bool)
        for t in times:
            j = m + round(t * fs)
            base = np.median(
                abs(z[j - round(0.115 * fs) : j - round(0.015 * fs)]), axis=0
            )
            hits = np.max(abs(z[j - p : j + p + 1]), axis=0)
            candidates &= hits >= 10 ** (0.6) * np.maximum(1e-10, base)
        return any(candidates)

    return passes


def forms(source):
    day = defaultdict(list)
    for k, info in source.items():
        for d, j, _ in info:
            day[d].append((k, j))
    for d, v in day.items():
        options = {k: [] for k in source}
        for k, j in v:
            options[k].append(j)
        if not all(options.values()):
            continue
        keys = sorted(options, key=lambda t: len(options[t]))

        # At most two needed to reject uniqueness.
        def count(i, taken, keys=keys, options=options):
            if i == len(keys):
                return 1
            n = 0
            for j in options[keys[i]]:
                if j in taken:
                    continue
                n += count(i + 1, taken | {j})
                if n >= 2:
                    return 2
            return n

        n = count(0, set())
        if n:
            yield d, n


def main(root, offsets):
    root = Path(root)
    digests = {p: h for p, h, *_ in jobs(root, ["more", "audio"])}
    book = root / "S01/DominicaCodas.csv"
    assert sha256(book.read_bytes()).hexdigest() == digests[book]
    db = []
    with book.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nClicks"])
            if 4 <= n <= 10:
                ivi = np.array([float(r[f"ICI{j}"]) for j in range(1, n)])
                if np.all(ivi > 0):
                    db.append(
                        (
                            r["Date"],
                            r["codaNUM2018"],
                            r["IDN"],
                            float(r["Duration"]),
                            np.cumsum(ivi),
                        )
                    )
    print("eligible catalogue", len(db))
    for fs, part in json.loads(Path(offsets).read_text()):
        z = sorted((t, int(k)) for k, t in part.items())
        possible = []
        for i in range(len(z) - 7):
            if all(
                0 < z[j + 1][0] - z[j][0] <= 1.5 * fs
                and (
                    j == i
                    or (
                        z[j][0] - z[j - 1][0] > 0.5 * fs
                        and z[j + 1][0] - z[j - 1][0] <= 8 * fs
                    )
                )
                for j in range(i, i + 7, 2)
            ):
                possible.append(z[i][1])
        table = {}
        edge = 0
        for t, i in z:
            p = root / "S07" / f"{i}.wav"
            if sha256(p.read_bytes()).hexdigest() != digests[p]:
                raise ValueError(p.name)
            wav, f = sf.read(p, always_2d=True)
            assert f == fs
            span = len(wav) / fs - 1
            passes = features(wav, fs)
            candidates = []
            if span > 0 and passes([0, span]):
                edge += 1
                for d, c, label, duration, at in db:
                    if (
                        abs(duration - span) <= 0.00200001
                        and abs(at[-1] - span) <= 0.00200001
                        and passes([0, *at])
                    ):
                        candidates.append((d, c, label))
            table[i] = candidates
        print(
            "component",
            min(table),
            "n",
            len(table),
            "edges",
            edge,
            "possible",
            possible,
            "n candidates",
            [len(v) for v in table.values()],
            "with any ID",
            sum(any(c[2] != "0" for c in v) for v in table.values()),
            "joint dates n up to two",
            list(forms(table)),
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
