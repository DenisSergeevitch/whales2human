"""Offline external clocks for S19A/S06 and S04. CPython 3.13 stdlib.

S19A marks by Assayag et al., S06 v2 sensors by Jacobs et al., S04 by
Gubnitsky et al., S01 REC crosswalk by Sharma et al. See SOURCES.md for
DSWP and Project CETI credits. No audio decoding or spreadsheet execution.
"""
from collections import defaultdict
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import runpy
from struct import unpack_from


MS = 3 * 10**18
SECOND = 1000 * MS
# W02 suspected release flags, in tag seconds before the 30 s guard.
RELEASE = dict(zip("106a 114b 119a 061b 078a 085a 090b".split(),
                   (30655, 23390, 33470, 26830, 35600, 34260, 32485)))
TAGS = set(RELEASE) | set("091a 097a 100a 103a 115b 133a 134a 091b 100b".split())
HERE = Path(__file__).parent
READER = "6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26"
# The 29 rows of inputs.sha256 used here. Other studies can extend that manifest.
ROWS = "7c0737943680b0745d6747b26b7516267ce4f155821cf188bc165861ceba996c"
MANIFESTS = {
    "dive-depth": "10a3b599520fbb55ba42a43ca9f1745fc32e05d160bcd2827b355e08265aab28",
    "may-audio": "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86",
}


def _checked(path, digest, limit=3_000_000):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or unexpected file {path.name}")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path.name}")
    return raw


def _numeric():
    helper = HERE / "burst_input.py"
    _checked(helper, READER, 100_000)
    return runpy.run_path(str(helper))


