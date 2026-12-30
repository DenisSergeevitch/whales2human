"""Read a different day's signal controls from WhaleSonic. All products stay local."""

from datetime import datetime
from pathlib import Path
import sys
from hashlib import sha256

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from slices import AudioReader, CHANNELS, RATE

FILES = [
    "2024-01-12--" + key + ".hdf5"
    for key in ("07-45-06--01-33-37", "09-40-29--01-18-54", "11-16-58--01-20-09")
]
FMT = "%Y-%m-%d--%H-%M-%S"
PROJ = "local_coordinate_system_proj4_string"


def save(path, values, audio=True):
    assert np.all(np.isfinite(values))
    if audio:
        assert values.shape == (RATE,)
    blob = np.asarray(values, dtype="<f4" if audio else "<f8").tobytes()
    if path.is_file():
        assert path.read_bytes() == blob
    else:
        with path.open("xb") as out:
            out.write(blob)


def validate(ds, t0, kind):
    assert (
        ds.attrs["sample_rate"] == RATE
        and ds.attrs["signal_unit"] == kind
        and datetime.fromisoformat(ds.attrs["start_time"]) == t0
    )


def track(node, t0):
    a = node["track"]
    assert datetime.fromisoformat(a.attrs["start_time"]) == t0
    assert a.attrs["sample_rate"] == 1 and a.attrs["sample_rate_unit"] == "Hz"
    labels = ["x", "y", "depth", "z"]
    assert all(a[k].attrs["unit"] == "m" for k in labels)
    return a.attrs[PROJ], np.column_stack([a[k][:] for k in labels])


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with AudioReader("emissions.hdf5") as record, h5py.File(record, "r") as f:
        entries = sorted(f["emissions"])
        assert len(entries) == 180
        for j, key in enumerate(entries[129:], 129):
            assert key.startswith("2024-01-12")
            z = f["emissions"][key]["channels/speaker"]
            validate(z, datetime.strptime(key, FMT), "V")
            out = folder / f"u{j}.f32"
            if not out.exists():
                save(out, z[7 * RATE : 8 * RATE])
            else:
                assert out.stat().st_size == 4 * RATE
    print("Catalog slices", len(entries) - 129, flush=True)
    for block, name in enumerate(FILES):
        t0 = datetime.strptime(name[:20], FMT)
        with AudioReader("Recordings/" + name) as record, h5py.File(record, "r") as f:
            ids = sorted(f["emissions"])
            first = 129 + 17 * block
            assert ids == entries[first : first + 17] and len(ids) == 17
            times = [datetime.strptime(key, FMT) for key in ids]
            offsets = [int((t - t0).total_seconds()) + 7 for t in times]
            early = []
            for j, (key, t) in enumerate(zip(ids, times), first):
                obj = f["emissions"][key]
                drive = obj["channels/speaker"]
                validate(drive, t, "V")
                save(folder / f"u{j}.f32", drive[7 * RATE : 8 * RATE])
                crs, src = track(obj, t)
                early.append((crs, src[7]))
            print("File", block + 1, "verified drives", len(early), flush=True)
            for letter in "ABCD":
                obj = f["recorders/Rec-" + letter]
                datum, buoy = track(obj, t0)
                serials = set()
                for j, (entry, sec) in enumerate(zip(early, offsets), first):
                    key, position = entry
                    assert datum == key
                    sample = np.array([*position, *buoy[sec], *buoy[sec + 1]])
                    assert sample.shape == (12,)
                    save(folder / f"x{j}{letter}.f64", sample, False)
                for i, c in enumerate(CHANNELS):
                    sensor = obj["channels"][c]
                    validate(sensor, t0, "Pa")
                    serial = sensor.attrs["hydrophone_serial_number"]
                    assert serial not in serials
                    serials.add(serial)
                    for j, sec in enumerate(offsets, first):
                        dest = folder / f"p{j}{letter}{i}.f32"
                        if not dest.exists():
                            save(dest, sensor[sec * RATE : (sec + 1) * RATE])
                        else:
                            assert dest.stat().st_size == 4 * RATE
                print("Verified", block + 1, letter, flush=True)


def digest(folder):
    h = sha256()
    names = []
    for i in range(129, 180):
        names.append(f"u{i}.f32")
        for letter in "ABCD":
            names.append(f"x{i}{letter}.f64")
            names.extend(f"p{i}{letter}{c}.f32" for c in range(4))
    for name in names:
        raw = (folder / name).read_bytes()
        assert len(raw) == (4 * RATE if name.endswith(".f32") else 96)
        h.update(name.encode("ascii"))
        h.update(raw)
    return len(names), h.hexdigest()


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("calibration_data.py EXTERNAL [--fetch]")
    folder = Path(sys.argv[1]).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise SystemExit("Keep recordings outside the checkout")
    if sys.argv[2:] == ["--fetch"]:
        fetch(folder)
    print(*digest(folder))
