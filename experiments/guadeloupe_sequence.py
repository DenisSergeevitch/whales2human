"""Independent post-plan check of a contributor's Guadeloupe sequence clue."""

from argparse import ArgumentParser
from pathlib import Path
import re
from struct import unpack_from
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guadeloupe_cuts import ROOT, RATE, filename, verify  # noqa:E402


def chunks(buf, start):
    while start + 8 <= len(buf):
        key, n = unpack_from("<4sI", buf, start)
        start += 8
        if start + n > len(buf) and key != b"data":
            raise ValueError("Header is truncated")
        yield key, n, buf[start : start + n]
        start += n + (n % 2)


def sequence(buf):
    if buf[:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("Expected RIFF WAVE")
    counts = []
    size = None
    for tag, n, part in chunks(buf, 12):
        if tag == b"LIST" and part[:4] == b"INFO":
            for sub, _, txt in chunks(part, 4):
                if sub == b"ICMT":
                    counts.extend(map(int, re.findall(rb"(\d+)\s*=\s*Seq #", txt)))
        elif tag == b"data":
            size = n
    if len(counts) != 1 or size != 3 * 60 * RATE:
        raise ValueError("Missing sample counter or unexpected PCM byte count")
    return counts[0]


def main(path):
    verify(path)
    with ZipFile(path) as z:
        nums = []
        for i in range(241):
            with z.open(ROOT + filename(i)) as f:
                nums.append(sequence(f.read(324)))
    print("First and last", nums[0], nums[-1])
    for k in (1, 11):
        diffs = [b - a for a, b in zip(nums, nums[k:])]
        print(k, "stride", k * 60 * RATE, "matches", diffs.count(k * 60 * RATE), "of", len(diffs))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    main(p.parse_args().archive)
