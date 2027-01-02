"""Rebuild counts from NOAA, one file at a time. No audio written to disk."""
import argparse
import csv
import hashlib
import io
import sys
import time
import urllib.request
from pathlib import Path

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe import FS, GULF, HERE, analyze, rows

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/"
PINS = {
    GULF / "inputs.csv": "fe46be6af7ffec29698a7605a431e2f1da1c757eed6d171cd68e69b8f9b69ce6",
    GULF / "tracks.py": "adc2ef867226d3c52d46b81164323d09a1a93e6ffd06c786d4a168df1337455b",
    GULF / "vla.py": "736d3a86baea32120766a22d522fbcd7151f9b6a51f8aaf32d4076d14cb07f74",
    HERE.parent / "ends-sound.csv": "37e31a8d5c212240bec0edea39e92428d0854c1e1ad001bb3d22311bc903a540",
    HERE.parent / "review-moments.csv": "2495da3705174347988fff1fdaf9b03e45d9f073ae65a4927ef69286c0dde499",
}


class Remote(io.RawIOBase):
    """Like joint-silence/noise.py Far, with range and object checks for each block."""
    def __init__(self, row):
        self.url = URL + row["file"]
        self.size, self.etag = int(row["bytes"]), row["md5"]
        self.at, self.blocks, self.error = 0, {}, None

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = (0, self.at, self.size)[whence] + offset
        return self.at

    def block(self, start, end):
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={start}-{end}"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    if (r.status != 206 or r.headers["ETag"].strip('"') != self.etag
                            or r.headers["Content-Range"] != f"bytes {start}-{end}/{self.size}"):
                        raise ValueError(f"object changed: {self.url}")
                    data = r.read()
                    if len(data) != end - start + 1:
                        raise OSError("short read")
                    return data
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)

    def readinto(self, b):
        if self.at >= self.size or self.error:
            return 0
        size = 4 * 1024**2
        page, offset = divmod(self.at, size)
        if page not in self.blocks:
            try:
                self.blocks[page] = self.block(page*size, min((page+1)*size, self.size)-1)
            except Exception as exc:  # exceptions cannot cross libsndfile's C callback
                self.error = exc
                return 0
        data = self.blocks[page][offset:offset+len(b)]
        b[:len(data)] = data
        self.at += len(data)
        return len(data)


def replay(name, source):
    remote = Remote(source)
    try:
        with sf.SoundFile(remote) as f:
            if (f.samplerate, f.channels, f.subtype) != (FS, 4, "PCM_16"):
                raise ValueError(name)

            def read(at):
                f.seek(at * FS)
                x = f.read(60 * FS, dtype="float32")
                if x.shape != (60 * FS, 4) or remote.error:
                    raise ValueError((name, at))
                return x

            return analyze(name, read)
    finally:
        if remote.error:
            raise remote.error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", help="one file stem, default all 43")
    args = parser.parse_args()
    for path, digest in PINS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    sources = {Path(q["file"]).stem[5:]: q for q in rows(GULF / "inputs.csv")
               if "canyon/audio/" in q["file"]}
    files = sorted({q["file"] for q in rows(HERE.parent / "ends-sound.csv")})
    if args.file and args.file not in files:
        parser.error("unknown file")
    writer = None
    for name in ([args.file] if args.file else files):
        result = replay(name, sources[name])
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=result[0], lineterminator="\n")
            writer.writeheader()
        writer.writerows(result)
        sys.stdout.flush()


if __name__ == "__main__":
    main()
