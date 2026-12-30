"""Extract only the five specified time intervals from local WhaleSonic releases."""

from pathlib import Path
import hashlib
import sys
import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
RELEASES = {
    "D28": ("2023-12-28--17-08-10--01-16-10", 240),
    "D15": ("2023-12-15--21-24-43--00-50-34", 120),
    "J11": ("2024-01-11--08-00-48--04-35-27", 120),
    "D29": ("2023-12-29--17-12-53--01-55-12", 90),
    "J01": ("2024-01-01--17-01-42--00-25-39", 90),
}


def blocks(root, name, seconds):
    assert root.attrs["recording"] == name and root.attrs["sample_rate_hz"] == 100000
    for site, depth in zip("ABCD", (10.2, 19.1, 19.4, 9.6)):
        rec = root["recorders"]["Rec-" + site]
        assert abs(float(rec.attrs["array_depth_m"]) - depth) < 1e-5
        for side in ("A", "B", "C", "Top"):
            channel = rec["channels"]["Tetra-" + side]
            assert channel.attrs["sample_rate"] == 100000 and channel.attrs["signal_unit"] == "Pa"
            assert channel.attrs["start_time"] == root.attrs["start_time"]
            length = seconds * 100000
            array = channel[:length].astype("<f4")
            assert array.shape == (length,) and np.isfinite(array).all()
            suffix = "" if side == "A" else "-" + side
            yield f"Rec-{site}{suffix}.npy", array


def convert(source, dest):
    pins = {
        k: v for v, k in (r.split() for r in (HERE / "samples.sha256").read_text().splitlines())
    }
    assert len(pins) == 80
    dest.mkdir()
    for code, (stem, seconds) in RELEASES.items():
        (dest / code).mkdir()
        with h5py.File(source / (stem + ".hdf5"), "r") as root:
            for leaf, array in blocks(root, stem, seconds):
                key = code + "/" + leaf
                assert hashlib.sha256(array.view("u1")).hexdigest() == pins.pop(key), key
                np.save(dest / key, array, allow_pickle=False)
    assert not pins
    print("80 arrays verified")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Run python3 -IB extract.py HDF5_FOLDER NEW_ARRAY_FOLDER")
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
