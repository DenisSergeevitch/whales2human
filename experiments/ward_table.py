"""Read a local plain-text copy of Ward et al. (2012), Table 1, E451.

Input is the table in row order. Output is a new TSV for ten_minutes.py.
See experiments/README.md, Ten-minute coverage, for source links.
"""
import argparse
import hashlib
from pathlib import Path
import re


# Match the three fields needed for the count test. Skip the site and clock.
ROW = re.compile(
    r"\b(sw[0-9]{2}_[0-9]{3}[a-z]?)\s+(?:GM|E)\s+"
    r"[0-9]{1,2}\s+[A-Za-z]+\s+[0-9]{4}\s+[0-9]{4}\s+"
    r"([0-9]+)\s+([0-9]+)\b"
)
SHA256 = "9ae9a6c1c52178d37287df69b993cb51d508b63b5efb7d03f3e4c178ba88f7a4"


def extract(text):
    rows = ROW.findall(text)
    if len(rows) != 31:
        raise ValueError(f"found {len(rows)} rows, expected 31. Check the E451 selection and text order.")
    data = "".join(f"{tag}\t{n}\t{v}\n" for tag, n, v in rows).encode("ascii")
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("rows differ from the pinned transcription. Check all three fields and order.")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    content = extract(args.source.read_text(encoding="utf-8"))
    with args.output.open("xb") as dest:
        dest.write(content)
    print("31 rows verified", SHA256)