def _pins():
    api = _numeric()
    pins = api["manifest"]("inputs.sha256", {
        "S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        *(f"S04/{stem}.xls" for stem in api["FILES"])}, ROWS)
    for stem, digest in MANIFESTS.items():
        raw = _checked(HERE / (stem + ".sha256"), digest)
        for h, name in map(str.split, raw.decode().splitlines()):
            if pins.setdefault(name, h) != h:
                raise ValueError("Inconsistent source manifests")
    return pins


def _exact(n, d):
    value, remainder = divmod(n, d)
    if remainder:
        raise ValueError("Time outside exact clock grid")
    return value


def _time(seconds):
    if seconds is None or seconds == "":
        return None
    x = Decimal(str(seconds))
    if not x.is_finite():
        return None
    n, d = x.as_integer_ratio()
    return _exact(n * SECOND, d)


def _sensor_duration(raw):
    """Pinned little-endian MATLAB v5 layout. Read only p length and scalar fs."""
    def element(start):
        kind, size = unpack_from("<II", raw, start)
        if kind >> 16:  # small element with up to four bytes of inline data
            return kind & 65535, kind >> 16, start + 4, start + 8
        return kind, size, start + 8, start + 8 + ((size + 7) // 8) * 8

    if raw[126:128] != b"IM":
        raise ValueError("Unexpected MAT byte order")
    count = rate = None
    pos = 128
    while pos < len(raw):
        kind, _, at, pos = element(pos)
        if kind != 14 or pos > len(raw):
            raise ValueError("Expected uncompressed MAT matrix")
        _, _, _, at = element(at)  # flags
        _, width, dims, at = element(at)
        _, size, key, at = element(at)
        name = raw[key:key + size]
        if name not in (b"p", b"fs"):
            continue
        kind, size, addr, end = element(at)
        rows, cols = unpack_from("<ii", raw, dims)
        if width != 8 or rows < 1 or cols != 1 or end != pos:
            raise ValueError("Unexpected S06 dimensions")
        if name == b"p" and count is None and (kind, size) == (9, 8 * rows):
            count = rows
        elif name == b"fs" and rate is None and rows == 1 and (kind, size) in {(2, 1), (9, 8)}:
            rate = unpack_from("<B" if kind == 2 else "<d", raw, addr)[0]
        else:
            raise ValueError("Unexpected S06 field")
    if count is None or rate not in (10, 12.5):
        raise ValueError("Unresolved sensor boundary")
    return _exact(2 * count * SECOND, int(2 * rate))


def _audio_duration(raw):
    """Exact samples / 60000 from STREAMINFO, with no microsecond rounding."""
    field = int.from_bytes(raw[18:26], "big")
    frames = field & (2**36 - 1)
    if (len(raw) < 42 or raw[:4] != b"fLaC" or raw[4] & 127 or raw[5:8] != bytes([0, 0, 34])
            or field >> 44 != 60000 or (field >> 41) & 7 or not frames):
        raise ValueError("Unresolved May boundary")
    return _exact(frames * SECOND, 60000)


def _tags(root, pins):
    streams = {}
    for name in sorted(pins):
        if not name.startswith("S06/sw"):
            continue
        tag = Path(name).stem[5:9]
        if tag not in TAGS:
            continue
        end = _sensor_duration(_checked(root / name, pins[name], 100_000_000)) - 60 * SECOND
        if tag in RELEASE:
            end = min(end, (RELEASE[tag] - 30) * SECOND)
        if end <= 0 or tag in streams:
            raise ValueError("Invalid deployment boundary")
        streams[tag] = end, {}
    if streams.keys() != TAGS:
        raise ValueError("Incomplete S06 panel")

    def csv(name, path=None):
        raw = _checked(root / (path or name), pins[name])
        return DictReader(raw.decode("utf-8-sig").splitlines())

    crosswalk = defaultdict(set)
    for row in csv("S01/sperm-whale-dialogues.csv"):
        if row["REC"].startswith("sw061b"):
            crosswalk[_time(row["TsTo"])].add(row["REC"])
    restored = 0
    table = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    for line, row in enumerate(csv(table, "S19A/retagged.csv"), 2):
        tag = row["Tag"][2:]
        if tag not in streams or row["Focal"] not in ("0.0", "1.0"):
            continue
        end, records = streams[tag]
        first = _time(row["TsTo"])
        if first is None or first < 0:
            raise ValueError("Invalid start")
        if first > end:
            continue
        rec = row["REC"]
        if rec == "sw061b00":
            rec, = crosswalk[first]
            restored += 1
        marks = [first]
        for j in range(1, min(int(row["nClicks"]), 41)):
            gap = _time(row[f"ICI{j}"])
            if gap is None or gap <= 0 or marks[-1] + gap > end:
                break
            marks.append(marks[-1] + gap)
        records[line] = rec, int(row["Focal"] == "1.0"), tuple(marks)
    if restored != 838:
        raise ValueError("Incomplete S01 crosswalk")
    return streams


def _may(root, pins):
    # Reuse only the numeric BIFF reader. Its separate forecast uses rounded times.
    api = _numeric()
    streams = {}
    for stem in api["FILES"]:
        name = f"S04/{stem}.xls"
        raw = _checked(root / name, pins[name])
        grid = api["cells"](api["workbook"](raw))
        if stem in api["OMIT"] or not all(v.get(1) in (0, 1) for v in grid.values()):
            continue
        audio = f"S04/{stem}.flac"
        end = _audio_duration(_checked(root / audio, pins[audio], 15_000_000))
        records = {}
        for index, v in grid.items():
            marks = []
            for j in range(4, 4 + int(v[0])):
                t = _time(v.get(j))
                if t is None or t > end or (marks and t <= marks[-1]):
                    break
                marks.append(t)
            if not marks or marks[0] < 0:
                raise ValueError("Invalid May start")
            records[index + 1] = stem, int(v[1]), tuple(marks)
        streams[stem] = end, records
    if len(streams) != 17:
        raise ValueError("Incomplete May panel")
    return streams


def load(data):
    """Map tags or May stems to (inclusive end, records) on an integer clock.

    records[line] = (REC, role, absolute mark tuple). Header is line one.
    MS units per millisecond. These boundaries do not certify annotation coverage.
    """
    root = Path(data)
    pins = _pins()
    return _tags(root, pins) | _may(root, pins)
