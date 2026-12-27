"""Pin public inputs and separate the deployments without reading any click rows."""
import argparse
import csv
import gzip
import hashlib
import io
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
PINS = {s.split()[1]: s.split()[0] for s in (HERE / "inputs.sha256").read_text().splitlines()}
UNITS = [s[:-8] for s in PINS if s.endswith(".parquet")]
RELEASE = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
ROWS = ("https://raw.githubusercontent.com/sergey-nechaev/whales2human/"
        "be9fcb3ba34a8558bd3a6253c3b56cbff2c1d1bc/experiments/coda-answer/rows.csv")


def external(folder):
    folder = Path(folder).resolve()
    if folder.is_relative_to(HERE.parents[1]):
        raise ValueError("Choose a data folder outside the repository")
    return folder


def verify(folder, get=False):
    for name, digest in PINS.items():
        local = "/" in name
        path = (HERE.parent if local else folder) / name
        if not path.exists() and get and not local:
            with urllib.request.urlopen(ROWS if name == "keys.csv" else RELEASE + name,
                                        timeout=180) as f:
                data = f.read()
            if name == "keys.csv":
                records = csv.reader(io.StringIO(data.decode()))
                data = "".join(",".join(r[:2]) + "\n" for r in records).encode()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Download differs: " + name)
            with path.open("xb") as f:
                f.write(data)
        if path.suffix in (".gz", ".parquet"):
            with path.open("rb") as f:
                got = hashlib.file_digest(f, "sha256").hexdigest()
        else:
            got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if got != digest:
            raise ValueError("Wrong input: " + name)


class View(NamedTuple):
    unit: str
    stamp: str
    start: int
    seconds: int
    kind: str
    shared_day: bool

    @property
    def end(self):
        return self.start + self.seconds


def inventory(folder):
    with (folder / "keys.csv").open() as f:
        keys = set(map(tuple, list(csv.reader(f))[1:]))
    reserved_dates = {s[:8] for _, s in keys}
    with (TABLES / "days.csv").open() as f:
        kinds = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    pool, status = [], {}
    for unit in UNITS:
        with gzip.open(TABLES / "recordings" / (unit + ".csv.gz"), "rt") as f:
            for r in csv.DictReader(f):
                k, d = r["recording"], int(r["seconds"])
                day = k[:8]
                dt = datetime.strptime(k, "%Y%m%dT%H%M%SZ")
                if unit == UNITS[0] and "20191028" <= day < "20191117":
                    dt -= timedelta(seconds=51)
                start = int((dt - datetime(1970, 1, 1)).total_seconds())
                v = View(unit, k, start, d, kinds.get((unit, day), ""),
                         unit.startswith("BLE") and day in reserved_dates)
                if v.start // 86400 != (v.end - 1) // 86400 or dt.strftime("%Y%m%d") != day:
                    status[v] = "midnight"
                elif v.kind == "other":
                    status[v] = "other"
                elif "20191028" <= day < "20191117" and unit.startswith("BLE"):
                    status[v] = "unpaired"
                elif "2018-" in unit and day < "20191028":
                    status[v] = "train"
                elif "2019-" in unit and day >= "20191117":
                    status[v] = "test"
                else:
                    status[v] = "buffer"
                pool.append(v)
    blocked = [v for v in pool if (v.unit, v.stamp) in keys]

    def protected(a, b):
        return a.unit.startswith("BLE") and any(
            x.start - 3 < max(a.end, b.end) and x.end + 3 > min(a.start, b.start)
            for x in blocked)

    pairs, partners = [], {}
    left = [v for v in pool if status[v] == "unpaired" and v.unit == UNITS[0]]
    right = [v for v in pool if status[v] == "unpaired" and v.unit == UNITS[1]]
    for a in left:
        for b in right:
            if min(a.end, b.end) - max(a.start, b.start) < 60:
                continue
            if a in partners or b in partners:
                raise ValueError("Ambiguous common recordings")
            partners[a], partners[b] = b, a
            status[a] = status[b] = "blocked-pair" if protected(a, b) else "audit"
            if status[a] == "audit":
                pairs.append((a, b))
    for v in pool:
        if status[v] in ("train", "test") and protected(v, v):
            status[v] = "blocked"
    return status, pairs, partners


def summarize(folder):
    status, pairs, partners = inventory(folder)
    dates = defaultdict(set)
    with (folder / "views.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow([*View._fields, "partner", "split", "parquet_sha256"])
        for v, label in sorted(status.items()):
            out.writerow([*v, partners[v].stamp if v in partners else "", label,
                          PINS[v.unit + ".parquet"]])
            if label in ("train", "test", "audit"):
                dates[label, v.unit].add(v.stamp[:8])
    print("SADEON via T-2986, UTC recording dates before direction and rhythm screens")
    print("All pins match.", len(status), "recordings.", len(pairs), "paired intervals.")
    for u in UNITS:
        steps = Counter(s for v, s in status.items() if v.unit == u)
        print(u, *[f"{k}={n}" for k, n in sorted(steps.items())])
    for (s, u), days in sorted(dates.items()):
        months = defaultdict(list)
        for day in sorted(days):
            months[day[:6]].append(day[6:])
        print("\n", s, u, len(days), "days")
        for month, values in months.items():
            print(month, " ".join(values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=external)
    parser.add_argument("--get", action="store_true", help="fetch missing external tables")
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    verify(args.folder, args.get)
    summarize(args.folder)
