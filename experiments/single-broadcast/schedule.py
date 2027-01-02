"""Verify #4934 identities against the catalog without reading audio samples."""
import csv
from pathlib import Path
import sys

import h5py

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "layered-clock"))
from calibration_data import AudioReader


if __name__ == "__main__":
    with (ROOT / "drive-index/roster.tsv").open() as f:
        keys = [row["utc_key"] for row in csv.DictReader(f, delimiter="\t")]
    with AudioReader("emissions.hdf5") as stream, h5py.File(stream, "r") as src:
        actual = sorted(src["emissions"])
    if len(actual) != 180 or actual[129:] != keys[129:]:
        raise ValueError("UTC schedule mismatch")
    print("51 catalog keys match")
