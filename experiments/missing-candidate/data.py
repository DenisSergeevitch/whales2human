"""Read T-2686's public summaries. No recordings, network or extra packages."""
import csv
import gzip
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "who-clicks"
PINS = {"voices": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
        "delays": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5"}
CHANNELS = "A1 A2 A3 C B1 B2 B3".split()


def read(name):
    path = BASE / (name + ".csv.gz")
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Input changed: {name}")
    with gzip.open(path, "rt", encoding="ascii", newline="") as stream:
        yield from csv.DictReader(stream)


def as_int(s, scale=1000):
    if not s or s.lower() == "nan":
        return None
    n = Decimal(s) * scale
    if not n.is_finite() or n != int(n):
        raise ValueError(s)
    return int(n)


def table():
    groups = defaultdict(list)
    for n, (v, d) in enumerate(zip(read("voices"), read("delays"), strict=True), 2):
        t, site, way = as_int(v["time"], 1), v["site"], as_int(v["way"])
        if (t, site, way) != (as_int(d["time"], 1), d["site"], as_int(d["way"])):
            raise ValueError(f"Delay row mismatch at {n}")
        night = datetime.fromtimestamp(t - 12*3600, timezone.utc).date().isoformat()
        if not (t % 86400 < 14400 or t % 86400 >= 72000) or not (
            "2023-11-21" <= night <= "2023-12-15" or "2023-12-29" <= night <= "2024-01-10"
        ):
            raise ValueError(f"Outside test nights at {n}")
        row = {k: as_int(v[k]) for k in ("gap", "level", "share")}
        for suffix in ("", "A", "B", "C"):
            p, u = (as_int(v[f + suffix]) for f in ("voice", "quality"))
            row[suffix] = p if p and p > 5750 and u and u >= 2000 else None
        row.update(line=n, site=site, time=t, night=night, way=way,
                   delays=[as_int(d[c], 100) for c in CHANNELS])
        if row["share"] < 300:
            groups[site, t].append(row)
    print("rows", n-1, "non-echo", sum(map(len, groups.values())))
    return groups
