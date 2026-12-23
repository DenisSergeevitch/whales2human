"""Make one click table for each listed recording.

The script streams the audio from the public ADEON archive and stores
no audio.

    python3 fetch.py list.csv TABLES

``list.csv`` has the columns ``recorder`` and ``recording``. ``TABLES``
gets one ``<recorder>/<recording>.npz`` file with the click rows of
``lander.detect`` and the noise level of each second in dB. A rerun
fetches only the missing tables.
"""

import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander

# Power ratio above the median. The default of lander.py is 15. The
# tracker later uses only the clicks that pass that default.
THRESHOLD = 5.0


def fetch(job: tuple[str, str, Path]) -> int:
    """Write the click table of one recording.

    :returns: 1 for a new table, 0 for a table that exists, -1 for a
        failed download.
    """
    recorder, recording, tables = job
    target = tables / recorder / f"{recording}.npz"
    if target.exists():
        return 0
    site = recorder.split("_")[0]
    folder = f"adeon/audio/{site}/adeon_{recorder}.1-2-3-4.16/audio/"
    try:
        clicks, noise = lander.detect(lander.load(folder + recording), thr=THRESHOLD)
    except (OSError, RuntimeError, ValueError) as error:
        # One failed download must not stop the other recordings. A
        # rerun fetches the missing table.
        print(f"FAILED {recording}: {error!r}", flush=True)
        return -1
    partial = target.with_suffix(".partial.npz")
    np.savez(
        partial,
        d=lander.usable(clicks).astype("f4"),
        noise=(10 * np.log10(noise + 1e-20)).astype("f4"),
    )
    partial.rename(target)
    return 1


def main() -> None:
    """Fetch the tables of all recordings in the list."""
    with open(sys.argv[1], newline="") as source:
        rows = list(csv.DictReader(source))
    tables = Path(sys.argv[2])
    for recorder in {row["recorder"] for row in rows}:
        (tables / recorder).mkdir(parents=True, exist_ok=True)
    jobs = [(row["recorder"], row["recording"], tables) for row in rows]
    with Pool(12) as pool:
        done = list(pool.imap_unordered(fetch, jobs))
    print(f"{len(rows)} recordings, {done.count(1)} new, {done.count(-1)} failed")


if __name__ == "__main__":
    main()
