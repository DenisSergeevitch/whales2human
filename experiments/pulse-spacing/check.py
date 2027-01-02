"""Audit cached NOAA FLAC prefixes and calendar coverage offline. No acoustic decoding."""
from base64 import b64encode
from collections import Counter
import csv
from datetime import datetime, timezone, timedelta
from hashlib import md5, sha256
import json
from pathlib import Path
import struct
import sys

FS = 200000
H = 3600*FS
HASHES = [
    "3e20ea57ba62e73142dcddae66edf73e3517be3bcbb32c295e74ae9730167a8e",
    "51343045df0084df2ee5d314ca03b1fbb38bec6e840a9b6a38c2f0633db1c97e",
]


def stamp(d):
    return int(d.replace(tzinfo=timezone.utc).timestamp())*FS


def iso(t):
    return datetime.fromtimestamp(t/FS, timezone.utc).isoformat()


def interval_hours(lo, hi):
    return set(range(lo//H, (hi-1)//H+1))


def published_hours(cache):
    tables = {}
    for suffix, digest in zip("AB", HASHES):
        raw = (cache/f"SCB_M_Lo{suffix}.csv").read_bytes()
        assert sha256(raw).hexdigest() == digest
        rows = list(csv.reader(raw.decode().splitlines()))[1:]
        keys = Counter(stamp(datetime.fromisoformat(t[:19]))//H for t, _ in rows)
        print("SCB_M Lo"+suffix, "rows unique repeated", len(rows), len(keys), len(rows)-len(keys))
        tables[suffix] = set(keys)
    tables["either"] = tables["A"] | tables["B"]
    return tables


def parse(buf):
    if buf[:8] != b"fLaC\x00\x00\x00\x22":
        raise ValueError("signature")
    sf = int.from_bytes(buf[18:26], "big")
    if ((sf >> 44), ((sf >> 41) & 7)+1, ((sf >> 36) & 31)+1) != (FS, 1, 16):
        raise ValueError("format")
    samples = sf & ((1 << 36)-1)
    i, harp = 4, []
    while i+4 <= len(buf):
        kind, size = buf[i], int.from_bytes(buf[i+1:i+4], "big")
        block = buf[i+4:i+4+size]
        if kind & 127 == 2 and b"harp" in block:
            harp.append(block[block.index(b"harp"):])
        if kind & 128:
            break
        i += 4+size
    if len(harp) != 1:
        raise ValueError("application")
    tag = harp[0]
    if tag[19:35].rstrip(b"_") != b"DL19M___SOCAL31":
        raise ValueError("instrument")
    n = struct.unpack_from("<H", tag, 44)[0]
    if not n or len(tag) != 64+32*n:
        raise ValueError("sector count")
    spans = []
    for idx in range(n):
        y, m, d, h, minute, s, ms, _, size, _, rate = struct.unpack_from("<6BH4I", tag, 64+32*idx)
        if ms > 999 or size <= 0 or size % 2 or rate != FS:
            raise ValueError("sector fields")
        at = stamp(datetime(2000+y, m, d, h, minute, s))+ms*(FS//1000)
        spans.append((at, at+size//2))
    if sum(b-a for a, b in spans) != samples:
        raise ValueError("duration")
    return spans


def audit(cache, inventory):
    body = (cache/"deployment31.json").read_bytes()
    entry, = [r for r in inventory if r["name"].endswith("/MBARC_LMR_Socal31-M.json")]
    assert b64encode(md5(body).digest()).decode() == entry["md5Hash"]
    meta = json.loads(body)
    assert (meta["SITE"], meta["DEPLOYMENT_NAME"], meta["INSTRUMENT_TYPE"], meta["INSTRUMENT_ID"]) == (
        "Socal31", "M", "HARP", "19-090113")
    assert "collected in UTC" in meta["ABSTRACT"]
    mode, = meta["CHANNELS"]["1"]["SAMPLING_DETAILS"]["SAMPLING"]
    assert len(meta["CHANNELS"]) == 1 and float(mode["SAMPLE_RATE"]) == FS and int(mode["SAMPLE_BITS"]) == 16
    lo, hi = [stamp(datetime.fromisoformat(meta["DEPLOYMENT"]["AUDIO_"+k])) for k in ("START", "END")]
    print("31M passport UTC", iso(lo), iso(hi), "SHA256", sha256(body).hexdigest())
    rows = [r for r in inventory if r["name"].lower().endswith(".flac")]
    assert len(rows) == 2096 and rows == sorted(rows, key=lambda r: r["name"])
    names = [Path(r["name"]).name for r in rows]
    starts = [stamp(datetime.strptime(name, "SOCAL31M_DL19_%y%m%d_%H%M%S.x.flac")) for name in names]
    sizes = [int(r["size"]) for r in rows]
    digest = sha256("".join(f'{r["name"]},{r["size"]},{r["md5Hash"]}\n' for r in rows).encode())
    print("objects FLAC repeated_names repeated_starts", len(inventory), len(rows),
          len(rows)-len(set(names)), len(rows)-len(set(starts)))
    print("object bytes min max sum", min(sizes), max(sizes), sum(sizes))
    print("inventory SHA256", digest.hexdigest())
    faults, segments, within, between, errors = Counter(), [], [], [], []
    firsts, prefix, previous = [], sha256(), None
    for name, start in zip(names, starts):
        try:
            buf = (cache/(name+".head")).read_bytes()
            if len(buf) != 6144:
                raise ValueError("prefix length")
            prefix.update(buf)
            spans = parse(buf)
        except (OSError, ValueError, struct.error) as exc:
            faults["unavailable" if isinstance(exc, OSError) else str(exc)] += 1
            previous = None
            continue
        offset = spans[0][0]-start
        errors.append(offset)
        if abs(offset) > FS:
            faults["name vs header"] += 1
            previous = None
            continue
        if previous is not None:
            between.append(spans[0][0]-previous)
        within.extend(a[0]-b[1] for b, a in zip(spans, spans[1:]))
        previous = spans[-1][1]
        if not firsts:
            firsts = spans[:2]
        segments.extend(spans)
    print("prefix bytes and SHA256", len(errors)*6144, prefix.hexdigest())
    print("unavailable", faults["unavailable"], "instrument conflicts", faults["instrument"],
          "name conflicts", faults["name vs header"], "all faults", sum(faults.values()))
    for key in sorted(faults):
        print(key, faults[key])
    print("verified files sectors", len(rows)-sum(faults.values()), len(segments))
    print("name minus header abs max seconds", max(map(abs, errors))/FS)
    for a, b in firsts:
        print("opening sector", iso(a), iso(b))
    print("header limits", iso(min(a for a, _ in segments)), iso(max(b for _, b in segments)))
    for name, values in [("within", within), ("between", between)]:
        print(name, "boundaries", len(values))
        for sign, label in [(1, "gaps"), (-1, "overlaps")]:
            big = [sign*v for v in values if sign*v > 2*FS]
            small = [sign*v for v in values if 0 < sign*v <= 2*FS]
            print(label, "over_2s count seconds max_seconds", len(big), sum(big)/FS,
                  max(big, default=0)/FS, "at_most_2s count seconds max_seconds",
                  len(small), sum(small)/FS, max(small, default=0)/FS)
    merged = []
    for a, b in sorted(segments):
        a, b = max(lo, a), min(hi, b)
        if a < b:
            if merged and merged[-1][1] >= a:
                merged[-1][1] = max(b, merged[-1][1])
            else:
                merged.append([a, b])
    hours = set().union(*(interval_hours(a, b) for a, b in merged))
    covered = sum(b-a for a, b in merged)
    print("verified union seconds", covered/FS, "uncovered declared seconds", (hi-lo-covered)/FS,
          "distinct touched hours", len(hours), "pieces", len(merged))
    # A boundary sweep independently reconstructs the recorded duration.
    points = Counter()
    for a, b in segments:
        if max(a, lo) < min(b, hi):
            points[max(a, lo)] += 1
            points[min(b, hi)] -= 1
    depth = measured = earlier = 0
    for at, change in sorted(points.items()):
        if depth:
            measured += at-earlier
        depth += change
        earlier = at
    assert measured == covered and depth == 0
    return hours


def main(cache):
    tables = published_hours(cache)
    verified = audit(cache, json.loads((cache/"31.json").read_bytes()))
    assert not json.loads((cache/"32.json").read_bytes()), "new deployment requires review"
    print("32M matching objects 0")
    for site, start, end in [("31M", "2009-01-14", "2009-03-05"), ("32M", "2009-03-19", "2009-05-03")]:
        days = interval_hours(stamp(datetime.fromisoformat(start)),
                              stamp(datetime.fromisoformat(end)+timedelta(days=1)))
        print(site, "calendar hours", len(days), "eligible Pm intervals unavailable")
        for key, table in tables.items():
            print(key, "matched missing calendar", len(days & table), len(days-table))
            if site == "31M":
                print(key, "matched missing verified", len(verified & table), len(verified-table),
                      "verified within span", len(verified & days), "shared within span", len(verified & days & table))
    print("No verified independent Site M encounter hours available for the forecast.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("use assertions")
    main(Path(sys.argv[1]))
