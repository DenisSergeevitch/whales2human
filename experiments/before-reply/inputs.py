"""Verify inputs outside the checkout. Only --fetch makes network requests."""

import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
MAIN = "bb56b4a61e8d980ad4442bc2e46e80929b56fbca"
FIRST = "8bedd7235c7cbd3095cbc891e59659e2e784725c"
SECOND = "44b7b30d7ac3db26bac46beec5f5adcc5cdc6f91"
EXCLUSION = "a7ecc1e81d772ec81523d00e0d119ab014491470"
GITHUB = "https://raw.githubusercontent.com/"
RELEASE = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
NOAA = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"
DEPLOY = (
    "BLE2018-384",
    "SAV2018-509",
    "HAT2018-501",
    "BLE2019-705",
    "SAV2019-679",
    "HAT2019-378",
)
HEIGHT = {"BLE2018-384": 868, "BLE2019-705": 868, "SAV2018-509": 790}
BUZZ = "raw/experiments/whale-buzzes/buzzes.csv"


def external(path):
    p = Path(path).resolve()
    root = HERE.parent.parent if HERE.parent.name == "experiments" else HERE
    if p.is_relative_to(root):
        raise ValueError("Choose a directory outside the checkout")
    return p


def table(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        return list(csv.DictReader(f))


def save(name, rows):
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with name.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def link(k):
    if k == "protected.csv":
        return (
            GITHUB + f"sergey-nechaev/whales2human/{EXCLUSION}/experiments/coda-answer/rows.csv"
        )
    if k in (BUZZ, "revised.csv"):
        return GITHUB + f"lemonleks/whales2human/{FIRST if k == BUZZ else SECOND}/" + BUZZ[4:]
    if k.startswith("raw/experiments/whale-minutes/"):
        return GITHUB + f"DenisSergeevitch/whales2human/{MAIN}/" + k[4:]
    if k.startswith("raw/clicks/"):
        return RELEASE + Path(k).name
    m = re.fullmatch(r"raw/sound/([A-Z]{3}\d{4}-\d{3})_(\d{8}T\d{6}Z)\.flac", k)
    if not m or m[1] not in HEIGHT:
        raise ValueError("unknown input")
    site, number = m[1][:3].lower(), m[1][-3:]
    return NOAA + f"{site}/adeon_{site}_amar{number}.1-2-3-4.16/audio/AMAR{number}.{m[2]}.flac"


def get(k, dest, expected):
    # The #3198 file is used solely for its first two columns. Save only the mask.
    raw = subprocess.run(
        [
            "curl",
            "-q",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--connect-timeout",
            "15",
            "--max-time",
            "240",
            "--retry",
            "2",
            "--max-filesize",
            "100000000",
            link(k),
        ],
        capture_output=True,
    )
    if raw.returncode:
        raise RuntimeError(f"Failed to fetch {k}, curl {raw.returncode}. Re-run to resume.")
    content = raw.stdout
    if k == "protected.csv":
        header, *rows = content.splitlines()
        keys = {b",".join(s.split(b",", 2)[:2]) for s in rows}
        if (
            not header.startswith(b"recorder,recording,")
            or len(rows) != 802
            or len(keys) != 335
        ):
            raise ValueError("unexpected exclusion table")
        content = b"recorder,recording\n" + b"\n".join(sorted(keys)) + b"\n"
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"Version changed: {k}")
    with dest.open("xb") as out:
        out.write(content)


def verify(path, fetch=False):
    root = external(path)
    if fetch:
        root.mkdir(parents=True, exist_ok=True)
    pins = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        h, k = line.split()
        if (
            not re.fullmatch("[0-9a-f]{64}", h)
            or k in pins
            or ".." in Path(k).parts
            or not re.fullmatch(r"[a-zA-Z0-9_./-]+", k)
        ):
            raise ValueError("invalid input manifest")
        link(k)
        pins[k] = h
        dest = root / k
        if not dest.resolve().is_relative_to(root) or dest.is_symlink():
            raise ValueError("path escapes input root")
        if not dest.exists() and fetch:
            dest.parent.mkdir(exist_ok=True, parents=True)
            get(k, dest, h)
        if not dest.is_file() or digest(dest) != h:
            raise ValueError(f"Missing or changed input: {k}")
    if len(pins) != 74:
        raise ValueError("incomplete manifest")
    print("Verified 74 pinned inputs including 56 four-channel recordings.", flush=True)
    return root


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument(
        "--fetch",
        action="store_true",
        help="download missing public data to this external folder",
    )
    options = cli.parse_args()
    verify(options.data, options.fetch)
