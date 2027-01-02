"""Reconcile two Cabrera releases using only pinned tables and ZIP ranges."""
import csv
import hashlib
import io
import struct
import zipfile
import zlib
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

SIZES = {"20702261": 20492069360, "24695393": 20492225800}
CHANGED = {"Begin File", "End File", "Begin Date Time", "End Date", "End Clock Time"}


def fetch(row):
    record, part = row["record"], row["part"]
    start, size = int(row["start"]), int(row["bytes"])
    span = f"{start}-{start + size - 1}"
    table = part == "table"
    name = "2_CESCAB-annotation-table.txt" if table else "1_CESCAB-raw-flac.zip"
    req = Request(f"https://zenodo.org/api/records/{record}/files/{name}/content")
    if not table:
        req.add_header("Range", "bytes=" + span)
    with urlopen(req, timeout=60) as response:
        if not table and (response.status != 206 or
                          response.headers.get("Content-Range") != f"bytes {span}/{SIZES[record]}"):
            raise ValueError(f"{record} did not serve range {span}")
        data = response.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"Changed input {record} {part} {span}")
    return data


class Directory(io.BytesIO):
    """Expose the tail of a ZIP64 file at its original offsets to zipfile."""

    def __init__(self, data, total):
        super().__init__(data)
        self.start = total - len(data)

    def tell(self):
        return self.start + super().tell()

    def seek(self, offset, whence=0):
        if whence == 0:
            offset -= self.start
        return self.start + super().seek(offset, whence)


def inventory(record, parts):
    with zipfile.ZipFile(Directory(parts["dir"], SIZES[record])) as archive:
        files = [f for f in archive.infolist() if f.filename.lower().endswith(".flac")]
    by_name = {Path(f.filename).name: f for f in files}
    keys = {(f.file_size, f.CRC) for f in files}
    if len(by_name) != len(files) or len(keys) != len(files):
        raise ValueError(f"Ambiguous basename or fingerprint in {record}")
    return by_name


def annotations(data):
    rows = csv.DictReader(io.StringIO(data.decode()), delimiter="\t")
    selected = [r for r in rows if r["Species"] == "Physeter macrocephalus"]
    by_id = {r["Selection"]: r for r in selected}
    if len(selected) != len(by_id):
        raise ValueError("Repeated selection")
    return by_id


def clock(name):
    return datetime.strptime(name[7:22], "%Y%m%d_%H%M%S")


def prefix(info, parts):
    block = parts[info.header_offset]
    if block[:4] != b"PK\x03\x04":
        raise ValueError("Missing ZIP local header")
    length, extra = struct.unpack_from("<HH", block, 26)
    if block[30:30 + length].decode() != info.filename:
        raise ValueError("Unexpected ZIP member")
    data = block[30 + length + extra:]
    if info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompressobj(-15).decompress(data, 1024)
    if len(data) < 1024 or data[:4] != b"fLaC" or data[4] & 127 or data[5:8] != b"\0\0\x22":
        raise ValueError("Missing FLAC STREAMINFO")
    return data[:1024]


def compare(parts):
    old, new = (inventory(i, parts[i]) for i in SIZES)
    a, b = (annotations(parts[i]["table"]) for i in SIZES)
    if a.keys() != b.keys():
        raise ValueError("Different selections")
    lookup = {(f.file_size, f.CRC): name for name, f in new.items()}
    if {(f.file_size, f.CRC) for f in old.values()} != lookup.keys():
        raise ValueError("Fingerprint sets differ")
    paired = {n: lookup[f.file_size, f.CRC] for n, f in old.items()}
    shifts = [(clock(n) - clock(m)).total_seconds() for n, m in paired.items()]
    print("FLAC old, new, shared names, shared keys:", len(old), len(new),
          len(old.keys() & new.keys()), len(paired))
    print("Old minus new (seconds):", min(shifts), max(shifts))
    print("Different dates:", sum(clock(n).date() != clock(m).date() for n, m in paired.items()))
    if len(set(map(clock, new))) != len(new):
        raise ValueError("Ambiguous new timestamp")

    failures = set()
    for number, row in a.items():
        other = b[number]
        if {k for k in row if row[k] != other[k]} - CHANGED:
            raise ValueError(f"Changed annotation {number}")
        for field in ("Begin File", "End File"):
            expected = paired[row[field]]
            listed = other[field]
            if expected != listed:
                failures.add(number)
                print(number, field, listed, "->", expected)
                if listed in new or clock(listed) != clock(expected):
                    raise ValueError("Not a unique flag mismatch")
    print("Exact on both ends:", len(a) - len(failures), "/", len(a))
    starts = sorted({(b[n]["Begin File"], a[n]["Begin File"]) for n in a})
    if len({n for n, _ in starts}) != len(starts):
        raise ValueError("Ambiguous begin files")
    hits = sum(paired[x] == y for (_, x), (y, _) in zip(starts, starts[1:] + starts[:1]))
    print("Rotated begin names:", hits, "/", len(starts))
    referenced = sorted((x for _, x in starts), key=clock)
    for name in (referenced[0], referenced[-1]):
        first = prefix(old[name], parts["20702261"])
        second = prefix(new[paired[name]], parts["24695393"])
        print(name, paired[name], "same prefix:", first == second,
              "same embedded MD5:", first[26:42] == second[26:42])


if __name__ == "__main__":
    parts = {record: {} for record in SIZES}
    with Path(__file__).with_name("parts.tsv").open() as manifest:
        for row in csv.DictReader(manifest, delimiter="\t"):
            key = int(row["start"]) if row["part"] == "header" else row["part"]
            parts[row["record"]][key] = fetch(row)
    compare(parts)
