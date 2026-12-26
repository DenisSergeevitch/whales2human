
"""Pinned inputs shared by the two implementations; no event logic."""
import csv
import hashlib
import io
import math
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FILES = {
    "sw14_106a": "2014-04-16", "sw14_114b": "2014-04-24", "sw14_119b": "2014-04-29",
    "sw15_061b": "2015-03-02", "sw15_078a": "2015-03-19", "sw15_085a": "2015-03-26",
    "sw15_090b": "2015-03-31", "sw15_097a": "2015-04-07", "sw15_100b": "2015-04-10",
    "sw16_103a": "2016-04-12", "sw16_115b": "2016-04-24", "sw16_134a": "2016-05-13",
}
OVERLAP = {"sw14_119b", "sw15_061b", "sw15_078a", "sw15_090b"}

sys.path.insert(0, str(ROOT / "tools"))
from s06 import END, FAULTS, STAYS


def blob(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode()


def verify(path, expected):
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"{path.name}: SHA-256 mismatch ({actual}, expected {expected})")


def depth_inputs(folder):
    deployments = {
        row["tag"]: (int(row["on_whale_s"]), int(row["off_whale_s"]))
        for row in csv.DictReader(io.StringIO(blob("experiments/behaviour-labels/deployments.csv")))
        if row["tag"] in FILES
    }
    digests = {name.split("/")[-1]: digest for digest, name in
               (line.split() for line in blob("experiments/inputs.sha256").splitlines() if line.strip())}
    for tag in FILES:
        name = tag + ("prh13.mat" if tag == "sw16_134a" else "prh10.mat")
        path = folder / name
        verify(path, digests[name])
        data = loadmat(path, variable_names=["p", "fs"])
        depth = data["p"].ravel().astype(float)
        fs = float(data["fs"].item())
        on, off = deployments[tag]
        if tag in STAYS:
            raise ValueError(f"{tag}: needs an explicit missing-interval rule")
        yield tag, depth, fs, on, min(off, END[tag]), FAULTS.get(tag, ())


def number(field):
    try:
        return float(field)
    except (TypeError, ValueError):
        return math.nan


def read_listings(path):
    verify(path, RETAG_HASH)
    tag_names = {"sw" + tag[5:]: tag for tag in FILES}
    listings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = tag_names.get(row["Tag"])
            if tag is None or not row["Focal"].startswith("0"):
                continue
            start = number(row["TsTo"])
            duration = number(row["Duration"])
            if math.isfinite(start):
                end = start + duration if math.isfinite(duration) and duration > 0 else math.inf
                listings[tag].append((start, end))
    return listings
