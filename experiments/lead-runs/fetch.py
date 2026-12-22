"""Fetch explicitly selected public research material, checking bytes before use."""

import argparse
import csv
import re
import struct
import subprocess
import zlib
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEND = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
HF = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"


def manifest(a):
    return list(csv.reader((HERE / a).read_text().splitlines(), delimiter="\t"))


def download(url, cap, extra=()):
    cmd = [
        "curl",
        "--fail",
        "--location",
        "--silent",
        "--show-error",
        "--max-filesize",
        str(cap),
        "--max-time",
        "200",
        "--retry",
        "2",
        "--proto",
        "=https",
        *extra,
        "--",
        url,
    ]
    return subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout


def obtain(job, *, download=download):
    dest, digest, url, specific = job
    if dest.is_file():
        if sha256(dest.read_bytes()).hexdigest() == digest:
            return
        raise ValueError("Keep original, use a clean input directory for " + dest.name)
    if specific:
        size, i, j = map(int, specific)
        try:
            piece = download(MEND, j - i + 1, ("--range", f"{i}-{j}"))
            if (
                len(piece) != j - i + 1
                or piece[:4] != b"PK\x03\x04"
                or piece[8:10] != b"\x08\x00"
            ):
                raise ValueError("changed zip")
            n, m = struct.unpack_from("<HH", piece, 26)
            if not piece[30 : 30 + n].endswith(dest.name.encode()):
                raise ValueError("wrong entry")
            data = zlib.decompressobj(-15).decompress(piece[30 + n + m :], size + 1)
            if sha256(data).hexdigest() != digest:
                raise ValueError("changed archive")
        except (ValueError, zlib.error, subprocess.CalledProcessError):
            # The central directory or storage order of the ZIP can change.
            data = download(url, size)
    else:
        data = download(url, 30_000_000)
    if sha256(data).hexdigest() != digest:
        raise ValueError("wrong checksum: " + dest.name)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open("xb") as f:
        f.write(data)
    print("verified", dest.name, flush=True)


def jobs(root, which):
    if "tables" in which:
        for key, digest, name, url in manifest("inputs.tsv"):
            if key not in {"S01", "S19A", "S04"} or Path(name).parent != Path(key):
                raise ValueError(name)
            if not url.startswith(
                (
                    "https://raw.githubusercontent.com/",
                    "https://drive.usercontent.google.com/",
                )
            ):
                raise ValueError(key)
            yield (root / name, digest, url, None)
    if "sensors" in which:
        for name, digest, size, i, j, url in manifest("motion.tsv"):
            if not re.fullmatch(
                r"sw1[456]_[0-9]{3}[abc]prh1[03]\.mat", name
            ) or not url.startswith(
                "https://data.mendeley.com/public-files/datasets/msvscjgtfp/"
            ):
                raise ValueError(name)
            yield (root / "S06" / name, digest, url, (size, i, j))
    if "more" in which:
        yield (
            root / "S01/DominicaCodas.csv",
            "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
            "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv",
            None,
        )
    if "may" in which:
        for key, digest, name, url in manifest("may-mono.tsv"):
            if key != "S04" or not re.fullmatch(
                r"S04/sw140b_Coda_[123][0-9]\.flac", name
            ):
                raise ValueError(name)
            if not url.startswith("https://drive.usercontent.google.com/download?"):
                raise ValueError(name)
            yield (root / name, digest, url, None)
    for dataset, file in [("audio", "clips.sha256"), ("more", "more.sha256")]:
        if dataset not in which:
            continue
        for line in (HERE / file).read_text().splitlines():
            digest, name = line.split()
            if not re.fullmatch(r"S07/[0-9]{1,4}\.wav", name):
                raise ValueError(name)
            yield (root / name, digest, HF + Path(name).name, None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument(
        "sets", nargs="+", choices=["tables", "sensors", "audio", "may", "more"]
    )
    args = p.parse_args()
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(obtain, jobs(args.root, args.sets)))
