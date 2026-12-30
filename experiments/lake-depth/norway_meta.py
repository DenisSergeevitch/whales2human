"""Check metadata and byte offsets only. No samples are interpreted.

This is deliberately limited to one pinned Rec-D recording and its
TDMS index. NI's TDMS File Format Internal Structure
https://www.ni.com/en/support/documentation/supplemental/07/tdms-file-format-internal-structure.html
"""
import hashlib
import io
import struct
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

NAME = "2021-12-28--08-38-32--Rec-D.tdms"
DIGEST = "1f529a2cdb9315b7e17b4ce25fdbc2fb18aa5e47d4504bc571ddb4a6d94452b4"
IDX_DIGEST = "f05a2d8ec2a7286dcbe5fb060092c37ebfa64327c73798639a36a23bdaf698c2"
WANTED = ("Lubell", "Hydrophone A1", "Hydrophone A2", "Hydrophone A3", "Hydrophone A4")
SECTIONS = (
    ("silence", "08:38:40", "08:38:50"),
    ("1 mV", "08:39:13", "08:39:23"),
    ("5 mV", "08:39:34", "08:39:42"),
    ("10 mV", "08:39:49", "08:40:03"),
    ("50 mV", "08:40:12", "08:40:29"),
    ("100 mV", "08:40:39", "08:40:56"),
    ("200 mV", "08:41:03", "08:41:14"),
    ("500 mV", "08:41:23", "08:41:49"),
)
TYPES = {
    1:"b", 2:"h", 3:"i", 4:"q", 5:"B", 6:"H", 7:"I", 8:"Q",
    9:"f", 10:"d", 33:"?", 68:"Qq",
}


def field(file, fmt):
    return struct.unpack("<"+fmt, file.read(struct.calcsize("<"+fmt)))


def uint(file):
    return field(file, "I")[0]


def string(file):
    return file.read(uint(file)).decode("utf-8")


def property_value(file):
    typ = uint(file)
    if typ == 32:
        return string(file)
    val = field(file, TYPES[typ])
    if typ == 68:
        frac, sec = val
        return datetime(1904, 1, 1) + timedelta(
            seconds=sec, microseconds=round(frac*1e6 / 2**64))
    return val[0]


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for piece in iter(lambda: f.read(2**20), b""):
            h.update(piece)
    return h.hexdigest()


def active_channels(meta, raw, props):
    """A new object list per segment. A zero index reuses a prior layout."""
    md = io.BytesIO(meta)
    active = []
    for _ in range(uint(md)):
        key = string(md)
        layout = uint(md)
        if layout not in (0, 0xffffffff):
            typ, ndims, count = field(md, "IIQ")
            assert ndims == 1 and layout == 20
            raw[key] = (TYPES[typ], count)
        if layout != 0xffffffff:
            fmt, count = raw[key]
            active.append((key, fmt, count))
        obj = props.setdefault(key, {})
        for _ in range(uint(md)):
            k = string(md)
            v = property_value(md)
            assert k not in obj or obj[k] == v
            obj[k] = v
    assert md.tell() == len(meta)
    return active


def parse(path):
    if not __debug__:
        raise RuntimeError("Run without -O")
    props, raw, chunks = {}, {}, []
    n_signal, n_track, offset = 0, 0, 0
    index = path.with_suffix(".tdms_index")
    if sha(path) != DIGEST or sha(index) != IDX_DIGEST:
        raise ValueError("Unexpected input or index")
    length = path.stat().st_size
    with path.open("rb") as src, index.open("rb") as idx:
        while offset < length:
            src.seek(offset)
            lead = src.read(28)
            tag, toc, version, n, m = struct.unpack("<4sIIQQ", lead)
            # ToC 14 means metadata, new list, contiguous little-endian raw data.
            assert tag == b"TDSm" and toc == 14 and version == 4713 and m <= n
            meta = src.read(m)
            assert idx.read(28+m) == b"TDSh" + lead[4:] + meta
            active = active_channels(meta, raw, props)
            stride = sum(struct.calcsize("<"+fmt)*count for _, fmt, count in active)
            repeats, rem = divmod(n-m, stride)
            assert rem == 0 and repeats > 0
            prefix = "/'Signal'/'"
            if all(key.startswith(prefix) for key, _, _ in active):
                assert len(active) == 19
                n_signal += 1
                for r in range(repeats):
                    pos = offset + 28 + m + r*stride
                    chunk = {}
                    for key, fmt, count in active:
                        assert fmt == "f" and count == 8192 and key.endswith("'")
                        chunk[key[len(prefix):-1]] = (pos, count)
                        pos += 4*count
                    assert len(chunk) == 19 and set(WANTED).issubset(chunk)
                    chunks.append(chunk)
            else:
                assert all(key.startswith("/'Track'/") for key, _, _ in active)
                n_track += 1
            offset += 28+n
        assert offset == length and idx.read(1) == b""
    return props, chunks, (n_signal, n_track)


def report(path):
    props, chunks, segments = parse(path)
    print("Signal and track segments", *segments)
    print("Signal columns", list(chunks[0]))
    print("Counts per contiguous chunk", Counter(c["Lubell"][1] for c in chunks))
    print("Clock", props["/"]["SampleRate_Hz"], props["/"]["StartTime"])
    start = datetime(2021, 12, 28, 8, 38, 32, 112500)
    for chan in WANTED:
        p = props[f"/'Signal'/'{chan}'"]
        assert start == p["wf_start_time"] and p["wf_increment"] == 2e-5
        assert p["wf_start_offset"] == 0 and p["unit_string"] == "V"
        print(chan, *[(k, p[k]) for k in (
            "Type", "Serial Nr", "Position in Array", "depth (m)",
            "unit_string", "wf_start_offset", "wf_increment", "wf_samples")])
    total = sum(c["Lubell"][1] for c in chunks)
    assert total == 10706944 and segments == (215, 214)
    print("First sample", start, "samples", total, "duration", total/50000)
    intervals = {}
    for lab, left, right in SECTIONS:
        us = [round((datetime.fromisoformat("2021-12-28T"+v)-start).total_seconds()*1e6)
              for v in (left, right)]
        a, b = (t//20 for t in us)
        assert 0 <= a < b <= total and us[0]%20 == 0 and us[1]%20 == 0
        intervals[lab] = (a, b)
        print(lab, left, right, "samples", a, b)
    return chunks, intervals


if __name__ == "__main__":
    report(Path(sys.argv[1])/NAME)
