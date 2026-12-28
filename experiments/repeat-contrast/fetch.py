"""Optional input refresh from two public pinned releases. No write outside input/."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

INPUT = Path.cwd() / "input"
URL = "https://raw.githubusercontent.com/"
FILES = {
    "S19A.csv": (
        "MaorAssayag/coda-sequences-relations-and-prediction/"
        "aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    "deployments.csv": (
        "DenisSergeevitch/whales2human/39b4fad55856672b039b23bdcdc8064568d7368f/"
        "experiments/behaviour-labels/deployments.csv",
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
}


def main():
    INPUT.mkdir(exist_ok=True)
    for name, (path, expected) in FILES.items():
        dest = INPUT / name
        if dest.exists():
            data = dest.read_bytes()
        else:
            with urlopen(URL + path, timeout=60) as response:
                data = response.read()
        if sha256(data).hexdigest() != expected:
            raise ValueError(f"{name}: wrong SHA-256, will not overwrite")
        if not dest.exists():
            with dest.open("xb") as f:
                f.write(data)
        print(name, len(data), expected)
