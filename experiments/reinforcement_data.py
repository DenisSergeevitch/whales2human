"""Read the pinned S01 dialogue and S06 tag files for the reinforcement study."""
from array import array
from collections import defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import struct
import sys
import zlib

MS = 10**6
SEC = 1000*MS
STEP = SEC//10
DATES = {"103":"2016-04-12", "106":"2014-04-16", "114":"2014-04-24", "119":"2014-04-29",
         "061":"2015-03-02", "078":"2015-03-19", "085":"2015-03-26", "090":"2015-03-31"}
# W02 release flags, with the original 30 s safety margin applied on read.
FLAGS = {"sw061b":26830, "sw078a":35600, "sw085a":34260, "sw090b":32485,
         "sw106a":30655, "sw106b":32175, "sw114b":23390, "sw119a":33470, "sw119b":31620}
HASH = {name: digest for digest, name in
        (line.split() for source in ("inputs.sha256",)
         for line in Path(__file__).with_name(source).read_text().splitlines())}


def group(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def checked(folder, key):
    data = (folder/key).read_bytes()
    if sha256(data).hexdigest() != HASH[key]:
        raise ValueError(f"{key} does not match launch checksums")
    return data


def filename(tag):
    return f"S06/sw{DATES[tag[2:5]][2:4]}_{tag[2:]}prh10.mat"


def scalar_or_vector(record):
    # Only the little-endian v5 dense numeric arrays in this pinned archive.
    if len(record) < 56 or struct.unpack_from("<I", record)[0] != 14:
        raise ValueError("unexpected data layout")
    rows, cols = struct.unpack_from("<II", record, 32)
    short = struct.unpack_from("<H", record, 42)[0]
    if short:
        name, pos = record[44:44+short], 48
    else:
        size = struct.unpack_from("<I", record, 44)[0]
        name, pos = record[48:48+size], 48+8*((size+7)//8)
    if name not in (b"fs", b"p", b"head", b"pitch"):
        return None
    kind, length = struct.unpack_from("<HH", record, pos)
    if length:
        raw = record[pos+4:pos+4+length]
    else:
        length = struct.unpack_from("<I", record, pos+4)[0]
        raw = record[pos+8:pos+8+length]
    dtype = {1:"b", 2:"B", 3:"h", 4:"H", 5:"i", 6:"I", 7:"f", 9:"d"}[kind]
    if 1 not in (rows, cols) or length != rows*cols*struct.calcsize("<"+dtype):
        raise ValueError("not a vector")
    values = array(dtype)
    values.frombytes(raw)
    if sys.byteorder != "little":
        values.byteswap()
    if len(values) != rows*cols:
        raise ValueError("truncated")
    return name.decode("ascii"), values


def tag_data(folder, tag):
    data = checked(folder, filename(tag))
    if data[126:128] != b"IM":
        raise ValueError("expected little-endian Matlab v5")
    cursor, found = 128, {}
    while cursor < len(data):
        kind, count = struct.unpack_from("<II", data, cursor)
        record = data[cursor:cursor+8+count]
        if len(record) != count+8:
            raise ValueError("truncated file")
        if kind == 15:
            z = zlib.decompressobj()
            record = z.decompress(record[8:], 128_000_000)
            if not z.eof:
                raise ValueError("unexpected array size")
        result = scalar_or_vector(record)
        if result is not None:
            name, values = result
            if name in found:
                raise ValueError("duplicate array")
            found[name] = values
        cursor += count+8
    if list(found.pop("fs")) != [10] or len({len(v) for v in found.values()}) != 1:
        raise ValueError("tag clocks")
    end = 10*(FLAGS[tag]-30) if tag in FLAGS else len(found["p"])
    if tag=="sw103a":
        end -= 300
    found["p"][0] = found["p"][1]
    return {k:v[:end] for k,v in found.items()}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    clicks: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def day(self):
        return DATES[self.tag[2:5]]

    @property
    def gaps(self):
        return tuple(v-u for u, v in zip(self.clicks[:4], self.clicks[1:5]))

    @property
    def split(self):
        a,b,c,d = self.gaps
        return int(min(a,b) >= 200*MS and min(c,d) >= 80*MS and max(c,d) <= 200*MS
                   and 5*(a+b) >= 7*(c+d))


def calls(folder):
    data = checked(folder, "S01/sperm-whale-dialogues.csv")
    out = []
    for i, row in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        tag = row["REC"][:6]
        if tag[2:5] not in DATES or tag not in (
            "sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a "
            "sw078b sw078c sw085a sw090a sw090b").split():
            continue
        times = [round(Decimal(row["TsTo"])*SEC)]
        for k in range(1, int(row["nClicks"])):
            times.append(times[-1]+round(Decimal(row[f"ICI{k}"])*SEC))
        if times != sorted(times):
            raise ValueError("negative interval")
        out.append(Call(i, row["REC"], int(row["Whale"]), tuple(times)))
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for tag, items in sorted(group(calls(root), lambda x:x.tag).items()):
        if filename(tag) in HASH:
            sensors = tag_data(root, tag)
            print(tag, len(items), {key:len(v) for key,v in sensors.items()})
