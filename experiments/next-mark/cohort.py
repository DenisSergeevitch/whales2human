"""Read S429C and build the single, outcome-independent benchmark cohort."""

import calendar
import hashlib
import re
import shlex
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Generator, Iterator, Sequence
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import BinaryIO, NamedTuple

TICKS = 10**13
HASH_SCALE = 2**64
HORIZONS = (0, 5, 10)
INPUTS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
TAG = re.compile(rb"[a-z]{2}(\d{2})_(\d{3})[a-z]+", re.ASCII)
SECONDS = re.compile(rb"\d+(?:\.\d{1,13})?")


class BenchmarkError(ValueError):
    """An error safe to report without showing source values or paths."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise BenchmarkError(message)


class Deployment(NamedTuple):
    region: str
    day: date


class Anchor(NamedTuple):
    tag: bytes
    t: int
    intervals: tuple[int, ...]
    p2: int
    u: int
    w: int


class Day(NamedTuple):
    day: str
    site: str
    anchors: list[Anchor]
    lower: int

    @property
    def upper(self) -> int:
        return len(self.anchors) - self.lower

    @property
    def eligible(self) -> bool:
        return len(self.anchors) >= 30 and min(self.lower, self.upper) >= 8


type Series = dict[bytes, list[int]]


@contextmanager
def checked_input(path: Path, name: str) -> Generator[BinaryIO, None, None]:
    with path.open("rb") as stream:
        observed = hashlib.file_digest(stream, "sha256").hexdigest()
        require(observed == INPUTS[name], f"input SHA-256 mismatch: {name}")
        stream.seek(0)
        yield stream


def read_inputs(cues: Path, tags: Path) -> tuple[dict[bytes, Deployment], Series, dict[str, str]]:
    with checked_input(cues, "clall.txt") as cue_stream, checked_input(tags, "ListOfTagsUsed.txt") as tag_stream:
        metadata, series = read_metadata_and_series(cue_stream, tag_stream)
    return metadata, series, INPUTS.copy()


def read_metadata_and_series(cues: BinaryIO, tags: BinaryIO) -> tuple[dict[bytes, Deployment], Series]:
    metadata: dict[bytes, Deployment] = {}
    header = ["tag", "location", "year", "sex", "duration", "nclicks", "crate", "ddc"]
    require(shlex.split(next(tags).decode("ascii")) == header, "unexpected metadata header")
    for index, line in enumerate(tags, 1):
        row = shlex.split(line.decode("ascii"))
        require(len(row) == 9 and row[0] == str(index), "invalid metadata row")
        tag, region, year_text = row[1].encode("ascii"), row[2], row[3]
        match = TAG.fullmatch(tag)
        if match is None or tag in metadata or not region or region == "NA":
            raise BenchmarkError("invalid or duplicate deployment metadata")
        year, doy = int(year_text), int(match[2])
        require(year_text[-2:].encode("ascii") == match[1], "deployment year mismatch")
        require(1 <= doy <= 365 + calendar.isleap(year), "invalid deployment day")
        metadata[tag] = Deployment(region, date(year, 1, 1) + timedelta(days=doy - 1))

    series: defaultdict[bytes, list[int]] = defaultdict(list)
    observed_tags = set()
    require(next(cues).split() == [b'"sss"', b'"tag"', b'"z"'], "unexpected cue header")
    for line in cues:
        _, seconds, quoted_tag, _ = line.split()
        tag = quoted_tag[1:-1]
        t = ticks(seconds)
        observed_tags.add(tag)
        if tag in metadata and metadata[tag].region != "Dominica":
            series[tag].append(t)
    require(metadata.keys() <= observed_tags, "deployment missing from cue file")
    for values in series.values():
        # Sort and compact in place rather than building another full copy.
        values.sort()
        end = 0
        for value in values:
            if end == 0 or value != values[end - 1]:
                values[end] = value
                end += 1
        del values[end:]
    return metadata, dict(series)


def ticks(seconds: bytes) -> int:
    require(SECONDS.fullmatch(seconds) is not None, "invalid sss")
    whole, dot, decimal = seconds.partition(b".")
    return int(whole) * TICKS + (int(decimal.ljust(13, b"0")) if dot else 0)


def draw(label: bytes, tag: bytes, ordinal: int) -> int:
    key = b"|".join((label, tag, str(ordinal).encode("ascii")))
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big")


def select(tag: bytes, times: Sequence[int]) -> Iterator[Anchor]:
    i, ordinal = 6, 0
    while i < len(times):
        intervals = tuple(times[j] - times[j - 1] for j in range(i - 5, i + 1))
        lo, hi = min(intervals), max(intervals)
        if 10 * lo >= 3 * TICKS and 2 * hi <= 3 * TICKS:
            middle = sorted(intervals)
            p2 = middle[2] + middle[3]  # 2P in ticks
            if 200 * lo >= 85 * p2 and 200 * hi <= 115 * p2:
                ordinal += 1
                t = times[i]
                yield Anchor(tag, t, intervals, p2, draw(b"clock1", tag, ordinal), draw(b"dummy", tag, ordinal))
                i = bisect_left(times, t + 30 * TICKS, lo=i + 1)
                continue
        i += 1


def phase(anchor: Anchor, delay: int) -> tuple[int, int, int]:
    # Offset from t in ticks has denominator 2*HASH_SCALE; F has denominator den.
    off = delay * TICKS * 2 * HASH_SCALE + anchor.u * anchor.p2
    den = anchor.p2 * HASH_SCALE
    return off, den - off % den, den


def outcome(times: Sequence[int], t: int, off: int, den: int) -> tuple[float, int]:
    """Clipped Y and first true indicator index (10 if none), from the same exact fraction."""
    i = bisect_right(times, t + off // (2 * HASH_SCALE))
    num = (times[i] - t) * 2 * HASH_SCALE - off if i < len(times) else den
    if num >= den:
        return 1.0, 10
    # q=.1,...,.9 are inclusive; component 9 means strictly before 1.
    return num / den, min(9, (10 * num + den - 1) // den - 1)


def select_days(metadata: dict[bytes, Deployment], series: Series) -> list[Day]:
    groups: defaultdict[Deployment, list[Anchor]] = defaultdict(list)
    for tag, times in sorted(series.items()):
        groups[metadata[tag]].extend(select(tag, times))
    sites = {r: f"R{i:02}" for i, r in enumerate(sorted({d.region for d in groups}), 1)}
    days = []
    for i, (deployment, anchors) in enumerate(sorted(groups.items()), 1):
        lower = sum(2 * f < den for _, f, den in (phase(a, 5) for a in anchors))
        days.append(Day(f"D{i:03}", sites[deployment.region], anchors, lower))
    return days


def coverage_passes(eligible: Sequence[Day]) -> bool:
    counts = Counter(d.site for d in eligible)
    return len(eligible) >= 20 and sum(n >= 6 for n in counts.values()) >= 2
