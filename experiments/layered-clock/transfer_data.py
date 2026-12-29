"""Other dates and unassigned references. No raw recordings in the checkout."""

from datetime import datetime
from pathlib import Path
from hashlib import sha256
import sys
import re
import urllib.request

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration_data import track, validate, save, FMT
from slices import AudioReader, HOST, ROOT, CHANNELS, RATE

MANIFEST = "d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699"
VIEW = {
    **{k: "CD" for k in range(67, 72)},
    **{k: "ABCD" for k in range(78, 84)},
    87: "ABD",
    113: "ABCD",
    114: "ABCD",
    115: "ABCD",
}


# Absent in the HDF5 channel manifests. A missing Top cannot be replaced.
ABSENT = {(82, "D", 2), (87, "D", 2)}


def available(j, station):
    return [c for c in range(4) if (j, station, c) not in ABSENT]


def schedule(raw, times):
    assert sha256(raw).hexdigest() == MANIFEST
    names = re.findall(r"Recordings/(\d{4}-\d\d-\d\d--[\d-]+\.hdf5)", raw.decode())
    assert len(names) == 82 and len(times) == 180
    output = {}
    for name in names:
        t0 = datetime.strptime(name[:20], FMT)
        h, m, s = map(int, name[:-5].split("--")[-1].split("-"))
        ids = [
            j
            for j, t in enumerate(times)
            if 0 <= (datetime.strptime(t, FMT) - t0).total_seconds() < 3600 * h + 60 * m + s
        ]
        if ids:
            output[name] = ids
    assert len(output) == 9
    assert sorted(i for js in output.values() for i in js) == sorted(VIEW) + list(range(129, 180))
    return output


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen("https://" + HOST + ROOT + "SHA256SUMS.txt", timeout=45) as f:
        raw = f.read(8_000_000)
    with AudioReader("emissions.hdf5") as reader, h5py.File(reader, "r") as f:
        entries = sorted(f["emissions"])
        runs = schedule(raw, entries)
        for j, key in enumerate(entries[:129]):
            file = folder / f"u{j}.f32"
            if file.exists():
                assert file.stat().st_size == 400000
                continue
            d = f["emissions"][key]["channels/speaker"]
            validate(d, datetime.strptime(key, FMT), "V")
            save(file, d[7 * RATE : 8 * RATE])
    print("Extra reference seconds", 129, flush=True)
    for name, ids in sorted(runs.items()):
        if ids[0] >= 129:
            continue
        t0 = datetime.strptime(name[:20], FMT)
        with AudioReader("Recordings/" + name) as reader, h5py.File(reader, "r") as f:
            assert sorted(f["emissions"]) == [entries[i] for i in ids]
            sites = VIEW[ids[0]]
            for j in ids:
                t = datetime.strptime(entries[j], FMT)
                offset = int((t - t0).total_seconds()) + 7
                src = f["emissions"][entries[j]]
                source = src["channels/speaker"]
                validate(source, t, "V")
                save(folder / f"u{j}.f32", source[7 * RATE : 8 * RATE])
                crs, pos = track(src, t)
                for station in sites:
                    obj = f["recorders/Rec-" + station]
                    frame, g = track(obj, t0)
                    assert frame == crs
                    save(folder / f"x{j}{station}.f64", np.r_[pos[7], g[offset]], False)
                    serials = set()
                    for ch, c in enumerate(CHANNELS):
                        if (j, station, ch) in ABSENT:
                            assert c not in obj["channels"]
                            continue
                        sensor = obj["channels"][c]
                        validate(sensor, t0, "Pa")
                        serial = sensor.attrs["hydrophone_serial_number"]
                        assert serial not in serials
                        serials.add(serial)
                        for step in range(3):
                            p = folder / f"p{j}{station}{ch}_{step}.f32"
                            if p.is_file():
                                assert p.stat().st_size == 400000
                                continue
                            idx = (offset + step) * RATE
                            save(p, sensor[idx : idx + RATE])
                print("Extended event", j, len(sites), "receivers", flush=True)


def digest(folder):
    names = [f"u{j}.f32" for j in range(129)]
    for j, v in sorted(VIEW.items()):
        for s in v:
            names.append(f"x{j}{s}.f64")
            names.extend(f"p{j}{s}{c}_{k}.f32" for c in available(j, s) for k in range(3))
    h = sha256()
    for name in names:
        b = (folder / name).read_bytes()
        assert len(b) == (400000 if name.endswith("f32") else 64)
        h.update(name.encode())
        h.update(b)
    return len(names), h.hexdigest()


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("transfer_data.py EXTERNAL [--fetch]")
    folder = Path(sys.argv[1]).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise SystemExit("Select external storage")
    if sys.argv[2:] == ["--fetch"]:
        fetch(folder)
    print(*digest(folder))
