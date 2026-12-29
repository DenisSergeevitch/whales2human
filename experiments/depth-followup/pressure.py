"""Read only S06 pressure, checking the catalogue and exact range digests."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
TAGS = "119b 078b 078c 090a 090b 091a 091b".split()
HOST = "https://elsevier.digitalcommonsdata.com"
CATALOG = HOST + "/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"


def require(ok, item):
    if not ok:
        raise ValueError(item)


def get(url, start, end, size):
    with tempfile.NamedTemporaryFile() as headers:
        data = subprocess.check_output([
            "curl", "-fsSL", "--retry", "2", "--range", f"{start}-{end}",
            "--max-filesize", str(end-start+1), "-D", headers.name, url
        ])
        headers.seek(0)
        require(f"content-range: bytes {start}-{end}/{size}" in headers.read().decode().lower(),
                "unexpected range")
    require(len(data) == end-start+1, "short range")
    return data


def download(folder):
    files = json.loads(subprocess.check_output(["curl", "-fsSL", "--retry", "2", CATALOG]))
    pins = (HERE.parent / "listing-share/inputs.sha256").read_text().splitlines()
    expected = (HERE / "pressure.sha256").read_text().splitlines()
    folder.mkdir(exist_ok=True)
    for tag in TAGS:
        name = ("sw14_" if tag == "119b" else "sw15_") + tag + "prh10.mat"
        entry, = [f for f in files if f["filename"] == name]
        meta = entry["content_details"]
        require(meta["sha256_hash"] + "  " + name in pins, name)
        dest = folder / (tag + ".bin")
        if not dest.exists():
            url = HOST + "/public-files/datasets/msvscjgtfp/files/" + entry["id"] + "/file_downloaded"
            head = get(url, 0, 183, meta["size"])
            n = struct.unpack_from("<I", head, 160)[0]
            require(head[126:128] == b"IM" and head[172:176] == b"p\0\0\0"
                    and struct.unpack_from("<II", head, 176) == (9, n*8), name)
            raw = get(url, 184, 183+n*8, meta["size"])
            dest.write_bytes(head+raw)
        data = dest.read_bytes()
        line = f"{hashlib.sha256(data).hexdigest()} {len(data)} {tag}"
        require(line in expected, f"{tag} range mismatch")
        print(line, flush=True)


if __name__ == "__main__":
    download(Path(sys.argv[1]))
