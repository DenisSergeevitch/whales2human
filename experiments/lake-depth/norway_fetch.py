"""Fetch only Rec-D and its index from Rychen et al., Zenodo 7886409.

Python 3.10+ and curl. Keep private files outside the repository.
Never replace an existing destination. Restart with the same directory
after interruption or give a new directory after a checksum mismatch.
"""
import argparse
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib

from norway_meta import DIGEST, IDX_DIGEST, NAME, sha

URL = "https://zenodo.org/api/records/7886409/files/Python.zip/content"
SIZE = 439358250
DIRECTORY = "6b7dd9a4822a44b3972ea6c79e9edd5c6ebe102f61e2ebfa9ef85d35d214ff16"
DATA = "ca36a1b93101c61d9ba6cc316f5d5138c6373993958069fbfec354feb9047194"
INDEX = "c4aeb14d2f7e14c4a0fca4738d15d9505b2a97988f91011d8b02f2d524116aa1"
MEMBERS = (
    (NAME, 7471967, 351015099, 814020085, 0x956A7FB7, "rec-d.zipfrag", DATA, DIGEST),
    (NAME+"_index", 358487155, 3465, 268587, 0x9C701155, "calindex.zipfrag", INDEX, IDX_DIGEST),
)


def check(path, size, digest):
    if not path.is_file() or path.stat().st_size != size or sha(path) != digest:
        raise ValueError(f"Unexpected size or digest for {path}")


def install(tmp, path):
    # Copy verified bytes into a new file. Never replace an existing one.
    with tmp.open("rb") as inp, path.open("xb") as out:
        shutil.copyfileobj(inp, out, 2**20)


def fetch(path, start, size, digest):
    if path.exists():
        check(path, size, digest)
        return
    end = start + size - 1
    with tempfile.TemporaryDirectory(dir=path.parent) as td:
        data, hdr = Path(td)/"data", Path(td)/"headers"
        subprocess.run([
            "curl", "--silent", "--show-error", "--fail", "--location",
            "--proto", "=https", "--proto-redir", "=https",
            "--range", f"{start}-{end}", "--connect-timeout", "30",
            "--max-filesize", str(size), "--speed-time", "60",
            "--speed-limit", "4096", "--dump-header", str(hdr),
            "--output", str(data), URL,
        ], check=True)
        headers = hdr.read_text(encoding="latin1")
        status = re.findall(r"(?im)^HTTP/\S+ (\d+)", headers)
        ranges = re.findall(r"(?im)^content-range: bytes (\d+)-(\d+)/(\d+)\s*$", headers)
        if not (status and status[-1] == "206" and ranges and
                tuple(map(int, ranges[-1])) == (start, end, SIZE)):
            raise ValueError("Unconfirmed range response")
        check(data, size, digest)
        install(data, path)


def unpack(root, archive, entry):
    name, start, compressed, size, crc, label, digest, result = entry
    info = archive.getinfo("Python/Speaker Calibration/" + name)
    # The ZIP reader sees the last 65536 bytes only. Its offsets
    # are relative to the beginning of that block.
    assert info.header_offset + SIZE - 65536 == start
    assert (info.compress_size, info.file_size, info.CRC) == (compressed, size, crc)
    assert (info.compress_type, info.flag_bits) == (8, 0)
    dest = root / name
    if not dest.exists():
        frag = root / label
        fetch(frag, start, compressed+30+len(info.filename), digest)
        with tempfile.TemporaryDirectory(dir=root) as td:
            tmp = Path(td) / "record"
            with frag.open("rb") as inp, tmp.open("wb") as dst:
                header = struct.unpack("<4s5H3I2H", inp.read(30))
                assert header[0] == b"PK\x03\x04" and header[2:4] == (0, 8)
                assert header[6:] == (crc, compressed, size, len(info.filename), 0)
                assert inp.read(header[9]).decode() == info.filename
                inflate = zlib.decompressobj(-15)
                actual = 0
                for raw in iter(lambda: inp.read(2**20), b""):
                    out = inflate.decompress(raw, size-dst.tell()+1)
                    assert not inflate.unused_data and not inflate.unconsumed_tail
                    actual = zlib.crc32(out, actual)
                    dst.write(out)
                    assert dst.tell() <= size
                assert inflate.eof and actual == crc
            check(tmp, size, result)
            install(tmp, dest)
    check(dest, size, result)
    print(name, size, f"{crc:08x}", result, flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_dir", type=Path)
    root = parser.parse_args().private_dir
    root.mkdir(parents=True, exist_ok=True)
    tail = root / "pyhead.bin"
    fetch(tail, SIZE-65536, 65536, DIRECTORY)
    with zipfile.ZipFile(tail) as archive:
        assert len(archive.infolist()) == 48
        for entry in MEMBERS:
            unpack(root, archive, entry)


if __name__ == "__main__":
    main()
