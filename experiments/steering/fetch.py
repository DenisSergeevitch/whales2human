import csv
import hashlib
import io
import struct
import zipfile
import zlib
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
repo = Path(__file__).resolve().parents[1]


def get(url, *options):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--proto", "=https", *options, url])


def save(name, url, digest):
    path = root / name
    data = path.read_bytes() if path.exists() else (get(url) if url else sensor(Path(name).name))
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(name, flush=True)


with (repo / "lead-runs/inputs.tsv").open() as stream:
    for key, digest, name, url in csv.reader(stream, delimiter="\t"):
        if key in {"S01", "S19A"}:
            save(name if key == "S01" else url.split("/")[-1], url, digest)

archive = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
tail = get(archive, "-r", "-65536", "-D", "-")
start = int(tail.lower().split(b"content-range: bytes ")[-1].split(b"-")[0])
with zipfile.ZipFile(io.BytesIO(tail[-65536:])) as directory:
    entries = {Path(z.filename).name: z for z in directory.infolist()}


def sensor(name):
    entry = entries[name]
    pos = start + entry.header_offset
    raw = get(archive, "-r", f"{pos}-{pos + entry.compress_size + 1023}")
    if raw[:4] != b"PK\x03\x04":
        raise ValueError("Unexpected zip header")
    offset = 30 + sum(struct.unpack_from("<HH", raw, 26))
    return zlib.decompress(raw[offset:offset + entry.compress_size], -15)


for line in (repo / "inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    if name.startswith("S06/") and name[9:13] in {"119a", "119b", "078a", "078c", "090a", "090b"}:
        save(name, None, digest)
