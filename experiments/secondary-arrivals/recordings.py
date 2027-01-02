"""Recover the selected clocks and sample ranges, then compare two FLAC decoders."""

import argparse
import calendar
import csv
import hashlib
import io
import struct
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

import av
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent

FS = 200_000
MS = 200


@dataclass(frozen=True)
class Sector:
    t: int
    utc: int  # milliseconds
    size: int


@dataclass(frozen=True)
class Header:
    info: bytes
    sectors: tuple
    points: tuple


def parse_harp(d):
    assert d[:8] == b"riffharp"
    (n,) = struct.unpack_from("<H", d, 48)
    total = 0
    sectors = []
    for j in range(n):
        stamp = struct.unpack_from("<6BH4I", d, 68 + 32 * j)
        year, month, day, h, m, s, ms, _, size, _, rate = stamp
        assert rate == FS and size > 0 and size % 2 == 0 and 0 <= ms < 1000
        utc = 1000 * calendar.timegm((2000 + year, month, day, h, m, s)) + ms
        sectors.append(Sector(total, utc, size // 2))
        total += size // 2
    return tuple(sectors)


def parse_header(b, file_length):
    if b[:4] != b"fLaC":
        raise ValueError("FLAC signature")
    p = 4
    info = seeks = sectors = None
    while True:
        tag = b[p]
        n = int.from_bytes(b[p + 1 : p + 4], "big")
        d = b[p + 4 : p + 4 + n]
        p += 4 + n
        if not len(d) == n:
            raise ValueError("header range too short")
        if tag & 127 == 0:
            assert info is None and len(d) == 34
            info = d
        elif tag & 127 == 3:
            assert seeks is None
            seeks = [(t, u) for t, u, _ in struct.iter_unpack(">QQH", d) if t != 2**64 - 1]
        elif tag & 127 == 2 and d[:8] == b"riffharp":
            assert sectors is None
            sectors = parse_harp(d)
        if tag & 128:
            break
    assert info and seeks and sectors and seeks[0] == (0, 0)
    bits = int.from_bytes(info[10:18], "big")
    count = bits % (1 << 36)
    assert bits >> 44 == FS and (bits >> 36) & 255 == 15  # mono, signed 16-bit
    assert count == sum(x.size for x in sectors)
    points = tuple((t, p + u) for t, u in seeks) + ((count, file_length),)
    assert all(a < c and b < d for (a, b), (c, d) in pairwise(points))
    return Header(info, sectors, points)


@dataclass(frozen=True)
class Part:
    name: str
    size: int
    generation: int
    lo: int
    hi: int
    start: int
    stop: int
    digest: str

    def load(self, folder):
        b = (folder / self.name).read_bytes()
        if len(b) != self.hi - self.lo + 1 or hashlib.sha256(b).hexdigest() != self.digest:
            raise ValueError(f"{self.name} failed range check")
        return b

    def wrapper(self, h):
        # The encoded FLAC frames are unmodified. Substitute a minimal STREAMINFO
        # with just the decoded length changed and no checksum for the whole file.
        n = self.stop - self.start
        assert 0 < n < 1 << 36
        info = bytearray(h.info)
        info[13] = info[13] & 240 | n >> 32
        info[14:18] = (n % (1 << 32)).to_bytes(4, "big")
        info[18:34] = bytes(16)
        return b"fLaC\x80\x00\x00\x22" + info

    def pcm(self, h, folder):
        return io.BytesIO(self.wrapper(h) + self.load(folder))


@dataclass(frozen=True)
class Unit:
    part: Part
    header: Header
    key: str


def samples(unit, folder):
    part = unit.part
    with sf.SoundFile(part.pcm(unit.header, folder)) as f:
        assert f.samplerate == FS and f.channels == 1 and f.subtype == "PCM_16"
        assert len(f) == part.stop - part.start
        # The original frame numbers are absolute. No seeking within a subfile.
        y = f.read(len(f), dtype="int16")
    assert len(y) == part.stop - part.start
    return y


def decoders(unit, folder, *, both):
    y = samples(unit, folder)
    n = len(y)
    a = hashlib.sha256(y.astype("<i2", copy=False)).hexdigest()
    del y
    if both:
        src = unit.part.pcm(unit.header, folder)
        second = hashlib.sha256()
        m = 0
        with av.open(src, format="flac") as stream:
            for frame in stream.decode(audio=0):
                assert frame.sample_rate == FS
                x = frame.to_ndarray()
                assert x.dtype == np.int16 and x.shape == (1, frame.samples)
                second.update(x.astype("<i2", copy=False).tobytes())
                m += x.size
        assert m == n and second.hexdigest() == a
    return n, a


PINS = {
    "development": "88055dbb1d2af7835c6363a5eb42eb763d5cdd26d6c9bcb12942e7811fd26edc",
    "full-tracks": "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46",
    "processed": "a11a0e297b354e25c11abe1894af269ef23517f1dedfce6883915f2a711eb104",
    "wave2-processed": "723912d839419f62d820ece0a928c40ed38b96c0a23fcbbe8446eac56fcd97b3",
    "wave3-processed": "db0a6c1b07e84875906dd7c680bf01687a3154732e7ea714df5aa07d58dba3f4",
}


def table(root, name):
    b = (root / ("harp-calls.csv" if name == "development" else f"dual-{name}.tsv")).read_bytes()
    if hashlib.sha256(b).hexdigest() != PINS[name]:
        raise ValueError(f"{name} changed")
    return csv.DictReader(io.StringIO(b.decode("utf-8-sig")), delimiter="," if name == "development" else "\t")


@dataclass(frozen=True)
class Block:
    ocean: str
    week: str
    day: str
    station: str
    key: str
    size: int
    md5: str
    number: int
    utc: str
    index: int
    pairs: int

    @property
    def group(self):
        return self.ocean, self.week

    @property
    def rank(self):
        return -self.pairs, self.key.split("/")[-1], self.number, self.index


def choose(blocks):
    best = {}
    for b in blocks:
        if b.group not in best or b.rank < best[b.group].rank:
            best[b.group] = b
    return [best[k] for k in sorted(best)]


def inventory(root):
    stages = {}
    for name in ("processed", "wave2-processed", "wave3-processed"):
        for r in table(root, name):
            key = (r["deployment"], r["file_name"])
            assert key not in stages and not r["error"]
            stages[key] = r
    blocks = []
    for r in table(root, "full-tracks"):
        row = stages[r["deployment"], r["file_name"]]
        for col in ("ocean", "iso_week", "date_utc", "file_sha256"):
            assert r[col] == row[col]
        assert row["gcs_object"].endswith("/" + r["file_name"])
        assert int(r["block_idx"]) < int(row["n_blocks"])
        blocks.append(
            Block(
                r["ocean"],
                r["iso_week"],
                r["date_utc"],
                r["deployment"],
                row["gcs_object"],
                int(row["size_bytes"]),
                row["gcs_md5"],
                int(r["block_idx"]),
                r["block_utc"],
                int(r["track_idx"]),
                int(r["n_pairs"]),
            )
        )
    past = list(table(root, "development"))
    assert not {r["deployment"] for r in past} & {q.station for q in blocks}
    assert not {r["key"] for r in past} & {q.key for q in blocks}
    # The source day identifies a file. Region 40 begins after midnight UTC.
    development = {datetime.fromtimestamp(float(r["clock"]), UTC).date() for r in past}
    chosen = choose(blocks)
    dates = [datetime.fromisoformat(x.utc).date() for x in chosen]
    assert len(set(dates)) == len(chosen)
    assert not development.intersection(dates)
    assert all(day.strftime("%G-W%V") == x.week for day, x in zip(dates, chosen, strict=True))
    return stages, blocks


def roster(root):
    stages, blocks = inventory(root)
    rows = choose(blocks)
    print(
        "available files tracks and distinct usable files", len(stages), len(blocks), len({z.key for z in blocks})
    )
    print("weeks", sorted(Counter(x.ocean for x in rows).items()), "deployments", len({x.station for x in rows}))
    print("index ocean week day deployment block start selected_track pairs bytes md5 key")
    for j, x in enumerate(rows):
        print(
            f"{j:02d}", x.ocean, x.week, x.day, x.station, x.number, x.utc, x.index, x.pairs, x.size, x.md5, x.key
        )


@dataclass(frozen=True)
class Section:
    start: int
    stop: int
    stamp: str


def pieces(head, slack=0):
    before = None
    for part in head.sectors:
        if before is None:
            start = part
        elif abs(1000 * (part.utc - before.utc) - 5 * before.size) > slack:
            yield start, before.t + before.size
            start = part
        before = part
    if before is not None:
        yield start, before.t + before.size


def spans(head):
    # The source merged sector edges differing by <=2 s when defining block IDs.
    # This reproduces the numbering, not the clock used for pressure analysis.
    for a, end in pieces(head, 2_000_000):
        pos = a.t
        while end - pos >= 90 * FS:
            stop = min(end, pos + 300 * FS)
            stamp = datetime.fromtimestamp(a.utc / 1000 + (pos - a.t) / FS, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            yield Section(pos, stop, stamp)
            pos = stop


def locate(head, item):
    part = list(spans(head))[item.number]
    if part.stamp != item.utc:
        raise ValueError(f"{item.key} clock {part.stamp} vs {item.utc}")
    # Re-split continuous pieces at every clock mismatch even below two seconds.
    pieces_in = []
    for a, end in pieces(head):
        lo, hi = max(a.t, part.start), min(end, part.stop)
        if hi > lo:
            pieces_in.append((lo, hi))
    assert sum(t - s for s, t in pieces_in) == part.stop - part.start
    return part, tuple(pieces_in)


def bounds(head, part):
    blocks = [i for i, ((a, _), (b, _)) in enumerate(pairwise(head.points)) if a < part.stop and b > part.start]
    i, j = min(blocks), max(blocks) + 1
    assert head.points[i][0] <= part.start < part.stop <= head.points[j][0]
    return i, j


def blocks(root, folder):
    rows = choose(inventory(root)[1])
    print("week index block time nominal-start stop, verified continuous spans, frame ids")
    for j, item in enumerate(rows):
        info = parse_header(pins()[f"{j:02d}-head.bin"].load(folder), item.size)
        selected, cuts = locate(info, item)
        print(
            item.week,
            j,
            item.number,
            selected.stamp,
            selected.start,
            selected.stop,
            *cuts,
            *bounds(info, selected),
        )


PIN = "f6b671b76cc83129af20edcb623a789bc360f71021d2ca1a016b54f2ca5feb60"


def pins():
    raw = (HERE / "ranges.manifest").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("span list changed")
    result = {}
    for line in raw.decode().splitlines():
        name, *digits, digest = line.split()
        assert name not in result and "/" not in name
        result[name] = Part(name, *map(int, digits), digest)
    return result


def units(root, folder):
    rows = choose(inventory(root)[1])
    index = pins()
    for i, item in enumerate(rows):
        meta = index.pop(f"{i:02d}-head.bin")
        assert item.size == meta.size
        header = parse_header(meta.load(folder), item.size)
        chosen, continuous = locate(header, item)
        j, k = bounds(header, chosen)
        part = index.pop(f"{i:02d}-{j:03d}-{k:03d}.part")
        assert part.generation == meta.generation and part.size == meta.size
        assert header.points[j] == (part.start, part.lo)
        assert header.points[k] == (part.stop, part.hi + 1)
        yield item, Unit(part, header, item.key), continuous
    assert not index


def sound(dirs):
    raw = 0
    used = 0
    files = 0
    for item, unit, pieces in units(*dirs):
        n, digest = decoders(unit, dirs[1], both=True)
        amount = sum(b - a for a, b in pieces)
        files += 1
        raw += n
        used += amount
        print(unit.part.name, item.ocean, item.week, n, amount, len(pieces), digest, flush=True)
    print("verified independent decoders files samples retained seconds", files, raw, used, used / FS)


def folders():
    parser = argparse.ArgumentParser(description="Paths to the input tables and pinned FLAC ranges")
    parser.add_argument("tables", type=Path)
    parser.add_argument("ranges", type=Path)
    args = parser.parse_args()
    return args.tables, args.ranges


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("roster", "blocks", "sound"))
    parser.add_argument("tables", type=Path)
    parser.add_argument("ranges", type=Path, nargs="?")
    args = parser.parse_args()
    if args.step == "roster":
        roster(args.tables)
    elif not args.ranges:
        parser.error("blocks and sound require the directory of FLAC ranges")
    elif args.step == "blocks":
        blocks(args.tables, args.ranges)
    else:
        sound((args.tables, args.ranges))
