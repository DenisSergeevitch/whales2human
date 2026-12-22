"""Get the credited original files and verify their hashes outside the checkout."""

import argparse
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def fetch(row):
    sha, rel, url = row.split("\t")
    p = args.directory / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    data = (
        p.read_bytes()
        if p.exists()
        else subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "90", url])
    )
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Check original archive or existing file for {rel}")
    if not p.exists():
        p.write_bytes(data)
    return rel


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--challenge", action="store_true", help="fetch only the three challenge CSVs"
    )
    args = parser.parse_args()
    rows = Path(__file__).with_name("onset-sources.tsv").read_text().splitlines()
    if args.challenge:
        rows = [r for r in rows if r.split("\t")[1].endswith(".csv")]
    else:
        rows = [r for r in rows if r.split("\t")[1] != "birth.csv"]
    with ThreadPoolExecutor(4) as pool:
        print(len(list(pool.map(fetch, rows))), "verified files")
