"""Check the supplied copies by default. Download missing public files only with --get."""

import argparse
import csv
import hashlib
import os
import re
import subprocess
from pathlib import Path
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
PIN = "06a595ec4cd609d4605910b4bf386fbc994e1578991a8061e2a704f0af0d3a78"


def inventory():
    table = (HERE / "inputs.tsv").read_bytes()
    if hashlib.sha256(table).hexdigest() != PIN:
        raise ValueError("Unexpected input list")
    ranges = {}
    for line in (HERE / "ranges.manifest").read_text().splitlines():
        file, total, generation, lo, hi, _, _, digest = line.split()
        if file in ranges:
            raise ValueError("Duplicate range")
        ranges[file] = (total, generation, lo, hi, digest)
    rows = []
    for row in csv.DictReader(table.decode().splitlines(), delimiter="\t"):
        path = Path(row["path"])
        url, _, spec = row["source"].partition("#range=")
        size = int(row["size"])
        if path.is_absolute() or ".." in path.parts or not url.startswith("https://"):
            raise ValueError(path)
        total = None
        if path.parent.name == "ridges":
            total, generation, lo, hi, digest = ranges.pop(path.name)
            if (
                not url.endswith("?generation=" + generation)
                or spec != f"{lo}-{hi}"
                or row["sha256"] != digest
                or size != int(hi) - int(lo) + 1
                or not 0 <= int(lo) <= int(hi) < int(total)
            ):
                raise ValueError(path)
        elif spec:
            raise ValueError(path)
        rows.append((path, size, row["sha256"], url, spec, total))
    if ranges or len({r[0] for r in rows}) != len(rows):
        raise ValueError("Incomplete or duplicate range list")
    return rows


def check(file, size, digest):
    with file.open("rb") as stream:
        if file.stat().st_size != size or hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"{file.name} does not match the recorded size and SHA-256")


def acquire(root, row, online):
    name, size, digest, url, spec, total = row
    file = root / name
    if file.exists() or not online:
        check(file, size, digest)
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=file.parent) as tmp:
        cmd = [
            "curl",
            "-q",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--retry",
            "3",
            "--max-time",
            "3600",
            "--connect-timeout",
            "30",
            "--max-filesize",
            str(size),
            "--dump-header",
            "-",
            "--output",
            tmp.name,
        ]
        if spec:
            cmd += ["--range", spec]
        headers = subprocess.check_output([*cmd, url]).decode("latin1")
        if spec:
            reported = re.findall(r"^Content-Range:[ \t]*(\S+ \S+)", headers, flags=re.IGNORECASE | re.MULTILINE)
            if not reported or reported[-1].lower() != f"bytes {spec}/{total}":
                raise ValueError(f"Bad range response for {name}")
        check(Path(tmp.name), size, digest)
        os.link(tmp.name, file)  # Atomic and refuses to replace an existing file.
    print("downloaded and verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("subset", choices=("tables", "headers", "mbarc", "example", "all"))
    parser.add_argument("--get", action="store_true", help="fetch missing inputs over HTTPS with curl")
    args = parser.parse_args()
    chosen = []
    for row in inventory():
        name = row[0]
        if (
            args.subset == "all"
            or (args.subset == "example" and name.parent.name == "mauritius")
            or (args.subset in ("tables", "headers", "mbarc") and name.parent.name == "data")
            or (args.subset == "mbarc" and name.parent.name == "ridges")
            or (args.subset == "headers" and name.name.endswith("-head.bin"))
        ):
            chosen.append(row)
    for row in chosen:
        acquire(args.folder, row, args.get)
    print("verified files and bytes", len(chosen), sum(x[1] for x in chosen))
