"""Audit AR40 timestamp coverage without decoding positions or echoes."""
import argparse
import ast
import gzip
import hashlib
import json
import struct
from bisect import bisect_left
from datetime import datetime, timedelta
from pathlib import Path

RELEASE = datetime(2019, 10, 28, 14, 58)
HOUR = timedelta(hours=1)
MANIFESTS = {
    "EM710": (136186, ".all", "102a3c8ffa21a4e5f6cd88ee2273e6e2e3284e8ac127a5684c1247bf6c8f0c4c"),
    "EK80": (136461, ".raw", "e38a64248cc4a274269c4232e89403dc4268c6ab0da3e1b30a053f991841fc27"),
}


def stamp(name):
    if name.endswith(".raw"):
        return datetime.strptime(name, "ar40-D%Y%m%d-T%H%M%S.raw")
    if name.endswith("_tmp.all"):
        return datetime.strptime(name, "9999_%y%m%d%H%M%S_tmp.all")
    return datetime.strptime(name[5:], "%Y%m%d_%H%M%S_Armstrong.all")


def read(root, sensor):
    number, suffix, digest = MANIFESTS[sensor]
    html = (root / f"files{number}.html").read_text(encoding="utf-8")
    line = html.split("fileManifestData = ", 1)[1].splitlines()[0]
    rows = ast.literal_eval(line.strip().rstrip(";"))
    canonical = json.dumps(sorted(rows), separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != digest:
        raise ValueError(f"unrecognized manifest {number}")
    files = [(Path(path).name, md5, size) for _, _, md5, size, path in rows if path.endswith(suffix)]
    print(sensor, "rows", len(rows), "excluded", len(rows)-len(files))
    return files


def summary(rows):
    """Total starts, unique names and times, excess rows sharing an MD5."""
    n = len(rows)
    return n, len({r[1] for r in rows}), len({r[0] for r in rows}), n-len({r[2] for r in rows})


def split(rows, anchor, gap):
    times = [r[0] for r in rows]

    def interval(lo, hi):
        a, b = bisect_left(times, lo), bisect_left(times, hi)
        assert rows[a:b] == [r for r in rows if lo <= r[0] < hi]
        return summary(rows[a:b])

    pads = timedelta(minutes=gap)
    return interval(anchor-HOUR, anchor-pads), interval(anchor+pads, anchor+HOUR)


def audit(files):
    rows = sorted((stamp(name), name, md5) for name, md5, _ in files)
    print("total names times repeated_MD5", *summary(rows))
    for offset in [-1, 0, 1]:
        anchor = RELEASE + timedelta(days=offset)
        i = bisect_left([r[0] for r in rows], anchor)
        print(anchor.date(), "nearest", rows[i-1][0].isoformat() if i else "-",
              rows[i][0].isoformat() if i < len(rows) else "-")
        for gap in [0, 1]:
            left, right = split(rows, anchor, gap)
            print("gap_min", gap, "before", *left, "after", *right)
    return any(t.date() == RELEASE.date() for t, _, _ in rows)


def compressed_pins():
    lines = Path(__file__).with_name("noaa.sha256").read_text(encoding="ascii").splitlines()
    pins = {name: digest for digest, name in (line.split() for line in lines)}
    expected = {"0000", "0001", "0002", "0003", "9999"}
    if len(lines) != 5 or {name[:4] for name in pins} != expected or any(
        Path(name).name != name or not name.endswith(".all.mb58.gz") for name in pins
    ):
        raise ValueError("NOAA checksum list must cover all five EM710 files exactly once")
    return pins


def times(root, pins, name, md5, size):
    filename = name + ".mb58.gz"
    compressed = (root / filename).read_bytes()
    if hashlib.sha256(compressed).hexdigest() != pins[filename]:
        raise ValueError(f"compressed NOAA checksum mismatch {filename}")
    raw = gzip.decompress(compressed)
    if size is not None and (len(raw) != size or hashlib.md5(raw).hexdigest() != md5):
        raise ValueError(f"archive mismatch {name}")
    offset, survey, other = 0, [], []
    while offset < len(raw):
        n, stx, kind, model, date, ms = struct.unpack_from("<IBBHII", raw, offset)
        assert n >= 12 and stx == 2 and model == 710 and ms < 86400000
        # Kongsberg XYZ 88 (X), checked against raw range and angle (N).
        if kind in (88, 78):
            t = datetime.strptime(str(date), "%Y%m%d") + timedelta(milliseconds=ms)
            (survey if kind == 88 else other).append(t)
        offset += 4+n
    assert offset == len(raw) and survey == other and survey == sorted(survey)
    print(name[:4], len(survey), survey[0].isoformat(timespec="milliseconds"),
          survey[-1].isoformat(timespec="milliseconds"))
    return survey


def survey_times(root, em=None):
    pins = compressed_pins()
    if em is None:
        em = [(key.removesuffix(".mb58.gz"), None, None) for key in sorted(pins)]
    elif set(pins) != {name + ".mb58.gz" for name, _, _ in em}:
        raise ValueError("R2R and NOAA file lists differ")
    print("EM710 XYZ88 sequence count first last")
    ts = [t for row in em for t in times(root, pins, *row)]
    print("all distinct on_release_day", len(ts), len(set(ts)),
          sum(t.date() == RELEASE.date() for t in ts))
    print("seconds from latest XYZ88 to release minute", (RELEASE-max(ts)).total_seconds())


def main(root):
    edges = [(RELEASE + timedelta(seconds=i), str(i), str(i))
             for i in (-3600, -60, -59, -1, 0, 59, 60, 3599, 3600)]
    assert [v[0] for v in split(edges, RELEASE, 0)] == [4, 4]
    assert [v[0] for v in split(edges, RELEASE, 1)] == [1, 2]
    em = read(root, "EM710")
    starts_on_day = audit(em)
    audit(read(root, "EK80"))
    if not starts_on_day:
        survey_times(root, em)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("use Python with assertions enabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--em710-only", action="store_true",
                        help="verify NOAA downloads and times without the R2R manifests")
    args = parser.parse_args()
    if args.em710_only:
        survey_times(args.root)
    else:
        main(args.root)
