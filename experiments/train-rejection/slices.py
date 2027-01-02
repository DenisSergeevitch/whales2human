"""Fetch only the two pinned S09 arrays needed per qualifying date."""
import argparse
import hashlib
from pathlib import Path
import sys

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from s09_wideband_fetch import Archive, BLIND_MANIFEST, TETRA_CHS, is_valid_audio

PINS = {name: digest for digest, name in
        (row.split() for row in (ROOT / "s09-wideband-slices.sha256").read_text().splitlines())}


def paths(dt, ref, partner):
    return f"{dt}/Rec-{ref}_4ch.npy", f"{dt}/Rec-{partner}_top.npy"


def verify(path, name):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"unexpected slice {name}")


def fetch(directory, dt, ref, partner):
    entry, = [e for e in BLIND_MANIFEST if e[0] == dt]
    _, filename, start, duration, _ = entry
    arc = Archive(filename)
    with h5py.File(arc, "r") as f:
        for name, buoy, channels in zip(paths(dt, ref, partner), (ref, partner),
                                        (TETRA_CHS, TETRA_CHS[:1]), strict=True):
            target = directory / name
            if not target.exists():
                target.parent.mkdir(exist_ok=True, parents=True)
                out = np.empty((len(channels), duration * 100000), dtype="<f4")
                for j, ch in enumerate(channels):
                    data = f[f"recorders/Rec-{buoy}/channels/{ch}"]
                    samples = arc.piece(data, start, duration)
                    if not is_valid_audio(samples, out.shape[1]):
                        raise ValueError(f"invalid samples in {name}")
                    out[j] = samples
                temp = target.with_suffix(".part")
                with temp.open("wb") as stream:
                    np.save(stream, out if len(channels) > 1 else out[0], allow_pickle=False)
                verify(temp, name)
                temp.replace(target)
            verify(target, name)
            print("verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--date", help="resume one eligible date")
    args = parser.parse_args()
    dates = [line.split() for line in Path(__file__).with_name("coverage.txt").read_text().splitlines()
             if line.startswith("20")]
    selected = [(r[0], r[1], r[-2]) for r in dates if int(r[-1]) >= 5]
    if len(selected) < 5 or (args.date and args.date not in {r[0] for r in selected}):
        raise ValueError("outside the coverage rule")
    for day, ref, partner in selected:
        if not args.date or day == args.date:
            fetch(args.directory, day, ref, partner)
