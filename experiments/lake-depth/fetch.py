"""Fetch just eight HDF5 members from ETH's CC BY 4.0 Lake Zurich archive.

Uses Python 3.10+ and curl with HTTP Range. Usage: python fetch.py PRIVATE_DIR
Existing complete files are verified. Interrupted range downloads can resume.
"""

import argparse
import hashlib
import io
from pathlib import Path
import re
import struct
import subprocess
import zipfile
import zlib


SOURCE = "https://zenodo.org/api/records/7886409/files/2022-01-27--{}m.zip/content"
INDEX = {
    2: (6003344318, "27854403fd93542c93dfd6c14472acbf458fe19c6ea5517a8c2bfebaace300c2"),
    4: (5998090719, "6158b69d9d5fecaf8feb6f65ad8d45cf9d142ecb74bd81e54af350829d5c77a4"),
}
STOPS = (9, 12, 15, 20)
HDF_BYTES = 301525890
TAIL = 16384
CHUNK = 2**20


class Tail(io.BytesIO):
    """Map the last 16 KiB onto the original ZIP64 offsets for zipfile."""

    def __init__(self, data, size):
        super().__init__(data)
        self.base = size - len(data)

    def tell(self):
        return self.base + super().tell()

    def seek(self, offset, whence=0):
        return self.base + super().seek(offset if whence else offset - self.base, whence)


def get(path, depth, start, length):
    """One bounded range. Check HTTP 206 before allowing the data into cache."""
    if path.exists():
        if path.stat().st_size != length:
            raise ValueError(path)
        return
    size = INDEX[depth][0]
    current = path.with_suffix(".partial")
    attempt = path.with_suffix(".chunk")
    headers = path.with_suffix(".headers")
    done = current.stat().st_size if current.exists() else 0
    if done < length:
        lo, hi = start + done, start + length - 1
        result = subprocess.run([
            "curl", "--silent", "--show-error", "--fail", "--location",
            "--proto", "=https", "--proto-redir", "=https",
            "--range", f"{lo}-{hi}", "--connect-timeout", "30",
            "--max-filesize", str(length - done), "--speed-time", "60",
            "--speed-limit", "4096", "--dump-header", str(headers),
            "--output", str(attempt), SOURCE.format(depth),
        ])
        hdr = headers.read_text(encoding="latin1")
        matches = re.findall(r"(?im)^content-range: bytes (\d+)-(\d+)/(\d+)\s*$", hdr)
        status = re.findall(r"(?im)^HTTP/\S+ (\d+)", hdr)
        if not (status and status[-1] == "206" and matches
                and tuple(map(int, matches[-1])) == (lo, hi, size)):
            raise ValueError(f"{path.name}: server did not confirm range {lo}-{hi}")
        if attempt.exists() and attempt.stat().st_size <= length - done:
            with current.open("ab") as out, attempt.open("rb") as src:
                for data in iter(lambda: src.read(CHUNK), b""):
                    out.write(data)
            attempt.unlink()
        result.check_returncode()
    if current.stat().st_size != length:
        raise ValueError(f"Interrupted download for {path.name}. Run again.")
    current.rename(path)


def index(root, depth, local_only=False):
    size, digest = INDEX[depth]
    path = root / f"index-{depth}.bin"
    if not local_only:
        get(path, depth, size - TAIL, TAIL)
    tail = path.read_bytes()
    if hashlib.sha256(tail).hexdigest() != digest:
        raise ValueError(f"Unexpected directory for {depth} m")
    with zipfile.ZipFile(Tail(tail, size)) as archive:
        rows = archive.infolist()
    if len(rows) != 28:
        raise ValueError("Unexpected member count")
    for stop in STOPS:
        info = rows[stop]
        if not (re.fullmatch(rf"2022-01-27--{depth}m/2022-01-27--\d\d-\d\d-\d\d--{stop:02d}--{depth}m.h5",
                             info.filename)
                and info.compress_type == 8 and info.flag_bits == 0
                and info.file_size == HDF_BYTES
                and rows[stop + 1].header_offset == info.header_offset + 76 + info.compress_size):
            raise ValueError(info.filename)
    return rows


def verify(path, info):
    crc, digest = 0, hashlib.sha256()
    with path.open("rb") as fh:
        for data in iter(lambda: fh.read(CHUNK), b""):
            crc = zlib.crc32(data, crc)
            digest.update(data)
    if path.stat().st_size != HDF_BYTES or crc != info.CRC:
        raise ValueError(f"Wrong size or CRC for {path.name}")
    return digest.hexdigest()


def inflate(member, dest, info):
    tmp = dest.with_suffix(".hdf-part")
    with member.open("rb") as fh, tmp.open("wb") as out:
        header = struct.unpack("<4s5H3I2H", fh.read(30))
        if not (header[0] == b"PK\x03\x04" and header[2:4] == (0, 8)
                and header[6:] == (info.CRC, info.compress_size, HDF_BYTES, 46, 0)
                and fh.read(46).decode("ascii") == info.filename):
            raise ValueError(f"Unexpected local header for {dest.name}")
        obj = zlib.decompressobj(wbits=-15)
        for data in iter(lambda: fh.read(CHUNK), b""):
            out.write(obj.decompress(data, HDF_BYTES - out.tell() + 1))
            if out.tell() > HDF_BYTES or obj.unconsumed_tail or obj.unused_data:
                raise ValueError(f"Unexpected compressed stream for {dest.name}")
        if not obj.eof:
            raise ValueError(f"Truncated stream for {dest.name}")
    digest = verify(tmp, info)
    tmp.rename(dest)
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--stop", type=int, choices=STOPS)
    parser.add_argument("--depth", type=int, choices=INDEX)
    args = parser.parse_args()
    root = args.directory
    root.mkdir(exist_ok=True, parents=True)
    rows = {d: index(root, d) for d in INDEX if args.depth in (d, None)}
    for stop in STOPS:
        if args.stop not in (stop, None):
            continue
        for depth in rows:
            info = rows[depth][stop]
            dest = root / Path(info.filename).name
            if dest.is_file():
                digest = verify(dest, info)
            else:
                member = dest.with_suffix(".deflate")
                print(f"Getting {dest.name}", flush=True)
                get(member, depth, info.header_offset, 76 + info.compress_size)
                digest = inflate(member, dest, info)
            print(digest, dest.name, flush=True)


if __name__ == "__main__":
    main()
