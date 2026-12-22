"""Fetch T-289's article and three verified members of the S06 v2 archive."""

import argparse
import struct
import subprocess
import zlib
from hashlib import sha256
from pathlib import Path

PAPER = "https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf"
ZIP = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
# Start and end bytes in the versioned ZIP, including the local header.
FILES = [
    ("calf.pdf", 0, 0, "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"),
    (
        "sw16_115bprh10.mat",
        773866438,
        785302192,
        "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    ),
    (
        "sw16_115aprh10.mat",
        1064377699,
        1109479990,
        "e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d",
    ),
    (
        "sw16_133bprh13.mat",
        977426384,
        1025820057,
        "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
    ),
]


def download(start, end, name):
    cmd = ["curl", "-fsSL", "--proto", "=https", "--max-time", "240", "--retry", "3"]
    if not end:
        return subprocess.check_output(cmd + ["--max-filesize", "3000000", PAPER])
    block = subprocess.check_output(
        cmd + ["--range", f"{start}-{end}", "--max-filesize", str(end - start + 1), ZIP]
    )
    n, m = struct.unpack_from("<HH", block, 26)
    if block[:4] != b"PK\x03\x04" or not block[30 : 30 + n].endswith(name.encode()):
        raise ValueError("archive changed, use the original v2 files")
    return zlib.decompressobj(-15).decompress(block[30 + n + m :], 54_000_000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    root = parser.parse_args().out
    root.mkdir(exist_ok=True, parents=True)
    for name, start, end, digest in FILES:
        target = root / name
        data = target.read_bytes() if target.exists() else download(start, end, name)
        if sha256(data).hexdigest() != digest:
            raise ValueError("wrong checksum for " + name)
        if not target.exists():
            with target.open("xb") as f:
                f.write(data)
        print("verified", name, flush=True)
