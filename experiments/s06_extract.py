"""Copy selected S06 tag files out of the Mendeley v2 dataset zip without downloading the audio.

Mendeley's public API serves the whole dataset as one zip (about 3.0 GB, mostly audio)
through a short-lived signed link. This reads only the zip directory and the named
members with HTTP range requests, then checks each file's SHA-256 against the
dataset's own file listing. Uses curl for the API redirect and the standard library
for everything else. Writes only into OUTDIR.

    python -I experiments/s06_extract.py "$D/S06" sw15_091aprh10.mat sw16_103aprh10.mat
"""
import hashlib
import io
import json
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ZIP_API = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
LIST_API = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"


def curl(args):
    return subprocess.run(["curl", "-fsS", *args], check=True, capture_output=True, text=True).stdout


def signed_url():
    url = curl(["-o", "/dev/null", "-w", "%{redirect_url}", ZIP_API]).strip()
    if not url.startswith("https://"):
        raise SystemExit("Mendeley did not return a download link")
    return url


class RangeReader(io.RawIOBase):
    """Seekable read-only view of a remote file through HTTP range requests."""

    def __init__(self):
        self.url, self.pos = signed_url(), 0
        self.size = int(self._open(0, 0).headers["Content-Range"].split("/")[1])

    def _open(self, start, end):
        for _ in range(3):
            req = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}"})
            try:
                return urllib.request.urlopen(req)
            except urllib.error.HTTPError as err:
                if err.code not in (400, 403):  # the signed link lasts about five minutes
                    raise
                self.url = signed_url()
        raise SystemExit("range request kept failing")

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def readinto(self, buf):
        if self.pos >= self.size or not len(buf):
            return 0
        with self._open(self.pos, min(self.pos + len(buf), self.size) - 1) as r:
            data = r.read()
        buf[:len(data)] = data
        self.pos += len(data)
        return len(data)


def main(outdir, names):
    listing = {f["filename"]: f["content_details"]["sha256_hash"] for f in json.loads(curl([LIST_API]))}
    archive = zipfile.ZipFile(io.BufferedReader(RangeReader(), buffer_size=8 << 20))
    members = {Path(i.filename).name: i for i in archive.infolist()}
    for name in names:
        target = Path(outdir) / name
        digest = hashlib.sha256()
        with archive.open(members[name]) as src, open(target, "wb") as dst:
            while chunk := src.read(4 << 20):
                digest.update(chunk)
                dst.write(chunk)
        ok = digest.hexdigest() == listing[name]
        print("ok" if ok else "SHA-256 MISMATCH", name, flush=True)
        if not ok:
            target.unlink()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2:])
