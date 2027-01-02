"""Read only the side slices for the timing-qualified dates."""
import argparse
import hashlib
from pathlib import Path
import sys

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from groups import DATES
from s09_wideband_fetch import Archive, BLIND_MANIFEST, TETRA_CHS


class Sequential(Archive):
    """Read ahead for consecutive audio chunks without walking the entire index."""
    def readinto(self, buf):
        if len(buf) >= 64000 and not any(
                pos <= self.pos and self.pos + len(buf) <= pos + len(raw)
                for pos, raw in self.audio):
            size = min(12000000, self.size - self.pos)
            self.audio = [(self.pos, self.fetch(self.pos, size))]
        return super().readinto(buf)


def read(date, target):
    _, name, start, duration, _ = next(row for row in BLIND_MANIFEST if row[0] == date)
    if duration != 240:
        raise ValueError("changed manifest")
    with h5py.File(Sequential(name), "r") as src, target.open("wb") as out:
        group = src[f"recorders/Rec-{DATES[date]}/channels"]
        channels = [group[ch] for ch in TETRA_CHS]
        if (len({ch.attrs["hydrophone_serial_number"] for ch in channels}) != 4
                or len({ch.attrs["start_time"] for ch in channels}) != 1):
            raise ValueError("channel identity or clock mismatch")
        lo, hi = start * 100000, (start + duration) * 100000
        for ch in channels:
            if (ch.attrs["sample_rate"] != 100000 or ch.attrs["signal_unit"] != "Pa"
                    or not ch.fletcher32 or len(ch) < hi):
                raise ValueError("invalid channel metadata")
        for ch in channels[1:]:
            np.asarray(ch[lo:hi], dtype="<f4").tofile(out)


def digest(path):
    if path.stat().st_size != 3 * 24000000 * 4:
        raise ValueError("incomplete side slice")
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pins():
    return {file: sha for sha, file in (row.split() for row in
            (HERE / "sides.sha256").read_text().splitlines())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--date")
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    inventory = [line.split() for line in (HERE / "coverage.txt").read_text().splitlines()
                 if line.startswith("20")]
    selected = [row[0] for row in inventory if int(row[-1]) >= 5]
    if len(selected) < 5 or (args.date and args.date not in selected):
        raise ValueError("outside coverage rule")
    for date in selected:
        if args.date and date != args.date:
            continue
        path = args.directory / (date + ".f32")
        if not path.exists():
            tmp = path.with_suffix(".part")
            read(date, tmp)
            tmp.replace(path)
        print(digest(path), path.name, flush=True)
