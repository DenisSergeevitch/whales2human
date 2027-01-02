"""Read verified primitive S2648R v1 columns. Offsets from #2648 and #3404."""

import csv
import gzip
import hashlib
import itertools
import math
import struct
from collections import defaultdict
from pathlib import Path

GROUPS = (
    "199a 199b 199c",
    "182a 182b",
    "186a 186b",
    "244a 245a",
    "255b 255c",
    "259a 259b",
)
TAGS = {
    f"sw{year}_{tag}"
    for year, group in zip(("05", "17", "17", "19", "19", "19"), GROUPS)
    for tag in group.split()
}


def checked(path, expected):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong version of {Path(path).name}")


def read(path):
    flags = Path(__file__).resolve().parents[1] / "tagged-course/norway/headings.csv.gz"
    checked(flags, "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b")
    checked(path, "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9")

    def vector(start, count, kind="d"):
        if struct.unpack_from(">I", data, start - base + 4)[0] != count:
            raise ValueError("wrong vector size")
        return struct.unpack_from(f">{count}{kind}", data, start - base + 8)

    def strings(start, count):
        pos = start - base + 8
        for _ in range(count):
            key, size = struct.unpack_from(">Ii", data, pos)
            if key & 255 != 9 or not -1 <= size <= 65535:
                raise ValueError("unexpected string")
            pos += 8
            yield data[pos : pos + max(0, size)].decode("latin1")
            pos += max(0, size)

    with gzip.open(path) as f:
        base, n = 177151528, 37301
        f.seek(base)
        data = f.read(190000000 - base)
        names = strings(177450028, n)
        minutes, origins = defaultdict(list), {}
        stopped = set()
        cols = (vector(k, n) for k in (177151536, 178084153, 179277817, 185290117))
        with gzip.open(flags, "rt") as inp:
            for tag, utc, sec, depth, audit, row in zip(
                names, *cols, csv.DictReader(inp), strict=True
            ):
                if row["tag"] != tag:
                    raise ValueError("sonar row")
                if tag not in TAGS:
                    continue
                origins.setdefault(tag, []).append(utc - sec)
                if row["sonar"] != "no" or row["session"] != "Baseline":
                    stopped.add(tag)
                minutes[tag[-4:]].append(
                    (round(utc * 1000), depth, audit == 1 and tag not in stopped)
                )

        base, n = 527381899, 53567
        f.seek(base)
        data = f.read(534988661 - base)
        offset = data.index(struct.pack(">II", 16, 44), 16 + 4 * n)
        levels = list(strings(base + offset, 44))
        events = defaultdict(list)
        columns = (vector(k, n) for k in (527596981, 528025525, 528454145))
        for i, sec, utc, dur, label in zip(
            vector(527381907, n, "i"), *columns, strings(528882689, n)
        ):
            tag = levels[i - 1]
            if (
                tag not in TAGS
                or label not in ("RC", "BUZZ", "BUZZ?")
                or not (math.isfinite(dur) and dur > 0)
            ):
                continue
            t = origins[tag][0] + sec
            if not abs(utc - t) <= 1:
                raise ValueError(f"{tag} event clock")
            events[tag[-4:]].append((round(t * 1000), round((t + dur) * 1000), label))
    for tag in TAGS:
        if not max(origins[tag]) - min(origins[tag]) < 0.001:
            raise ValueError(f"{tag} minute clock")
        m = minutes[tag[-4:]]
        if any(v[0] - u[0] != 60000 for u, v in itertools.pairwise(m)):
            raise ValueError(f"{tag} minute grid")
    return minutes, events
