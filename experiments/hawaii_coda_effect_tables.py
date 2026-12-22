"""Usage: python3 -I experiments/hawaii_coda_effect_tables.py FOLDER [--write]

Unpacks hawaii-coda-effect-clicks.txt into FOLDER, one click table (.npy) per detection on the held-out dates, for
hawaii_coda_effect.py and its check, and compares each table with its SHA-256. A line is a table: name, SHA-256 of its
rows as little-endian 32-bit integers, then per click the time since the last one (10 us) and the delay between the two
ends of the array (0.1 us), joined by a slash. --write makes the text from the tables in FOLDER instead. Needs numpy.
"""

import argparse
import hashlib
from pathlib import Path

import numpy as np

TEXT = Path(__file__).with_name("hawaii-coda-effect-clicks.txt")
USED = ("2017-07-16", "2017-07-18", "2017-07-19", "2017-07-31", "2017-08-01", "2017-09-18", "2017-10-28")


def digest(x):
    return hashlib.sha256(x.astype("<i4").tobytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.write:
        with TEXT.open("w") as out:
            for path in sorted(a.folder.glob("20*.npy")):
                if path.name[:10] not in USED:
                    x = np.load(path, allow_pickle=False)
                    steps = np.diff(x[:, 0], prepend=0)
                    print(path.stem, digest(x), *(f"{s}/{z}" for s, z in zip(steps, x[:, 1], strict=True)), file=out)
        return
    a.folder.mkdir(parents=True, exist_ok=True)
    clicks = 0
    lines = TEXT.read_text().splitlines()
    for line in lines:
        name, sha, *rows = line.split()
        x = np.array([r.split("/") for r in rows], int).reshape(-1, 2)
        x[:, 0] = np.cumsum(x[:, 0])
        if digest(x) != sha:
            raise SystemExit(f"SHA-256 mismatch for {name}")
        np.save(a.folder / f"{name}.npy", x.astype("<i4"))
        clicks += len(x)
    print(f"{len(lines)} tables, {clicks} clicks, all hashes match")


if __name__ == "__main__":
    main()
