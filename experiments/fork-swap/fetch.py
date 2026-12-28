"""Download the pinned dialogue file and only the MAT headers and p arrays."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE = "https://elsevier.digitalcommonsdata.com"
DATA = "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv"
SIZES = {"078a": 3489448, "085a": 3033128, "090b": 2889928}


def get(url, size, partial=False):
    flags = ["--range", f"0-{size - 1}"] if partial else []
    data = subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-filesize", str(size), *flags, url]
    )
    if partial and len(data) != size:
        raise ValueError("incomplete pressure range")
    return data


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    pins = (Path(__file__).resolve().parents[1] / "inputs.sha256").read_text()
    catalogue = json.loads(
        get(
            BASE + "/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2",
            2_000_000,
        )
    )
    text = get(DATA, 4_000_000)
    if hashlib.sha256(text).hexdigest() + "  S01/sperm-whale-dialogues.csv" not in pins:
        raise ValueError("dialogue version")
    with (folder / "dialogues.csv").open("xb") as f:
        f.write(text)
    for tag, n in SIZES.items():
        name = "sw15_" + tag + "prh10.mat"
        row = next(r for r in catalogue if r["filename"] == name)
        if row["content_details"]["sha256_hash"] + "  S06/" + name not in pins:
            raise ValueError(name)
        data = get(
            BASE
            + "/public-files/datasets/msvscjgtfp/files/"
            + row["id"]
            + "/file_downloaded",
            n,
            True,
        )
        with (folder / (tag + ".bin")).open("xb") as f:
            f.write(data)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
