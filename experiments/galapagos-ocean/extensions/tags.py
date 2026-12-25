"""Read only the 23 required members from the public S06 v2 deposit."""

import io
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile

from collect import HERE, base, require

ZIP_URL = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"


def chunk(begin, end):
    # No signed redirect URLs are persisted.
    out = subprocess.check_output(
        [
            "curl",
            "-fsSL",
            "--proto",
            "=https",
            "--max-filesize",
            str(1024 + end - begin),
            "--max-time",
            "240",
            "--retry",
            "2",
            "--range",
            f"{begin}-{end}",
            "-D",
            "-",
            ZIP_URL,
        ]
    )
    while out.startswith(b"HTTP/"):
        header, sep, out = out.partition(b"\r\n\r\n")
        require(sep, "HTTP headers")
    m = re.search(rb"content-range: bytes (\d+)-(\d+)/(\d+)", header, re.IGNORECASE)
    require(
        m and int(m[1]) == begin and int(m[2]) == end and len(out) == end - begin + 1,
        "Expected a byte range. Supply local tag files instead.",
    )
    return out, int(m[3])


class Remote(io.RawIOBase):
    """Small seekable window over the range-capable archive for zipfile."""

    def __init__(self):
        self.pos = 0
        _, self.size = chunk(0, 0)
        self.prefetch(max(0, self.size - 100000), self.size - 1)

    def prefetch(self, begin, end):
        self.start = begin
        self.data, total = chunk(begin, end)
        require(total == self.size, "Archive changed")

    def seekable(self):
        return True

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def read(self, n=-1):
        end = self.size if n < 0 else min(self.pos + n, self.size)
        if self.pos >= end:
            return b""
        require(
            self.start <= self.pos and end <= self.start + len(self.data),
            "Unexpected ZIP member layout",
        )
        data = self.data[self.pos - self.start : end - self.start]
        self.pos = end
        return data


def prepare_tags(root, fetch=False):
    refs = {
        name: sha
        for sha, name in (r.split() for r in (HERE / "tags.sha256").read_text().splitlines())
    }
    missing = [name for name in refs if not (root / name).exists()]
    if missing and fetch:
        root.mkdir(parents=True, exist_ok=True)
        stream = Remote()
        with ZipFile(stream) as z:
            for name in missing:
                (info,) = [v for v in z.infolist() if Path(v.filename).name == name]
                require(
                    info.file_size < 80_000_000 and info.compress_size < 80_000_000,
                    "Unexpected size",
                )
                stream.prefetch(
                    info.header_offset,
                    min(stream.size - 1, info.header_offset + info.compress_size + 4096),
                )
                data = z.read(info)
                require(base.digest(data) == refs[name], name)
                (root / name).write_bytes(data)
                print("Verified", name, flush=True)
    for name, sha in refs.items():
        require(base.digest((root / name).read_bytes()) == sha, name)
    return sorted(refs)
