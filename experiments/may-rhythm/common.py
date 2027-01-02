"""Input integrity and small deterministic reports. Use Python 3.12."""

import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    name: h for h, name in (x.split() for x in (HERE / "inputs.sha256").read_text().splitlines())
}


def pinned(directory, name):
    path = directory / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Unexpected version of {name}")
    return path


def table(out, name, rows, columns=None):
    out.mkdir(exist_ok=True, parents=True)
    with (out / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, fieldnames=columns or list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)
