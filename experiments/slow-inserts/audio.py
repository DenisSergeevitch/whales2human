"""Fetch only the planned byte ranges. Keep PCM outside the repository."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import struct
import sys
import time
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import HERE, read, sample

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = 16000
RATE = FS * 12
LEDGER = {x["recording"]: x for x in read("sha256") if x["recording"].startswith("AMAR511.2022")}


def span(row):
    t = int(row["a"])
    return t - 125, t + 45


def part(url, i, j, size):
    for attempt in range(4):
        try:
            req = Request(url, headers={"Range": f"bytes={i}-{j-1}"})
            with urlopen(req, timeout=90) as res:
                if res.status != 206 or res.headers["Content-Range"] != f"bytes {i}-{j-1}/{size}":
                    raise ValueError((url, res.status, res.headers["Content-Range"], size))
                data = res.read()
                if len(data) != j - i:
                    raise OSError("incomplete transfer")
                return data
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def get(folder, row, fetch=False):
    k = row["recording"]
    src = LEDGER[k]
    size = int(src["bytes"])
    file = folder / (k + ".pcm")
    t0, t1 = span(row)
    i, j = 72 + t0 * RATE, 72 + t1 * RATE
    if fetch and not file.exists():
        url = BASE + src["file"]
        head = part(url, 0, 72, size)
        if (head[:4] != b"RIFF" or head[8:16] != b"WAVEfmt " or
                struct.unpack_from("<HHIIHH", head, 20) != (1, 4, FS, RATE, 12, 24) or
                head[64:68] != b"data" or int.from_bytes(head[68:], "little") < j - 72):
            raise ValueError((k, head.hex()))
        data = part(url, i, j, size)
        file.write_bytes(data)
    data = file.read_bytes()
    receipt = f"{sha256(data).hexdigest()}  {k}.pcm"
    if len(data) != j-i:
        raise ValueError(file)
    if (HERE / "ranges.sha256").is_file():
        if receipt not in (HERE / "ranges.sha256").read_text().splitlines():
            raise ValueError("range changed: " + k)
    elif not fetch:
        raise ValueError("missing range receipts")
    return receipt if fetch else data


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise ValueError("choose a cache outside this repository")
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for result in pool.map(lambda r: get(folder, r, True), sample()):
            print(result, flush=True)
