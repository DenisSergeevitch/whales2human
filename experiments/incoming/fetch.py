"""Fetch the 13 T-688 input files into an external directory using curl."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files"
TABLE = ("https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/"
         "aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv")
TAGS = ["106a", "114b", "119b", "061b", "078a", "085a", "090b", "097a", "100b", "103a", "115b", "134a"]
CURL = ["curl", "-q", "-fsSL", "--proto", "=https", "--retry", "3"]


def read(url):
    return json.loads(subprocess.check_output([*CURL, url]))


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected digest for {path.name}")


def main(root):
    if root.is_relative_to(HERE.parents[1]):
        raise ValueError("Choose a data directory outside the repository")
    root.mkdir(exist_ok=True, parents=True)
    pins = {"retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
    for line in (HERE.parent / "translator/sensors.sha256").read_text().splitlines():
        digest, name = line.split()
        if name[5:9] in TAGS:
            pins[name] = digest
    if len(pins) != 13:
        raise ValueError("Check the S06 manifest")
    ids = {}
    for name, digest in pins.items():
        dest = root / name
        if not dest.exists():
            url = TABLE
            if name != "retag.csv":
                if not ids:
                    files = read(f"{API}?folder_id=root&version=2")
                    ids = {f["filename"]: f["id"] for f in files}
                url = read(f"{API}/{ids[name]}/file_downloaded?version=2")["url"]
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                part = Path(tmp) / name
                if subprocess.call([*CURL, "-o", str(part), url]):
                    raise OSError(f"Download failed for {name}")
                verify(part, digest)
                dest.hardlink_to(part)
        verify(dest, digest)
        print("Verified", name, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
