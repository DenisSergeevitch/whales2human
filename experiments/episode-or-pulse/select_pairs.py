"""Reconstruct the clean Blake roster without pilot audio, raw time exports or fitting."""

import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
PINS = {
    "plan.md": "6d31066f8fc6e2daf98c32e504933c3b2bc6d93acf959b2e0a7d540b4f2571ae",
    "score.py": "31fe5489afe050aeaf349bd58ea73a770e8f976f7651f573cd139b452a06dd69",
    "returns.py": "6e9e80e5fbc9490727457afe55f0c7651ad1d1b6ae9b7a3bdac2c762357bc739",
    "echo.sha256": "5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db",
    "audio.sha256": "4df0ae3af9c768fe311ff57bdf5f966c067bd6a6730aed525d3e2d2d1bbcbfc9",
}


def verify(file, digest):
    with file.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest, file.name


def build(base, tables, flac):
    src = base / "experiments/ble-missing-middle"
    for filename, pin in PINS.items():
        verify(src / filename, pin)
    sys.path.insert(0, str(src))
    import returns

    old = {
        l.split()[1]
        for stem in ("audio", "echo")
        for l in (src / (stem + ".sha256")).read_text().splitlines()
    }
    assert len(old) == 62
    with (HERE / "files.tsv").open() as f:
        entries = list(csv.DictReader(f, delimiter="\t"))
    names = {q["file"] for q in entries}
    assert len(entries) == len(names) == 92 and names.isdisjoint(old)
    for r in entries:
        fn = flac / r["file"]
        assert fn.stat().st_size == int(r["bytes"])
        verify(fn, r["sha256"])

    @cache
    def repick(name, t):
        with sf.SoundFile(flac / name) as f:
            assert f.samplerate == 16000 and f.channels == 4
            if t < 400 or t + 400 >= len(f):
                return None
            f.seek(t - 400)
            x = f.read(801, dtype="float32")[:, 2]
        dx = np.diff(x, prepend=0.0)
        e = np.convolve(dx**2, np.ones(8), "same")
        p = 368 + np.argmax(e[368:433])
        floor = np.median(np.r_[e[16:272], e[528:784]])
        if np.max(abs(x[368:433])) >= 0.999 or floor <= 0 or e[p] < 16 * floor:
            return None
        return int(t - 400 + p)

    @cache
    def sample(name, t):
        with sf.SoundFile(flac / name) as f:
            if t < 2064 or t + 2064 > len(f):
                return None
            f.seek(t - 96)
            x = f.read(256, dtype="float64")
        return x if np.max(abs(x)) < 0.999 else None

    blocks = defaultdict(list)
    clean = {}
    counts = Counter()
    n = 0
    used = set()
    for pilot in (True, False):
        rows, _ = returns.trials(tables, pilot, False, (868, 900))
        for z in rows:
            if None in (*z.b, *z.d):
                continue
            files = tuple(
                "AMAR" + serial + "." + stem + ".flac"
                for serial, stem in zip(("384", "705"), z.files, strict=True)
            )
            if old.intersection(files):
                continue
            identifier = n
            n += 1
            used.update(files)
            counts[z.kind, "catalogue"] += 1
            times = tuple(
                tuple(repick(files[k // 2], t) for t in values)
                for k, values in enumerate(z.times())
            )
            picks = [
                sorted(v for v in group if v is not None)
                for group in (times[0] + times[1], times[2] + times[3])
            ]
            if min(len(set(group)) for group in picks) < 6:
                counts[z.kind, "no_unique_peak"] += 1
                continue
            if any(
                b - a < 256 for group in picks for a, b in itertools.pairwise(group)
            ):
                counts[z.kind, "overlap"] += 1
                continue
            regions = tuple(
                (name, t)
                for name, points in zip(files, picks, strict=True)
                for t in points
            )
            if any(sample(name, t) is None for name, t in regions):
                counts[z.kind, "edge_or_clip"] += 1
                continue
            clean[identifier] = (files, regions, times, z.times())
            blocks[z.day, files, z.kind].append(identifier)
            counts[z.kind, "ok"] += 1
    assert used == names and n == 524
    print("Roster", n, "panels", len(used), "files")
    print("label catalogue no_unique_peak overlap edge_or_clip ok")
    for label in "ED":
        print(
            label,
            *(
                counts[label, k]
                for k in (
                    "catalogue",
                    "no_unique_peak",
                    "overlap",
                    "edge_or_clip",
                    "ok",
                )
            ),
        )

    def collision(i, j):
        return any(
            f == g and abs(a - b) < 256 for f, a in clean[i][1] for g, b in clean[j][1]
        )

    pool = defaultdict(dict)
    for (day, files, label), group in blocks.items():
        for i, j in itertools.combinations(group, 2):
            if collision(i, j):
                continue
            delta = abs(clean[i][2][0][1] - clean[j][2][0][1])
            pool[day, files].setdefault(label, []).append((delta, i, j))

    previous = {f for (_, f), q in pool.items() if len(q) == 2}
    assert len(previous) == 5
    remain = sorted((day, f) for day, f in pool if f not in previous)
    assert not {p for files in previous for p in files} & {
        p for _, files in remain for p in files
    }
    roster = []
    for block, (day, files) in enumerate(remain):
        label, options = next(iter(pool[day, files].items()))
        counts[label, "choices"] += len(options)
        taken = []
        for _, i, j in sorted(options):
            if any(collision(k, t) for k in taken for t in (i, j)):
                continue
            taken.extend((i, j))

            def close(side, i=i, j=j):
                a, b = sorted([clean[k][3][side] for k in (i, j)])
                span = sum(q[-1] - q[0] for q in (a, b))
                return span <= 8 * (b[0] - a[-1]) <= 3 * span

            roster.append((label, day, block, i, j, int(close(0) and close(2))))
    panel_ids = [i for *_, a, b, _tag in roster for i in (a, b)]
    assert len(set(panel_ids)) == 130 and not any(
        collision(i, j) for i, j in itertools.combinations(panel_ids, 2)
    )
    print("Previous file pairs excluded", len(previous))
    for label in "ED":
        entries = [r for r in roster if r[0] == label]
        print(
            label,
            "possibilities",
            counts[label, "choices"],
            "pairs",
            len(entries),
            "files",
            len({r[2] for r in entries}),
            "days",
            len({r[1] for r in entries}),
        )
    packets = {}
    keys = {}
    for i in panel_ids:
        for k, letter in enumerate("ABCD"):
            files, _, times, _ = clean[i]
            order = sorted(
                range(3),
                key=lambda j, i=i, letter=letter: hashlib.sha256(
                    f"pulse-transfer-v1|F{i}|{letter}|{j}".encode()
                ).digest(),
            )
            packets[i, letter] = np.stack(
                [sample(files[k // 2], times[k][j]) for j in order]
            )
            keys[i, letter] = order
    return sorted(roster, key=lambda x: (x[0] != "E", x[1], x[2], x[3])), packets, keys
