"""Local time-base control with the repeated sweep. Do not use it to assign identity."""

from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration_data import FILES, FMT, validate, save, track
from slices import AudioReader, RATE, CHANNELS

CONTROL = "2023-11-27--21-35-43--00-27-37.hdf5"
KEYS = [78, 79, 80, 81, 143, 144, 145, 160, 161, 162, 177, 178, 179]


def download(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with AudioReader("emissions.hdf5") as record, h5py.File(record) as f:
        entries = sorted(f["emissions"])
        assert len(entries) == 180
        for j in KEYS:
            sensor = f["emissions"][entries[j]]["channels/speaker"]
            validate(sensor, datetime.strptime(entries[j], FMT), "V")
            save(folder / f"u{j}.f32", sensor[12 * RATE : 13 * RATE])
    for name in [CONTROL] + FILES:
        base = datetime.strptime(name[:20], FMT)
        with AudioReader("Recordings/" + name) as record, h5py.File(record) as f:
            for j in KEYS:
                if entries[j] not in f["emissions"]:
                    continue
                emission = datetime.strptime(entries[j], FMT)
                start = int((emission - base).total_seconds()) + 12
                source = f["emissions"][entries[j]]
                validate(source["channels/speaker"], emission, "V")
                save(folder / f"u{j}.f32", source["channels/speaker"][12 * RATE : 13 * RATE])
                proj, xyz = track(source, emission)
                for rec in "ABCD":
                    r = f["recorders/Rec-" + rec]
                    g, v = track(r, base)
                    assert proj == g
                    save(folder / f"x{j}{rec}.f64", np.r_[xyz[12], v[start]], False)
                    identities = set()
                    for i, channel in enumerate(CHANNELS):
                        sensor = r["channels"][channel]
                        validate(sensor, base, "Pa")
                        identities.add(sensor.attrs["hydrophone_serial_number"])
                        out = folder / f"p{j}{rec}{i}.f32"
                        if not out.exists():
                            save(out, sensor[start * RATE : (start + 1) * RATE])
                    assert len(identities) == 4
                print("Verified calibration key", j, flush=True)


def fingerprint(root):
    h = sha256()
    count = 0
    for j in KEYS:
        files = [f"u{j}.f32"]
        for s in "ABCD":
            files.append(f"x{j}{s}.f64")
            files.extend(f"p{j}{s}{c}.f32" for c in range(4))
        for name in files:
            count += 1
            raw = (root / name).read_bytes()
            assert len(raw) == (64 if name.endswith(".f64") else 4 * RATE)
            h.update(name.encode())
            h.update(raw)
    return count, h.hexdigest()


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("sweep_data.py EXTERNAL [--fetch]")
    folder = Path(sys.argv[1]).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise SystemExit("Use an external folder")
    if sys.argv[2:] == ["--fetch"]:
        download(folder)
    print(*fingerprint(folder))
