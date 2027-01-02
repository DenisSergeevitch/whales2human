"""Replay five conditions from verified S63W FLACs. Emit one CSV row per run."""
import argparse
import csv
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
MASTERS = HERE.parent / "watkins-masters"


def check(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {path.name}")


check(HERE / "frozen.py", "11ce95d4e714553fbee7853a6969bf80f60a2c94e0bf4cc4adbfdcffb8eccef6")
check(MASTERS / "separate.py", "ec58d41e1b9bf9a328899267af7490e900a733cf240cfea287735833fb031b88")
sys.path[:0] = [str(HERE), str(MASTERS)]
import separate
from frozen import FS, joint4_v6

SHORT, LONG = 925480, 1892760
CELLS = {"O": (0, 0), "SS": (SHORT, SHORT), "SL": (SHORT, LONG),
         "LS": (LONG, SHORT), "LL": (LONG, LONG)}


def guards(n):
    intervals = []
    for seam in sorted([SHORT % n, LONG % n]):
        start, end = max(0, seam - 84000), min(n, seam + 84000)
        if intervals and start <= intervals[-1][1]:
            start = intervals.pop()[0]
        intervals.append((start, end))
    return intervals


def process(task):
    audio, line = task
    role, group, date, _, *stems = line.split()
    waves = [sf.read(audio / (s + ".flac"), always_2d=True)[0][:, 0] * 32768 for s in stems]
    n = min(map(len, waves))
    bands = [separate.band(w[:n], FS) for w in waves]
    del waves
    mask = guards(n)
    exposed = n - sum(b - a for a, b in mask)
    if exposed <= 0:
        raise ValueError(group)
    rows = []
    for cell, (c, d) in CELLS.items():
        signals = bands if cell == "O" else bands[:2] + [
            np.roll(bands[2], c % n), np.roll(bands[3], d % n)]
        result = joint4_v6(separate, signals)
        tracks = result["tracks"]
        kept = []
        for track in tracks:
            first, last = (round(track["ts"][i] * FS) for i in (0, -1))
            if not any(first < b and last >= a for a, b in mask):
                kept.append(track)
        rows.append(dict(group=group, date=date, cell=cell, samples=n, exposed=exposed,
                         ref="ABCD"[result["ref"]], raw=len(tracks), kept=len(kept),
                         raw_clicks=sum(len(t["ts"]) for t in tracks),
                         clicks=sum(len(t["ts"]) for t in kept)))
    print(f"Completed {group}", file=sys.stderr, flush=True)
    return rows


def validate(rows):
    for prefix, expected in [("s", (1274, 16)), ("f", (75, 1))]:
        counts = tuple(sum(r["raw"] for r in rows if r["group"].startswith(prefix)
                           and r["cell"] == cell) for cell in ("O", "SL"))
        if counts != expected:
            raise ValueError(f"Parent control {prefix}: {counts} != {expected}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    check(HERE / "groups.txt", "9b7e6ed76da046049daf10d0c7565f7d657af9bc24a6ad62a7764e62655545f8")
    check(HERE / "inputs.sha256", "38e826f0ff894423a8935c9da42daea3594882dfd2e05608baecaea07e92f2f5")
    groups = (HERE / "groups.txt").read_text().splitlines()
    for entry in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = entry.split()
        check(args.audio / name, digest)
    with ProcessPoolExecutor(args.workers) as pool:
        rows = [row for batch in pool.map(process, [(args.audio, g) for g in groups])
                for row in batch]
    validate(rows)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
