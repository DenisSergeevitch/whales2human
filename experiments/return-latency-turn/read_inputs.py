"""Only pinned primitive vectors, no R deserialization. Offsets after T-2648/3375/3847."""

import gzip
import hashlib
import struct
from array import array
from collections import defaultdict, namedtuple
from math import degrees, isfinite

import numpy as np

RDATA = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
GROUPS = ("199a 199b 199c", "182a 182b", "186a 186b", "244a 245a",
          "255b 255c", "259a 259b", "241b 241a")
TAGS = {f"sw{year}_{tag}" for group, year in zip(GROUPS, ("05", "17", "17", "19", "19", "19", "19"))
        for tag in group.split()}
Minute = namedtuple("Minute", "start wear base sonar depth pitch heading odba")
Track = namedtuple("Track", "minutes buzz rc clicks audit")
SECOND = 1000
MIN = 60000


def verify(path, expected):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong release, need SHA-256 {expected}")


def ms(x):
    return round(float(x) * SECOND)


def fields(f, base, stop, n, columns):
    """Fixed columns in file order. Check type and length of each vector."""
    f.seek(base)
    buf = f.read(stop - base)
    for pos, k in columns:
        i = pos - base
        kind, length = struct.unpack_from(">II", buf, i)
        if (kind & 255, length) != (k, n):
            raise ValueError(f"Bad vector at {pos}")
        if k == 16:
            yield strings(buf, i + 8, n)
        else:
            yield np.frombuffer(buf, ">f8" if k == 14 else ">i4", n, i + 8)


def strings(buf, i, n):
    out = []
    for _ in range(n):
        typ, size = struct.unpack_from(">Ii", buf, i)
        if typ & 255 != 9 or not -1 <= size < 65536:
            raise ValueError("Invalid XDR string")
        i += 8
        out.append(buf[i:i + max(size, 0)].decode("latin1"))
        i += max(size, 0)
    return out


def minutes(f):
    cols = [(177151536, 14), (177450028, 16), (178084153, 14),
            (178382569, 14), (180769897, 14), (181963561, 14),
            (183455641, 14), (185290117, 14), (187975861, 14),
            (188572693, 16), (189185946, 16), (214923529, 14),
            (215818777, 14), (222191607, 16)]
    records = defaultdict(list)
    for utc, tag, elapsed, d, p, h, a, audit, son, session, upas, on, off, who in zip(
            *fields(f, 177151528, 230734150, 37301, cols)):
        if tag in TAGS:
            wear = audit == 1 and tag == who and on <= elapsed <= off - 60
            records[tag[-4:]].append(Minute(
                ms(utc), bool(wear), session == "Baseline", bool(son > 0 or upas),
                float(d), degrees(p), degrees(h), float(a)))
    return {k: sorted(rows) for k, rows in records.items()}


def events(f):
    n = 53567
    cols = [(527381907, 13), (527596981, 14), (528025525, 14),
            (528454145, 14), (528882689, 16), (532313703, 10)]
    ids, elapsed, utc, duration, labels, fc = fields(f, 527381899, 534988661, n, cols)
    buf = ids.base
    level = buf.index(struct.pack(">II", 16, 44), 16 + 4*n, 527596981 - 527381899)
    names = strings(buf, level + 8, 44)
    ev, origin = defaultdict(lambda: defaultdict(list)), {}
    for i, dt, start, dur, label, focal in zip(ids, elapsed, utc, duration, labels, fc):
        tag = names[i - 1]
        if tag not in TAGS:
            continue
        k = tag[-4:]
        if origin.setdefault(k, ms(start - dt)) != ms(start - dt):
            raise ValueError("Inconsistent event clock")
        if label in ("SOA", "EOA", "SON"):
            ev[k][label].append(ms(start))
        if label in ("BUZZ", "RC") and focal == 1 and isfinite(dur) and dur > 0:
            ev[k][label].append((ms(start), ms(start + dur)))
    return ev, origin


def read(rdata, clicks):
    verify(rdata, RDATA)
    verify(clicks, CLICKS)
    with gzip.open(rdata, "rb") as f:
        table = minutes(f)
        ev, origins = events(f)
    keys = {f'"{tag}"'.encode(): tag[-4:] for tag in TAGS}
    stamps = defaultdict(lambda: array("q"))
    with open(clicks, "rb") as f:
        if next(f).split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unexpected click header")
        for line in f:
            _, s, key, _ = line.split()
            if key in keys and s != b"NA" and isfinite(float(s)):
                k = keys[key]
                stamps[k].append(ms(s) + origins[k])
    out = {}
    for k, data in ev.items():
        marks = np.unique(np.asarray(stamps[k], dtype=np.int64))
        limits = None
        if k == "241b":
            limits = min(data["SOA"]), max(data["EOA"]), min(data["SON"])
        out[k] = Track(table.get(k, []), sorted(data["BUZZ"]), sorted(data["RC"]),
                       marks, limits)
    return out
