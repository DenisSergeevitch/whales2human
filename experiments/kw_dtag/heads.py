"""Fetch only the first N bytes of named .dtg files (HTTP Range) and print their header bytes.

Usage:
    python3 -I experiments/kw_dtag/heads.py OUT_DIR RECORD_ID FILE [FILE ...]

Saves OUT_DIR/<file>.head (first 4096 bytes, reused if present) and prints
the first 48 header bytes in hex. No audio is decoded. Standard library only.
"""
import os
import sys
import urllib.request

URL = "https://zenodo.org/api/records/{}/files/{}/content"
N = 4096


def head(out_dir, record, name):
    path = os.path.join(out_dir, name + ".head")
    if not os.path.exists(path):
        req = urllib.request.Request(URL.format(record, name), headers={"Range": f"bytes=0-{N - 1}"})
        with urllib.request.urlopen(req) as resp:
            data = resp.read(N)
        tmp = f"{path}.{os.getpid()}.part"
        with open(tmp, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    with open(path, "rb") as fh:
        return fh.read(N)


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    out_dir, record = argv[1], argv[2]
    os.makedirs(out_dir, exist_ok=True)
    for name in argv[3:]:
        b = head(out_dir, record, name)
        print(name, b[:48].hex())


if __name__ == "__main__":
    main(sys.argv)
