"""Extract the UTC roster from five local WhaleSonic HDF5 files into a private folder."""

import csv
from datetime import datetime
import hashlib
from pathlib import Path
import sys

import h5py
import numpy as np


HERE = Path(__file__).resolve().parent
FILES = (
    ("2023-11-27--21-35-43--00-27-37", 78, 4, (78, 79, 80, 81)),
    ("2024-01-12--07-45-06--01-33-37", 129, 17, (129, 144, 145)),
    ("2024-01-12--09-40-29--01-18-54", 146, 17, (146, 161, 162)),
    ("2024-01-12--11-16-58--01-20-09", 163, 17, (163, 178, 179)),
)
CHANNELS = ("speaker", "hyd1", "hyd2", "hyd3", "hyd4")
UTC = "%Y-%m-%d--%H-%M-%S"
FS = 100000


def save(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Conflicting cuts for {path.name}")
    else:
        with path.open("xb") as f:
            f.write(data)
    return hashlib.sha256(data).hexdigest()


def position(node, time, tick):
    track = node["track"]
    assert datetime.fromisoformat(track.attrs["start_time"]) == time
    assert track.attrs["sample_rate"] == 1
    cols = ["x", "y", "depth"]
    assert all(track[k].attrs["unit"] == "m" for k in cols)
    return [track[k][tick + 7] for k in cols]


def cut(ds, t0, tick, unit, path):
    assert ds.dtype.str == "<f4" and ds.attrs["sample_rate"] == FS
    assert datetime.fromisoformat(ds.attrs["start_time"]) == t0
    assert ds.attrs["signal_unit"] == unit
    start = (tick + 7) * FS
    if unit == "V":
        assert ds.shape == (21 * FS,) and ds.chunks is None
        start_byte = ds.id.get_offset() + 4 * start
        blocks = f"{start_byte}:500000"
    else:
        assert ds.chunks == (FS,) and ds.compression == "gzip" and ds.shuffle and ds.fletcher32
        chunks = [ds.id.get_chunk_info_by_coord((a,)) for a in (start, start + FS)]
        assert all(b.filter_mask == 0 for b in chunks)
        blocks = ",".join(f"{b.byte_offset}:{b.size}" for b in chunks)
    values = ds[start:start + 125000]
    assert values.shape == (125000,) and np.isfinite(values).all()
    return blocks, save(path, values.astype("<f4").tobytes())


def extract(dest, opener):
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    dest = Path(dest).resolve()
    if dest.is_relative_to(HERE.parent) or any((q / ".git").exists() for q in (dest, *dest.parents)):
        raise ValueError("Choose an output directory outside the repository.")
    dest.mkdir(exist_ok=True, parents=True)
    slots = [i for _, _, _, chosen in FILES for i in chosen]
    report = []
    public = []
    name = "emissions.hdf5"
    with opener(name) as stream, h5py.File(stream, "r") as f:
        entries = list(f["emissions"])
        keys = sorted(entries)
        assert len(keys) == len(set(keys)) == 180
        assert hashlib.sha256(("\n".join(keys) + "\n").encode("ascii")).hexdigest() == (
            "e3569e72bcc68ceaad657ed4031d854a6d946a57879d1e6fe30fc65eaca17ffb"
        )
        print(f"{name}: 180 keys, native order chronological = {entries == keys}", flush=True)
        for i in slots:
            key = keys[i]
            t = datetime.strptime(key, UTC)
            public.append((i, key, entries.index(key)))
            for ch in CHANNELS:
                ds = f["emissions"][key]["channels"][ch]
                out = f"v{i}.{ch}.f32"
                blocks, sha = cut(ds, t, 0, "V", dest / out)
                report.append((out, name, i, key, blocks, sha))
            print("catalog", i, key, flush=True)
    for fn, first, n, chosen in FILES:
        name = "Recordings/" + fn + ".hdf5"
        t0 = datetime.strptime(fn[:20], UTC)
        with opener(name) as stream, h5py.File(stream, "r") as f:
            entries = list(f["emissions"])
            assert sorted(entries) == keys[first:first + n]
            if n == 17:
                # The source team's validation iterates the recording's own keys.
                assert entries == sorted(entries)
            print(f"{fn}: {n} keys, native order chronological = {entries == sorted(entries)}", flush=True)
            for i in chosen:
                key = keys[i]
                t = datetime.strptime(key, UTC)
                sec = int((t - t0).total_seconds())
                tx = f["emissions"][key]
                for ch in CHANNELS:
                    out = f"v{i}.{ch}.f32"
                    # Require identical cuts between the two exports.
                    blocks, sha = cut(tx["channels"][ch], t, 0, "V", dest / out)
                    report.append((out, name, i, key, blocks, sha))
                pos = [position(tx, t, 0)]
                for b in "ABCD":
                    rec = f["recorders/Rec-" + b]
                    out = f"p{i}.{b}.f32"
                    blocks, sha = cut(rec["channels/Tetra-Top"], t0, sec, "Pa", dest / out)
                    report.append((out, name, i, key, blocks, sha))
                    pos.append(position(rec, t0, sec))
                coords = np.asarray(pos, dtype="<f8")
                assert coords.shape == (5, 3) and np.isfinite(coords).all()
                out = f"x{i}.f64"
                sha = save(dest / out, coords.tobytes())
                report.append((out, name, i, key, "track", sha))
                print("recording", i, key, "same five voltages", flush=True)
    assert len(report) == 195
    with (dest / "cuts.tsv").open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("cut", "file", "utc_index", "key", "offset:size", "sha256"))
        writer.writerows(report)
    print("UTC, key, global iteration index")
    for row in public:
        print(*row)


if __name__ == "__main__":
    folder, destination = map(Path, sys.argv[1:])
    extract(destination, lambda name: (folder / name).open("rb"))
