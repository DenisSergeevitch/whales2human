"""Re-cut all windows without reselection, keeping files and group masks fixed."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assess
import pool_reader

sys.path.insert(0, str(HERE.parent / "episode-or-pulse"))
import select_pairs

SHIFTS = {
    "both_m": (-800, -800),
    "both_p": (800, 800),
    "pool_m": (0, -800),
    "pool_p": (0, 800),
}


def digest(arr):
    return hashlib.sha256(arr.tobytes()).digest()


def neighbors(base, tables, flac, original):
    archive = base / "experiments/ble-missing-middle"
    for filename, pin in select_pairs.PINS.items():
        select_pairs.verify(archive / filename, pin)
    sys.path.insert(0, str(archive))
    import returns

    current = set()
    with (HERE.parent / "episode-or-pulse/files.tsv").open() as f:
        for r in csv.DictReader(f, delimiter="\t"):
            select_pairs.verify(flac / r["file"], r["sha256"])
            current.add(r["file"])
    assert len(current) == 92
    # Match the raw zero-shift packets by their exact samples. No key is required.
    wanted = {digest(x) for q in original for x in q}
    assert len(wanted) == 1560
    candidates = set()
    for pilot in (True, False):
        rows, _ = returns.trials(tables, pilot, False, (868, 900))
        for z in rows:
            if None in (*z.b, *z.d):
                continue
            for k, positions in enumerate(z.times()):
                rs = ("384", "705")[k // 2]
                name = f"AMAR{rs}.{z.files[k // 2]}.flac"
                if name in current:
                    candidates.update((name, int(t)) for t in positions)
    links = {}
    for name, t in sorted(candidates):
        with sf.SoundFile(flac / name) as f:
            assert f.samplerate == 16000 and f.channels == 4
            if t < 400 or t + 400 >= len(f):
                continue
            f.seek(t - 400)
            x = f.read(801, dtype="float32")[:, 2]
            power = np.convolve(np.diff(x, prepend=0.0) ** 2, np.ones(8), "same")
            center = t - 32 + int(np.argmax(power[368:433]))
            if center < 2064 or center + 2064 > len(f):
                continue
            f.seek(center - 96)
            tag = digest(f.read(256, dtype="float64"))
            if tag in wanted:
                if tag in links:
                    assert links[tag][:2] == (name, center)
                    continue
                f.seek(center - 896)
                block = f.read(1856, dtype="float64")
                links[tag] = (name, center, block)
    assert set(links) == wanted
    data = {h: x[2] for h, x in links.items()}
    for q in original:
        for packet in q:
            assert np.array_equal(data[digest(packet)][800:1056], packet)
    print(
        "Distinct raw packets recovered",
        len(data),
        "files",
        len({x[0] for x in links.values()}),
    )
    return data


def make(base, tables, flac, d):
    assess.verify(d, "input.sha256")
    original = np.load(d / "masked.npy", mmap_mode="r", allow_pickle=False)
    data = neighbors(base, tables, flac, original)
    moved = np.empty_like(original, subok=False)
    for name, (dx, dy) in SHIFTS.items():
        for i, q in enumerate(original):
            for j, packet in enumerate(q):
                start = 800 + (dx if j < 3 else dy)
                moved[i, j] = data[digest(packet)][start : start + 256]
        clips = int(np.sum(np.max(np.abs(moved), axis=(2, 3)) >= 0.999))
        zeros = sum(np.count_nonzero(~pool_reader.packets(q)[1]) for q in moved)
        print(
            name,
            "shift",
            dx,
            dy,
            "clip and zero per 4680 packet slots",
            clips,
            zeros,
            flush=True,
        )
        ff = d / "displaced.npy"
        np.save(ff, moved)
        with (d / (name + ".tsv")).open("w") as f:
            pool_reader.run(ff, f)
        with (d / (name + ".tsv")).open("rb") as f:
            print(hashlib.file_digest(f, "sha256").hexdigest(), name, flush=True)


def evaluate(d):
    rows = []
    for name in ("blind", *SHIFTS):
        labels = assess.records(d / "answers.tsv")
        scores = assess.scores(d / (name + ".tsv"), assess.FULL)
        for q, z in zip(labels, scores, strict=True):
            hit = assess.peak(z, q["assigned"])
            q.update(reader=name, set=hit["set"], exact=hit["exact"])
        for (label, link), group in assess.split(labels, ("label", "link")):
            rows.append(assess.summary(group, "all"))
            rows.append(
                assess.summary([q for q in group if int(q["adjacent"])], "adjacent")
            )
            if (label, link) == ("E", "AC"):
                for (day,), _ in assess.split(group, ("day",)):
                    rows.append(
                        assess.summary([q for q in group if q["day"] != day], "-" + day)
                    )
    assess.dump(d / "displaced.tsv", rows)
    for (part, label, link), q in assess.split(rows, ("sample", "label", "link")):
        if label == "E" and link == "AC":
            x = {r["reader"]: r["exact"] for r in q}
            gap = x.pop("blind") - max(x[k] for k in SHIFTS)
            print(part, *(r["exact_n"] for r in q), f"advantage {float(gap):.6f}")


if __name__ == "__main__":
    if len(sys.argv) == 5:
        make(*map(Path, sys.argv[1:]))
    elif len(sys.argv) == 2:
        evaluate(Path(sys.argv[1]))
    else:
        raise SystemExit("usage: python displace.py [BASE TABLES NEW] SCRATCH")
