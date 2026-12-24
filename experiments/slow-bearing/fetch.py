"""Fetch only the three public, compressed bearing tables from PR #2022."""
import hashlib
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
REV = "4d50028c10d57309427bfe077d294f4561830f4c"
URL = f"https://raw.githubusercontent.com/abarsegov/whales2human/{REV}/experiments/aeon/"


def main(dest):
    dest = dest.resolve()
    if ROOT.parents[1] in (dest, *dest.parents):
        raise SystemExit("Choose a data directory outside the repository.")
    dest.mkdir(parents=True, exist_ok=True)
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if not name.endswith(".csv.gz"):
            continue
        path = dest / name
        if path.exists():
            data = path.read_bytes()
        else:
            with urlopen(URL + name, timeout=60) as stream:
                data = stream.read(1_000_000)
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Unexpected input: {name}")
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(data)
        print("Verified", name)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
