"""Audit T-2847 reef exposures using only FLAC metadata."""
import hashlib
import re
import subprocess
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = HERE.parent / "dive-call-search/reef-files.txt"
CACHE = HERE / "headers.tsv"
HZ = 48000
HOUR = 3600 * HZ
DAY = 24 * HOUR


def fetch(name):
    _, site, dep, *_ = name.lower().split("_")
    url = ("https://storage.googleapis.com/noaa-passive-bioacoustic/"
           f"sanctsound/audio/{site}/sanctsound_{site}_{dep}/audio/{name}")
    data = subprocess.check_output(["curl", "-fsS", "--retry", "3", "--max-time",
                                    "30", "-r", "0-41", "--max-filesize", "42", url])
    if len(data) != 42 or data[:4] != b"fLaC" or data[4] & 127 or data[5:8] != b"\0\0\x22":
        raise ValueError(name)
    info = int.from_bytes(data[18:26], "big")
    count = info % (1 << 36)
    if info >> 44 != HZ or not count:
        raise ValueError(name)
    return f"{name}\t{count}\t{hashlib.sha256(data).hexdigest()}\n"


def inputs():
    assert hashlib.sha256(FILES.read_bytes()).hexdigest() == (
        "b08297c098d305b60742565d37ee27103707442b5a16c0b0531cde2d4de670bb")
    names = sorted(FILES.read_text().splitlines())
    assert len(set(names)) == len(names) == 100
    if "--fetch" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            table = "".join(pool.map(fetch, names))
        if not CACHE.exists():
            CACHE.write_text(table)
        elif CACHE.read_text() != table:
            raise ValueError("Archive changed")
    assert hashlib.sha256(CACHE.read_bytes()).hexdigest() == (
        "2cd81a035c3b7e11950e03879142265af51b8ccd5fa0ef7724076426a015fd1a")
    rows = [line.split() for line in CACHE.read_text().splitlines()]
    assert [r[0] for r in rows] == names
    return {name: int(n) for name, n, digest in rows}


def dates(windows):
    return {day for spans in windows.values() for a, b in spans
            for day in range(a // DAY, (b - 1) // DAY + 1)}


def exposure(label, windows):
    samples = sum(b - a for spans in windows.values() for a, b in spans)
    ranks = [r * samples // (100 * HOUR) + 1 for r in (1, 7)] if samples else []
    print(label, len(windows), len(dates(windows)), f"{samples / HOUR:.5f}", ranks)


def audit(files):
    tune, test = {}, {}
    for name, n in files.items():
        key = re.search(r'_(20\d{6}|\d{6})(?=T|\d{6})', name)[1]
        stamp = name.split("_")[-1].split(".")[0]
        fmt = "%Y%m%dT%H%M%SZ" if stamp.endswith("Z") else "%y%m%d%H%M%S"
        start = datetime.strptime(stamp, fmt)
        assert start.year >= 2000
        a = start.toordinal() * DAY + (start.hour * 3600 + start.minute * 60 + start.second) * HZ
        if zlib.crc32(key.encode()) % 2:
            tail = n % (300 * HZ)
            test[name] = [(a, a + n - (tail if tail < HZ else 0))]
        else:
            spans = [(3600, 5400)]
            if len(tune) < 4:
                spans.append((600, 900))
            tune[name] = [(a + x * HZ, a + min(n, y * HZ)) for x, y in spans if x * HZ < n]

    print("all hours", sum(files.values()) / HOUR)
    exposure("tuning including background", tune)
    exposure("test", test)
    overlap = dates(tune) & dates(test)
    print("shared", [datetime.fromordinal(d).date().isoformat() for d in sorted(overlap)])
    simultaneous = 0
    clean = {}
    for name, spans in test.items():
        if dates({name: spans}) & overlap:
            print("drop", name)
        else:
            clean[name] = spans
        for intervals in tune.values():
            for a, b in spans:
                for c, d in intervals:
                    simultaneous += max(0, min(b, d) - max(a, c))
    print("pair seconds", simultaneous / HZ)
    exposure("date clean", clean)
    deployments = {tuple(k.split("_")[1:3]) for k in tune}
    exposure("deployment clean", {k: v for k, v in test.items()
                                  if tuple(k.split("_")[1:3]) not in deployments})
    for site in sorted({k.split("_")[1] for k in test}):
        exposure("omit " + site, {k: v for k, v in test.items() if k.split("_")[1] != site})


if __name__ == "__main__":
    files = inputs()
    audit(files)
    print("explicit Z only")
    audit({k: v for k, v in files.items() if k.endswith("Z.flac")})
