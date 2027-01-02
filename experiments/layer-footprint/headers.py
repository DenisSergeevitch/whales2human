"""Check the two hours containing the five nominal overlaps against the original AZFP files."""
import csv
import hashlib
import struct
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = {"20171219T090256Z": [1, 2], "20180108T130556Z": [2, 3, 4]}


def times(data):
    # Big-endian layout from ../instruments/echosounder.py (T-2135).
    size, remainder = divmod(len(data), 240)
    assert not remainder
    for offset in range(0, len(data), size):
        assert data[offset:offset+2] == b"\xfd\x02"
        bins = struct.unpack_from(">4H", data, offset+42)
        types = data[offset+70:offset+74]
        assert size == 124 + sum(n*(5 if t else 2) for n, t in zip(bins, types))
        assert struct.unpack_from(">4H", data, offset+100) == (38, 125, 200, 455)
        stamp = struct.unpack_from(">6H", data, offset+12)
        yield datetime(*stamp)


def main(folder):
    with (HERE.parent / "instruments/inputs-sha256.csv").open() as f:
        manifest = {r["file"]:r for r in csv.DictReader(f)}
    for stamp, minutes in CASES.items():
        start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        name = start.strftime("%y%m%d%H.01A")
        row = manifest["en615-hat-55145/AZFP/" + name]
        data = (folder / name).read_bytes()
        assert len(data) == int(row["bytes"])
        assert hashlib.sha256(data).hexdigest() == row["sha256"]
        t = list(times(data))
        gaps = [(b-a).total_seconds() for a,b in zip(t,t[1:])]
        assert min(gaps)>0 and t[0].strftime("%y%m%d%H.01A") == name
        covered = sum(t[0] <= start + timedelta(minutes=m-1)
                      and start + timedelta(minutes=m+1) <= t[-1] for m in minutes)
        print(name, "SHA-256 OK", len(t), "headers 38/125/200/455 kHz", t[0], t[-1],
              "gap range (s)", min(gaps), max(gaps), "bracketed", covered, "of", len(minutes))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
